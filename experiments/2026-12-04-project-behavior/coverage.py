"""Inventory production HTTP/UI registrations at the two fixed commits. Unknown business entries fail closed."""
import json
import re
from build_models import CATALOG, HERE, ROOT, transitions


def registrations(system):
    base=CATALOG/system
    rows=[]
    def add(path, offset, kind, actor, name):
        full=path.read_text(encoding="utf-8")
        rows.append((kind,actor,name,path.relative_to(ROOT).as_posix(),full.count("\n",0,offset)+1))
    if system=="petclinic":
        for path in sorted(base.glob("*/src/main/java/**/*.java")):
            text=path.read_text(encoding="utf-8")
            cls=re.search(r"\bclass\s+\w+",text)
            if not cls:continue
            prefix=re.search(r'@RequestMapping\("([^"]*)"\)',text[:cls.start()])
            prefix=prefix[1].rstrip("/") if prefix else ""
            for m in re.finditer(r'@(Get|Put|Post|Delete|Patch)Mapping\b(?:\((?:value\s*=\s*)?"([^"]*)"\))?',text[cls.end():]):
                add(path,cls.end()+m.start(),"HTTP",path.stem,m[1].upper()+" "+("/"+"/".join(x.strip("/") for x in (prefix,m[2] or "") if x.strip("/"))))
            for m in re.finditer(r'@RequestMapping\(value\s*=\s*"([^"]+)",\s*method\s*=\s*\{([^}]+)\}',text[cls.end():]):
                for verb in re.findall(r'RequestMethod\.(\w+)',m[2]):
                    add(path,cls.end()+m.start(),"HTTP",path.stem,verb+" "+m[1])
        tools=next(base.rglob("PetclinicTools.java"))
        for m in re.finditer(r'@Tool\(description\s*=.*?\)\s*public\s+[\w<>]+\s+(\w+)\(',tools.read_text(encoding="utf-8"),re.S):
            add(tools,m.start(),"Tool","GenAI",m[1])
        router=next(base.rglob("router.js"))
        for m in re.finditer(r"path:\s*'([^']+)'",router.read_text(encoding="utf-8")):
            add(router,m.start(),"UI","Clinic",m[1])
    else:
        src=base/"src"
        path=src/"product-service/src/app.rs"
        for m in re.finditer(r'\.route\(\s*"([^"]+)",\s*web::(\w+)\(\)\.to\((\w+)\)',path.read_text(encoding="utf-8")):
            add(path,m.start(),"HTTP","Product",m[2].upper()+" "+m[1])
        path=src/"makeline-service/main.go"
        for m in re.finditer(r'router\.(GET|PUT|POST|DELETE|PATCH|HEAD|OPTIONS)\("([^"]+)"',path.read_text(encoding="utf-8")):
            add(path,m.start(),"HTTP","Makeline",m[1]+" "+m[2])
        for path in sorted((src/"order-service/routes").rglob("*.js")):
            for m in re.finditer(r"fastify\.(get|put|post|delete)\('([^']+)'",path.read_text(encoding="utf-8")):
                sub=path.parent.relative_to(src/"order-service/routes").as_posix()
                add(path,m.start(),"HTTP","Orders",m[1].upper()+" "+("/"+sub if sub!="." else "")+m[2])
        for path in sorted((src/"ai-service").rglob("*.py")):
            if "tests" in path.parts:continue
            text=path.read_text(encoding="utf-8")
            prefix=re.search(r'APIRouter\(prefix="([^"]+)"',text)
            for m in re.finditer(r'^@\w+\.(post|get)\("([^"]+)"',text,re.M):
                add(path,m.start(),"HTTP","AI",m[1].upper()+" "+(prefix[1] if prefix else "")+m[2])
        for folder in ("store-front","store-admin"):
            path=src/folder/"src/router/index.ts"
            for m in re.finditer(r"path:\s*'([^']+)'",path.read_text(encoding="utf-8")):
                add(path,m.start(),"UI",folder,m[1])
        for folder in ("virtual-customer","virtual-worker"):
            path=src/folder/"src/main.rs"
            add(path,path.read_text(encoding="utf-8").index("fn main()"),"Actor",folder,"run")
    return rows


def build(system):
    entries=registrations(system)
    keys={"|".join(r[:3]) for r in entries}
    mapping={}
    for line in (HERE/(system+"-entries.psv")).read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            key,event=line.rsplit("|",1)
            if key in mapping:raise ValueError("duplicate "+key)
            mapping[key]=event
    if keys!=set(mapping):raise ValueError((sorted(keys-set(mapping)),sorted(set(mapping)-keys)))
    valid={r["region"]+"."+r["event"] for r in transitions(system)}
    result=[]
    for kind,actor,entry,path,line in entries:
        event=mapping["|".join((kind,actor,entry))]
        if not event.startswith("技术/") and event not in valid:raise ValueError(event)
        result.append(dict(kind=kind,component=actor,entry=entry,model=event,source=path,line=line))
    return result


if __name__=="__main__":
    import sys
    if "--list" in sys.argv:
        for system in ("petclinic","aks-store"):
            print(system)
            print("\n".join("|".join(r[:3]) for r in registrations(system)))
    else:
        out={system:build(system) for system in ("petclinic","aks-store")}
        (HERE/"entry-coverage.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
