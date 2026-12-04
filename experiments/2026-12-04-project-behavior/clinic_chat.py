"""Exercise real Spring AI tools with a deterministic loopback provider and a real customer DB."""
import json
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path
from urllib.request import Request
from ai_contracts import provider
from petclinic_http import HTTP, MODULES, free_port, service_process, request


def run(work):
    names=dict(MODULES)
    try:
        MODULES["genai-service"]="genai.GenAIServiceApplication"
        ports={n:free_port() for n in ["customers-service","genai-service"]}
        with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
            fixture,calls=stack.enter_context(provider())
            temp=Path(folder)
            procs=[service_process(work,n,ports,temp,stack,[
                "--spring.ai.openai.base-url="+fixture,"--spring.ai.openai.api-key=fixture",
                "--spring.ai.retry.max-attempts=1"]) for n in ports]
            db=f"http://127.0.0.1:{ports['customers-service']}/owners"
            chat=f"http://127.0.0.1:{ports['genai-service']}/chatclient"
            def ask(q):
                with HTTP.open(Request(chat,data=q.encode(),headers={"Content-Type":"text/plain"}),timeout=30) as res:
                    return res.read().decode()
            for _ in range(160):
                if any(p.poll() is not None for p in procs):
                    raise RuntimeError((temp/"genai-service.log").read_text(errors="replace")[-2200:])
                try:
                    if request(db)[0]==200 and ask("hello")=="fixture text":break
                except OSError: pass
                time.sleep(.5)
            else:raise RuntimeError("provider readiness")
            def tool(name,args):
                reply=ask("CLINIC_"+json.dumps([name,args]))
                assert reply.startswith("tool result:"),(name,repr(reply)[:240])
                return reply
            before=request(db)[1]
            assert any(o["lastName"] in tool("listOwners",{}) for o in before[:1])
            tool("addOwnerToPetclinic",{"ownerRequest":{"firstName":"Case","lastName":"ToolCase","address":"Lab","city":"Sample","telephone":"1234567890"}})
            owners=request(db)[1]
            created,=[o for o in owners if o["lastName"]=="ToolCase"]
            pet={"name":"ToolPet","birthDate":"2020-01-01","typeId":1}
            tool("addPetToOwner",{"ownerId":created["id"],"petRequest":pet})
            current=request(db+"/"+str(created["id"]))[1]
            assert [p["name"] for p in current["pets"]]==["ToolPet"]
            vets=tool("listVets",{})
            failure=ask("FAIL_CASE")
            assert "currently unavailable" in failure
            assert any("embeddings" in p for p in calls), calls
            assert len(owners)==len(before)+1
            return dict(provider="本机固定工具选择与固定向量，真实 Spring AI 与客户服务",
                        tools=["listOwners","addOwnerToPetclinic","addPetToOwner","listVets"],
                        owner_id=created["id"],pet_names=[p["name"] for p in current["pets"]],
                        vet_tool_return_chars=len(vets),provider_routes=calls,fallback=failure)
    finally:
        MODULES.clear()
        MODULES.update(names)


if __name__=="__main__":
    result=run(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
