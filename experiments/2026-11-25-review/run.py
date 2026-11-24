"""Execute both arms of every frozen Nov 23 contrast and audit Petclinic HTTP witnesses."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from collections import defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAB = ROOT / "experiments/2026-11-16"
PREVIOUS = HERE.parent/"2026-11-23-business-interventions"
sys.path.insert(0, str(PREVIOUS))
from python_components import onyx


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n",b"\n")).hexdigest()


def call(*args):
    proc = subprocess.run(list(map(str,args)), capture_output=True, encoding="utf-8", errors="replace")
    if proc.returncode:
        raise RuntimeError(proc.stderr[-5000:] or proc.stdout[-5000:])
    return proc.stdout


def bucket(n):
    return str(n) if n < 2 else "2+"


def eshop(items, tmp):
    archive = LAB/"eshop-uml-behavior"
    for entry in read(archive/"source-manifest.json"):
        if not entry["copy"].startswith("source/"):
            continue
        if digest(archive/entry["copy"]) != entry["sha256"]:
            raise ValueError("Source differs from manifest: "+entry["copy"])
    requests = [dict(id=i["id"],side=s,status=a["before"]["status"],action=i["action"])
                for i in items for s,a in enumerate(i["arms"])]
    inputs = tmp/"orders.json"
    inputs.write_text(json.dumps(requests),encoding="utf-8")
    records = json.loads(call("pwsh","-NoProfile","-File",HERE/"order.ps1",archive,HERE/"OrderFixture.cs",inputs))
    for inp,result in zip(requests,records,strict=True):
        assert (result["id"],result["side"],result["before"]) == (inp["id"],inp["side"],inp["status"])
        yield result


def method(path, decl):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    start, = [i for i,v in enumerate(lines) if v.strip().startswith(decl)]
    indent = lines[start][:len(lines[start])-len(lines[start].lstrip())]
    end = next(i for i in range(start+1,len(lines)) if lines[i]==indent+"}")
    return "\n".join(lines[start:end+1])


def petclinic(items, tmp):
    maven = Path.home()/".m2/repository"
    libs = [maven/p for p in ["com/h2database/h2/2.2.224/h2-2.2.224.jar","io/projectreactor/reactor-core/3.5.0/reactor-core-3.5.0.jar",
                              "org/reactivestreams/reactive-streams/1.0.4/reactive-streams-1.0.4.jar"]]
    source = LAB/"petclinic-behavior/source-evidence"
    specs = {"ApiGatewayController.java":["public Mono<OwnerDetails> getOwnerDetails(","private Function<Visits, OwnerDetails> addVisitsToOwner("],
             "OwnerResource.java":["public Optional<Owner> findOwner("],
             "PetResource.java":["public Pet processCreationForm(","private Pet save("]}
    methods = [method(source/f,decl) for f,decls in specs.items() for decl in decls]
    code = (HERE/"ClinicFixture.java.in").read_text(encoding="utf-8")
    java = tmp/"ClinicFixture.java"
    java.write_text(code.replace("/* ORIGINAL */","\n".join(methods)),encoding="utf-8")
    cp=os.pathsep.join(map(str,[tmp,*libs]))
    call("javac","-parameters","--release","17","-encoding","UTF-8","-cp",cp,"-d",tmp,java)
    schema, = (ROOT/"experiments/2026-10-21-repository-screening/outputs/evidence/sources/petclinic").rglob("schema.sql")
    def count(v): return 4 if v=="2+" else int(v)
    args=[]
    for i in items:
        for s,a in enumerate(i["arms"]):
            b=a["before"]
            args.append([i["id"],s,i["action"],str(b["owner_present"]).lower(),count(b["owner_pet_count"]),
                         b["selected_pet_name"] or "-",count(b["selected_pet_visit_count"])])
    file = tmp/"clinic.tsv"
    file.write_text("\n".join("\t".join(map(str,row)) for row in args)+"\n",encoding="utf-8")
    for inp,line in zip(args,call("java","-cp",cp,"ClinicFixture",schema,file).splitlines(),strict=True):
        cid,side,terminal,num,name,visits=line.split("\t")
        assert [cid,int(side)]==inp[:2]
        projection={"terminal":terminal}
        if terminal=="object":
            projection["aggregate"]={"pet_count":bucket(int(num)),"selected_pet_name":None if name=="-" else name,
                                     "selected_pet_visits":None if int(visits)<0 else bucket(int(visits))}
        yield {"id":cid,"side":int(side),"output":projection,"concretePets":inp[4],"concreteVisits":inp[6]}


def audit_http():
    # Decode raw prior HTTP exchanges independently of the stored abstract action output.
    data=defaultdict(dict)
    for run in sorted((LAB/"petclinic-behavior/evidence").iterdir()):
        queries=run/"queries.jsonl"
        events=run/"http.jsonl"
        if not queries.is_file() or not events.is_file(): continue
        http={e["event_id"]:e for line in events.read_text(encoding="utf-8").splitlines() if (e:=json.loads(line))}
        for line in queries.read_text(encoding="utf-8").splitlines():
            q=json.loads(line)
            if q["phase"] not in {"independent_conformance","heldout","validation"}: continue
            for step in q["steps"]:
                action=step["input"]
                if action not in {"aggregate","add_pet"}:continue
                ids=step["before"]["events"]
                if len(ids)!=2:continue
                owner, visits=(http[k] for k in ids)
                event=http[step["action_event"]]
                refs=step["refs_before"]
                if not (owner["status"]==visits["status"]==200 and owner["query_id"]==visits["query_id"]==event["query_id"]==q["id"]
                        and max(ids)<event["event_id"]): raise ValueError("Invalid witness")
                assert owner["url"].endswith("/owners/"+str(refs["owner"])) and visits["url"].endswith("/pets/"+str(refs["pet"])+"/visits")
                old=owner["response"]
                pets=old["pets"] if old else []
                selected=next((p for p in pets if p["id"]==refs["pet"]),None)
                assert all(v["petId"]==refs["pet"] for v in visits["response"])
                b=dict(owner_present=old is not None,owner_pet_count=bucket(len(pets)),selected_pet_present=selected is not None,
                       selected_pet_name=selected["name"] if selected else None,selected_pet_visit_count=bucket(len(visits["response"])))
                assert b==step["before"]["value"]
                body=event["response"]
                actual={"status":event["status"],"body_kind":"object" if isinstance(body,dict) else "empty" if body=="" else "other"}
                if action=="aggregate" and isinstance(body,dict):
                    assert body["id"]==refs["owner"]
                    member=next((p for p in body["pets"] if p["id"]==refs["pet"]),None)
                    actual["aggregate"]={"pet_count":bucket(len(body["pets"])),"selected_pet_name":member["name"] if member else None,
                                         "selected_pet_visits":bucket(len(member["visits"])) if member else None}
                key=(action,json.dumps(b,sort_keys=True))
                val=json.dumps(actual,sort_keys=True)
                data[key].setdefault(val,dict(run=run.name,query=q["id"],beforeEvents=ids,actionEvent=event["event_id"]))
    return data


def run():
    frozen=read(PREVIOUS/"contrasts.json")
    groups={}
    for system, group in frozen.items():
        groups[system]=[dict(id=f"{system}-{n:02d}",action=c["action"],field=c["field"],oldHoldout=c["heldout"]["verdict"],
                             oldLater=c.get("later",{}).get("verdict"),arms=[dict(before=a["before"],expected=a["output"]) for a in c["arms"]])
                        for n,c in enumerate(group["candidates"],1)]
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        for system, runner in [("eshop",eshop),("petclinic",petclinic)]:
            rows=groups[system]
            raw=list(runner(rows,tmp))
            assert len(raw)==2*len(rows)
            for c in rows:
                for s,a in enumerate(c["arms"]):
                    r,=[v for v in raw if v["id"]==c["id"] and v["side"]==s]
                    a["execution"]=r
                    wanted=a["expected"]
                    if system=="eshop": match=r["output"]==wanted
                    elif c["action"]=="add_pet":
                        match=r["output"]["terminal"]=={201:"created",404:"not_found"}[wanted["status"]]
                    else:
                        match=r["output"]=={"terminal":wanted["body_kind"],**({"aggregate":wanted["aggregate"]} if "aggregate" in wanted else {})}
                    a["matchesAtComponent"]=match
                c["verdict"]="matched" if all(a["matchesAtComponent"] for a in c["arms"]) else "counterexample"
    raw_http=audit_http()
    for c in groups["petclinic"]:
        for a in c["arms"]:
            observed=raw_http[(c["action"],json.dumps(a["before"],sort_keys=True))]
            a["archivedHTTP"]=[dict(response=json.loads(k),**w) for k,w in observed.items()]
            a["httpComparison"]="missing" if not observed else "matched" if set(observed)=={json.dumps(a["expected"],sort_keys=True)} else "counterexample"
    c,=groups["onyx"]
    rows=onyx(ROOT/"data/repositories/2026-11-23-components",[(0,0,False),(1,0,True),(1,0,False),(0,1,False),(1,2,True)])
    for a in c["arms"]:
        runs=[r for r in rows if r["before"]==a["before"]]
        assert runs
        a["executions"]=runs
        a["matchesAtComponent"]=all(r["hasAssociations"]==a["expected"]["has_associations"] for r in runs)
    c["verdict"]="counterexample" if not all(a["matchesAtComponent"] for a in c["arms"]) else "matched"
    assert sum(map(len,groups.values()))==59
    evidence=LAB/"petclinic-behavior/source-evidence"
    files=[PREVIOUS/"contrasts.json",*[evidence/n for n in ["PetResource.java","OwnerResource.java","ApiGatewayController.java"]],
           ROOT/"data/repositories/2026-11-23-components/onyx.py"]
    return {"sourceSha256LF":{p.relative_to(ROOT).as_posix():digest(p) for p in files},"systems":groups}


if __name__=="__main__":
    results=run()
    (HERE/"review.json").write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    from collections import Counter
    print({k:dict(Counter(c["verdict"] for c in rows)) for k,rows in results["systems"].items() if rows})
