import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from urllib.error import URLError

from ai_contracts import provider
from petclinic_http import MODULES, free_port, request, service_process

HERE=Path(__file__).resolve().parent


def wait(url,check=lambda body:True):
    for _ in range(100):
        try:
            status,body=request(url)
            if status==200 and check(body):return
        except (OSError,URLError):pass
        time.sleep(.4)
    raise RuntimeError("not ready "+url)


def launch(stack,cmd,env,cwd,temp,name):
    log=stack.enter_context((temp/(name+".log")).open("wb"))
    proc=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
    def stop():
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=15)
    stack.callback(stop)
    return proc


def execute(args):
    work=args.work.resolve()
    with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
        temp=Path(directory)
        fixture,calls=stack.enter_context(provider())
        cfg=dict(mode=args.mode,work=str(work),web=str(work/"store-front"),browser=str(args.browser),out=str(args.out.resolve()))
        if args.mode=="clinic":
            names={**MODULES,"genai-service":"genai.GenAIServiceApplication"}
            ports={n:free_port() for n in names}
            MODULES.update(names)
            for n in names:
                service_process(work/"petclinic",n,ports,temp,stack,[
                    "--spring.ai.openai.base-url="+fixture,"--spring.ai.openai.api-key=fixture",
                    "--spring.ai.retry.max-attempts=1"])
            cfg["gateway"]=f"http://127.0.0.1:{ports['api-gateway']}"
            wait(cfg["gateway"]+"/api/customer/owners",lambda owners:isinstance(owners,list))
        else:
            def port(name,number):
                addr=subprocess.check_output(["docker","compose","-p",args.project,"-f",str(work/"compose.json"),"port",name,str(number)],text=True).strip()
                assert addr.startswith("127.0.0.1:")
                return "http://"+addr
            cfg.update(make=port("makeline-service",3001),orders=port("order-service",3000),product="http://127.0.0.1:3002")
            import socket
            with socket.socket() as sock:
                sock.bind(("127.0.0.1",3002))
            ai_port=free_port()
            ai=f"http://127.0.0.1:{ai_port}"
            plain={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ("OPENAI","AZURE","LOCAL_LLM","CREDENTIAL","PROXY"))}
            env=dict(plain,USE_LOCAL_LLM="True",LOCAL_LLM_ENDPOINT=fixture+"/v1",LOCAL_LLM_MODEL="fixture",
                     AZURE_OPENAI_IMAGE_ENDPOINT=fixture,AZURE_OPENAI_API_KEY="fixture",AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME="test-image",
                     AZURE_OPENAI_IMAGE_API_VERSION="2025-04-01-preview",NO_PROXY="127.0.0.1")
            ai_source=HERE.parents[1]/"data/repositories/modeled-systems/aks-store/src/ai-service"
            assert not (ai_source/".env").exists()
            launch(stack,[str(args.ai_python.resolve()),"-m","uvicorn","main:app","--host","127.0.0.1","--port",str(ai_port)],env,ai_source,temp,"ai")
            wait(ai+"/health")
            launch(stack,[str(args.product.resolve())],dict(plain,AI_SERVICE_URL=ai),temp,temp,"product")
            wait(cfg["product"]+"/ai/health")
        path=temp/"browser.json"
        path.write_text(json.dumps(cfg),encoding="utf-8")
        subprocess.run(["node",str(HERE/"browser.cjs"),str(path)],check=True,timeout=150)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["clinic","aks"])
    for name in ["work","browser","out","ai-python","product"]:
        p.add_argument("--"+name,type=Path,required=name in ["work","browser","out"])
    p.add_argument("--project",default="thesis-20261204-model")
    execute(p.parse_args())
