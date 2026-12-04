"""Exercise four pinned Spring services over loopback with fresh in-memory databases."""
import argparse
import json
import socket
import subprocess
import tempfile
import time
import zipfile
from contextlib import ExitStack
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler

HERE = Path(__file__).resolve().parent
HTTP = build_opener(ProxyHandler({}))
MODULES = {"customers-service": "customers.CustomersServiceApplication",
           "visits-service": "visits.VisitsServiceApplication", "vets-service": "vets.VetsServiceApplication",
           "api-gateway": "api.ApiGatewayApplication"}


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def request(url, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        res = HTTP.open(req, timeout=15)
    except HTTPError as error:
        res = error
    with res:
        raw = res.read().decode()
        try:
            body = json.loads(raw)
        except ValueError:
            body = raw
        return res.status, body


def service_process(work, module, ports, temp, stack, options=()):
    project = work / ("spring-petclinic-" + module)
    target = project / "target"
    cpfile = target / "business-classpath.txt"
    if cpfile.is_file():
        import os
        jars = cpfile.read_text().strip().split(os.pathsep)
    else:
        import os
        import xml.etree.ElementTree as ET
        report = next((target / "surefire-reports").glob("TEST-*.xml"))
        jars = ET.parse(report).find(".//property[@name='java.class.path']").get("value").split(os.pathsep)
    paths = [target / "classes", project / "src/test/resources"] + [Path(j) for j in jars if j.endswith(".jar")]
    urls = [p.resolve().as_uri() + ("/" if p.is_dir() else "") for p in paths if p.exists()]
    cp = "Class-Path: " + " ".join(urls)
    manifest = "Manifest-Version: 1.0\r\n" + "\r\n ".join(cp[i:i+68] for i in range(0,len(cp),68)) + "\r\n\r\n"
    jar = temp / (module + ".jar")
    with zipfile.ZipFile(jar, "w") as archive:
        archive.writestr("META-INF/MANIFEST.MF", manifest)
    cmd = ["java","-Xmx300m","-cp",str(jar),"org.springframework.samples.petclinic."+MODULES[module],
           "--spring.profiles.active=test","--spring.cloud.config.enabled=false","--eureka.client.enabled=false",
           "--server.address=127.0.0.1",f"--server.port={ports[module]}","--management.zipkin.tracing.export.enabled=false"]
    for name, port in ports.items():
        cmd.append(f"--spring.cloud.discovery.client.simple.instances.{name}[0].uri=http://127.0.0.1:{port}")
    log = stack.enter_context((temp/(module+".log")).open("wb"))
    proc = subprocess.Popen([*cmd,*options],cwd=temp,stdout=log,stderr=subprocess.STDOUT)
    def stop():
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    stack.callback(stop)
    return proc


def execute(work):
    ports = {name:free_port() for name in MODULES}
    assert len(set(ports.values())) == len(ports)
    with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
        temp = Path(folder)
        procs = {m:service_process(work,m,ports,temp,stack) for m in MODULES}
        for m, path in zip(MODULES, ["/owners","/pets/visits?petId=1","/vets","/"]):
            deadline = time.monotonic()+100
            while time.monotonic()<deadline and procs[m].poll() is None:
                try:
                    if request(f"http://127.0.0.1:{ports[m]}"+path)[0]==200: break
                except (URLError,OSError): pass
                time.sleep(.4)
            else:
                tail=(temp/(m+".log")).read_text(errors="replace").splitlines()
                raise RuntimeError(m+" failed readiness: "+"\n".join(tail[-28:]))
        base = f"http://127.0.0.1:{ports['api-gateway']}"
        rows=[]
        def step(method, path, expected, body=None):
            status, value=request(base+path,method,body)
            assert status==expected,(method,path,status,str(value)[:500])
            rows.append({"method":method,"path":path,"status":status})
            return value
        def owner(name):
            return {"firstName":name,"lastName":"Sample","address":"Test Street","city":"Lab","telephone":"1234567890"}
        customer="/api/customer"; visit="/api/visit"
        a,b=[step("POST",customer+"/owners",201,owner(n))["id"] for n in ("Alice","Bob")]
        assert a!=b
        step("PUT",f"{customer}/owners/{a}",204,owner("Anna"))
        assert step("GET",f"{customer}/owners/{a}",200)["firstName"]=="Anna"
        assert {a,b} <= {o["id"] for o in step("GET",customer+"/owners",200)}
        kind=step("GET",customer+"/petTypes",200)[0]["id"]
        def pet(name):
            return {"birthDate":"2020-01-01","name":name,"typeId":kind}
        group=[(a,"Atlas"),(b,"Birch"),(a,"Coral")]
        ids=[step("POST",f"{customer}/owners/{o}/pets",201,pet(n))["id"] for o,n in group]
        assert len(set(ids))==3
        p,q,r=ids
        step("PUT",f"{customer}/owners/{a}/pets/{p}",204,pet("AtlasEdited"))
        assert step("GET",f"{customer}/owners/{a}/pets/{p}",200)["name"]=="AtlasEdited"
        step("POST",f"{visit}/owners/{a}/pets/{p}/visits",201,{"description":"First check","date":"2021-02-01"})
        step("POST",f"{visit}/owners/{b}/pets/{q}/visits",201,{"description":"Other check","date":"2021-02-02"})
        assert [v["description"] for v in step("GET",f"{visit}/owners/{a}/pets/{p}/visits",200)]==["First check"]
        step("POST",f"{visit}/owners/{a}/pets/{p}/visits",201,{"description":"Second check","date":"2021-02-03"})
        step("PUT",f"{customer}/owners/999999",404,owner("Missing"))
        step("GET",f"{customer}/owners/{a}/pets/999999",404)
        step("GET","/fallback",503)
        step("POST","/fallback",503,{})
        batch=step("GET",f"{visit}/pets/visits?petId={p},{q},{r}",200)
        assert {v["petId"] for v in batch["items"]}=={p,q}
        details={}
        for o in (b,a):
            profile=step("GET",f"/api/gateway/owners/{o}",200)
            details[o]={pet["id"]:sorted(v["description"] for v in pet["visits"]) for pet in profile["pets"]}
        assert details=={a:{p:["First check","Second check"],r:[]},b:{q:["Other check"]}}, details
        vets=step("GET","/api/vet/vets",200)
        assert vets and any(v["specialties"] for v in vets)
        step("POST",f"{customer}/owners/999999/pets",404,pet("Missing"))
        stop_visit=procs["visits-service"]; stop_visit.terminate();stop_visit.wait(timeout=15)
        profile=step("GET",f"/api/gateway/owners/{a}",200)
        assert {pet["id"] for pet in profile["pets"]}=={p,r}
        assert all(not pet["visits"] for pet in profile["pets"])
        return {"scope":"四个原版服务、独立内存数据库、静态服务发现、真实 HTTP 网关",
                "requests":rows,"owner_pet_visits":details,"vets_read":len(vets),
                "visits_service_stopped":{"owner":profile["id"],"empty_visit_lists":len(profile["pets"])}}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("build",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    results=execute(args.build.resolve())
    args.out.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
