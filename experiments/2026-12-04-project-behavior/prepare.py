"""Derive disposable Compose settings and prepare build copies without changing upstream snapshots."""
import argparse
import json
import shutil
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCES=HERE.parents[1]/"data/repositories/modeled-systems"


def prepare(work):
    import yaml
    work.mkdir(parents=True,exist_ok=True)
    source=SOURCES/"aks-store"
    compose=yaml.safe_load((source/"docker-compose.yml").read_text(encoding="utf-8"))
    selected=("documentdb","rabbitmq","order-service","makeline-service")
    compose["services"]={key:compose["services"][key] for key in selected}
    for key,svc in compose["services"].items():
        for field in ("container_name","restart","ports"):
            svc.pop(field,None)
        if "build" in svc:
            svc["build"]=str(source/svc["build"])
        if key in ("order-service","makeline-service"):
            port={"order-service":3000,"makeline-service":3001}[key]
            svc["ports"]=[f"127.0.0.1::{port}"]
    for network in compose["networks"].values():
        if isinstance(network,dict):
            network.pop("name",None)
    # The stock openssl check looks for CONNECTED but this image prints CONNECTION ESTABLISHED.
    compose["services"]["documentdb"]["healthcheck"]["test"]=[
        "CMD","mongosh","--quiet","--tls","--tlsAllowInvalidCertificates","--port","10260",
        "-u","username","-p","password","--authenticationDatabase","admin","admin","--eval","db.runCommand({ping:1}).ok===1?quit(0):quit(1)"]
    (work/"compose.json").write_text(json.dumps(compose,indent=2)+"\n",encoding="utf-8")
    for name in ("petclinic","product-service","store-front","store-admin","virtual-customer","virtual-worker"):
        path=SOURCES/name if name=="petclinic" else source/"src"/name
        if not (work/name).exists():
            shutil.copytree(path,work/name)
    for src,dest in [("project_catalog.rs","product-service/tests/project_catalog.rs"),("vitest.model.ts","store-front/vitest.model.ts"),("cart.spec.ts","store-front/src/components/__tests__/model-cart.spec.ts")]:
        shutil.copyfile(HERE/src,work/dest)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("work",type=Path)
    prepare(p.parse_args().work.resolve())
