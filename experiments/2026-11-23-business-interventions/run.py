"""Run ten fresh business-component experiments. Do not connect to application databases."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen

from python_components import banking, onyx, weknora, weknora_chat, wrenai

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT/"experiments/2026-10-21-repository-screening/outputs/evidence/sources"
EVIDENCE = ROOT/"experiments/2026-11-19-十系统状态与不确定性/状态与不确定性/证据"
PINS = {
    "weknora_mcp.py": ("Tencent/WeKnora","f17ee8a8da901bd658a4cb25f40b5fd41adbfdd7","mcp-server/weknora_mcp_server.py","81fd8bf7998c9b453f572888c012f7031c65d011d48d1768f2f28340a56e8562"),
    "immich.ts": ("immich-app/immich","587f549f46f1cd1822a06e16dcccecef04ea4565","server/src/services/smart-info.service.ts","e95aa5c081644ff9b995f2e841c108ffe1b91714e0c9f29a803e37bb3e91c454"),
    "onyx.py": ("onyx-dot-app/onyx","5341a9f6592554e2ea882a48ab8d184752633cea","backend/onyx/server/features/projects/api.py","d13d46e2b8f075a213a2efb069c74d3c5ce2c25b2853dad8b396329425cf4e54"),
    "weknora.py": ("Tencent/WeKnora","f17ee8a8da901bd658a4cb25f40b5fd41adbfdd7","docreader/parser/markdown_parser.py","1cc04f20367530fcda45f057040905fee2001718da6217475dcb720eb49a779c"),
    "catalog.cs": ("dotnet/eShop","dc7ea499cd356924fb6689b3702964a5869dbae9","src/Catalog.API/Model/CatalogItem.cs","d3be0f093aadd1419818916636ad8effedbfcb8e6773fa335a8593254f08016f"),
}


def verified_inputs(cache):
    cache.mkdir(parents=True, exist_ok=True)
    for filename,(repo,ref,path,expected) in PINS.items():
        target = cache/filename
        if target.is_file():
            raw = target.read_text(encoding="utf-8-sig")
        else:
            with urlopen(f"https://raw.githubusercontent.com/{repo}/{ref}/{path}",timeout=20) as r:
                raw = r.read().decode("utf-8-sig")
        normalized = raw.replace("\r\n","\n").rstrip("\n")+"\n"
        if hashlib.sha256(normalized.encode()).hexdigest()!=expected:
            raise ValueError(f"Source hash mismatch: {filename}")
        if not target.exists():
            target.write_text(normalized,encoding="utf-8")


def method(path, fragment):
    """Copy a complete source method up to the closing brace at its declaration's indent."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    starts = [i for i,line in enumerate(lines) if line.lstrip().startswith(fragment)]
    if len(starts)!=1:
        raise ValueError(f"Expected one declaration of {fragment} in {path}")
    start, = starts
    indent = re.match(r"\s*", lines[start])[0]
    end = next(i for i in range(start+1,len(lines)) if lines[i]==indent+"}")
    return "\n".join(lines[start:end+1])


def command(*args):
    result = subprocess.run(list(map(str,args)),capture_output=True,timeout=90)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8",errors="replace")[-3000:])
    return result.stdout.decode("utf-8-sig").strip()


def compiled_cases(cache,tmp,h2):
    fight, = (ARCHIVE/"heroes").rglob("FightService.java")
    gateway, = (ARCHIVE/"petclinic").rglob("ApiGatewayController.java")
    schema, = (ARCHIVE/"petclinic").rglob("schema.sql")
    methods = [method(fight,decl) for decl in ("Uni<Fight> determineWinner(","boolean shouldHeroWin(",
               "boolean shouldVillainWin(","Fight getRandomWinner(")]
    java = (HERE/"NativeChecks.java.in").read_text(encoding="utf-8")
    java = java.replace("/* FIGHT_METHODS */","\n".join(methods)).replace("/* MERGE_METHOD */",
                         method(gateway,"private Function<Visits, OwnerDetails> addVisitsToOwner("))
    path = tmp/"NativeChecks.java"
    path.write_text(java,encoding="utf-8")
    command("javac","-encoding","UTF-8","--release","17","-d",tmp,path)
    rows=[json.loads(s) for s in command("java","-cp",os.pathsep.join(map(str,[tmp,h2])),
                                        "NativeChecks",schema).splitlines()]
    source, = (ARCHIVE/"eshop").rglob("OrderStatusChangedToPaidIntegrationEventHandler.cs")
    cs = (HERE/"InventoryCheck.cs.in").read_text(encoding="utf-8").replace(
        "/* REMOVE_STOCK */",method(cache/"catalog.cs","public int RemoveStock(")).replace(
        "/* PAID_HANDLER */",method(source,"public async Task Handle("))
    (tmp/"Inventory.cs").write_text(cs,encoding="utf-8")
    ps = """$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot Inventory.cs)
$rows = @(
  [InventoryCheck]::Run(5,@(1),@(2))
  [InventoryCheck]::Run(2,@(1),@(5))
  [InventoryCheck]::Run(0,@(1),@(2))
  [InventoryCheck]::Run(5,@(2),@(2))
  [InventoryCheck]::Run(2,@(1,1),@(2,1))
)
ConvertTo-Json -InputObject $rows -Depth 6 -Compress
"""
    script=tmp/"inventory.ps1"
    script.write_text(ps,encoding="utf-8")
    inventory=json.loads(command("pwsh","-NoProfile","-File",script))
    observed=[(r["tracked"],r["saved"],r["saves"],r["error"]) for r in inventory]
    assert observed==[(3,3,1,None),(0,0,1,None),(0,0,0,"CatalogDomainException"),(5,5,1,None),
                      (0,2,0,"CatalogDomainException")]
    rows.extend(dict(system="eshop",**r) for r in inventory)
    executor, = (ARCHIVE/"banking").rglob("TransferExecutor.cs")
    transfer = (HERE/"TransferCheck.cs.in").read_text(encoding="utf-8").replace(
        "/* TRANSFER_METHOD */",method(executor,"public async Task ExecuteAsync("))
    (tmp/"Transfer.cs").write_text(transfer,encoding="utf-8")
    script.write_text("""$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot Transfer.cs)
$rows=@([TransferCheck]::Run(@(201,201));[TransferCheck]::Run(@(400));[TransferCheck]::Run(@(201,400)))
ConvertTo-Json -InputObject $rows -Depth 5 -Compress
""",encoding="utf-8")
    transfers=json.loads(command("pwsh","-NoProfile","-File",script))
    for row in transfers:
        calls=row["requests"]
        codes=row["responseCodes"]
        assert len(calls)==len(codes) and [r["Amount"] for r in calls]==[-25,25][:len(codes)]
        assert [r["AccountId"] for r in calls]==["account-0001","account-0002"][:len(codes)]
        assert all(r["RelatedTransactionId"]=="transfer-17" for r in calls)
        assert (row["outcome"]=="returned")==(codes==[201,201])
        rows.append(dict(system="banking",condition="transfer-executor",**row))
    return rows


def run(cache,h2):
    verified_inputs(cache)
    if not h2.is_file():
        raise FileNotFoundError("Supply the H2 2.2.224 JAR with --h2")
    rows=onyx(cache)+banking(ARCHIVE)+weknora(cache)+weknora_chat(cache)+wrenai(EVIDENCE)
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        output=temp/"js.json"
        command("node",HERE/"handlers.cjs",cache,ARCHIVE,output)
        rows.extend(json.loads(output.read_text(encoding="utf-8")))
        rows.extend(compiled_cases(cache,temp,h2))
    counts=Counter(r["system"] for r in rows)
    if len(counts)!=10:
        raise ValueError("Missing system results")
    paths = {
        "immich":[cache/"immich.ts"],"onyx":[cache/"onyx.py"],
        "wrenai":[EVIDENCE/"wrenai-probe.jsonl"],"weknora":[cache/"weknora.py",cache/"weknora_mcp.py"],
        "aks-store":[ARCHIVE/"aks-store/src/order-service/routes/root.js"],
        "banking":[next((ARCHIVE/"banking").rglob(f)) for f in ("agent_tools.py","TransferExecutor.cs")],
        "eshop":[cache/"catalog.cs",next((ARCHIVE/"eshop").rglob("OrderStatusChangedToPaidIntegrationEventHandler.cs"))],
        "otel":[ARCHIVE/"otel/src/frontend/pages/api/checkout.ts"],
        "petclinic":[next((ARCHIVE/"petclinic").rglob(f)) for f in ("ApiGatewayController.java","schema.sql")],
        "quarkus":[next((ARCHIVE/"heroes").rglob("FightService.java"))],
    }
    sources = {}
    for system, files in paths.items():
        sources[system]=[{"path":(path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name),
                          "sha256_lf":hashlib.sha256((path.read_text(encoding="utf-8-sig").rstrip("\n")+"\n").encode()).hexdigest()}
                         for path in files]
    return {"counts":dict(sorted(counts.items())),"sources":sources,"cases":rows}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-cache",type=Path,default=ROOT/"data/repositories/2026-11-23-components")
    parser.add_argument("--h2",type=Path,default=Path.home()/".m2/repository/com/h2database/h2/2.2.224/h2-2.2.224.jar")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=run(args.source_cache.resolve(),args.h2)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["counts"]))

