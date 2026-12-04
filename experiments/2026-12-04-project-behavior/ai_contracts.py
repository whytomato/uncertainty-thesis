"""Local protocol fixture: no hosted inference, no external credentials."""
import json
import os
import sys
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from unittest.mock import patch


@contextmanager
def provider():
    calls=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def send_json(self,status,body):
            data=json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            self.send_json(200,{"object":"list","data":[{"id":"fixture","object":"model","created":1,"owned_by":"local"}]})
        def do_POST(self):
            if self.headers.get("Transfer-Encoding","").lower()=="chunked":
                chunks=[]
                while True:
                    size=int(self.rfile.readline().strip().split(b";",1)[0],16)
                    if not size:
                        self.rfile.readline()
                        break
                    chunks.append(self.rfile.read(size))
                    assert self.rfile.read(2)==b"\r\n"
                data=b"".join(chunks)
            else:
                data=self.rfile.read(int(self.headers["Content-Length"]))
            payload=json.loads(data)
            calls.append(self.path.split("?")[0])
            if "images/generations" in self.path:
                self.send_json(200,{"created":1,"data":[{"b64_json":"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="}]})
            elif "embeddings" in self.path:
                self.send_json(200,{"object":"list","model":"fixture","data":[{"object":"embedding","index":0,"embedding":[1.0]+[0.0]*1535}],"usage":{"prompt_tokens":1,"total_tokens":1}})
            else:
                user=next((m for m in reversed(payload["messages"]) if m["role"]=="user"),{})
                cue=str(user.get("content",""))
                if "FAIL_CASE" in cue:
                    self.send_json(400,{"error":{"message":"controlled rejection","type":"invalid_request_error","code":"fixture"}})
                    return
                last=payload["messages"][-1]
                msg={"role":"assistant","content":"fixture text"}
                finish="stop"
                if "CLINIC_" in cue and last["role"]!="tool":
                    name,arguments=json.loads(cue.split("CLINIC_",1)[1])
                    msg={"role":"assistant","content":None,"tool_calls":[{"id":"call_local","type":"function","function":{"name":name,"arguments":json.dumps(arguments)}}]}
                    finish="tool_calls"
                elif last["role"]=="tool":
                    msg["content"]="tool result: "+str(last.get("content"))
                self.send_json(200,{"id":"chatcmpl-fixture","created":1,"model":"fixture","object":"chat.completion","choices":[{"index":0,"message":msg,"finish_reason":finish}],"usage":{"prompt_tokens":1,"completion_tokens":1,"total_tokens":2}})
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:yield f"http://127.0.0.1:{server.server_port}",calls
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def exercise_aks():
    from fastapi.testclient import TestClient
    source=Path(__file__).resolve().parents[2]/"data/repositories/modeled-systems/aks-store/src/ai-service"
    assert not (source/".env").exists()
    sys.path.insert(0,str(source))
    from main import app
    with provider() as (url,calls),patch.dict(os.environ,{"USE_LOCAL_LLM":"True","LOCAL_LLM_ENDPOINT":url+"/v1","LOCAL_LLM_MODEL":"fixture","NO_PROXY":"127.0.0.1","AZURE_OPENAI_IMAGE_ENDPOINT":url,"AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME":"image-fixture","AZURE_OPENAI_API_KEY":"fixture","AZURE_OPENAI_IMAGE_API_VERSION":"2025-04-01-preview"},clear=True),TestClient(app) as client:
        caps=client.get("/health").json()["capabilities"]
        assert set(caps)=={"image","description"}
        text=client.post("/generate/description",json={"name":"Tea","tags":["green"]})
        assert text.status_code==200 and text.json()=={"description":"fixture text"},text.text
        picture=client.post("/generate/image",json={"name":"Tea","description":"Green tea"})
        assert picture.status_code==200 and picture.json()["image"]=="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=",picture.text
        bad=client.post("/generate/description",json={"name":"FAIL_CASE","tags":[]})
        assert bad.status_code==500,bad.text
        invalid=client.post("/generate/image",json={"name":"Tea"})
        assert invalid.status_code==422
        del os.environ["AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME"]
        assert client.get("/health").json()["capabilities"]==["description"]
        return dict(external_provider="本机协议夹具，文本与图像负载为固定值",capabilities=caps,
                    text_status=text.status_code,image_status=picture.status_code,rejected_text_status=bad.status_code,
                    invalid_image_status=invalid.status_code,provider_routes=calls)


if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(exercise_aks(),indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
