"""Replay archived observations through the locator and validate on fresh component executions."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT/"experiments/2026-10-21-repository-screening/outputs/evidence/sources"
CACHE = ROOT/"data/repositories/2026-11-23-components"
DOMAIN = ROOT/"experiments/2026-11-16/eshop-uml-behavior/source"
PREV = HERE.parent/"2026-11-23-business-interventions"
REVIEW = HERE.parent/"2026-11-25-review"
PROBES = next(HERE.parent.glob("2026-11-19-*/状态与不确定性/证据"))
sys.path[:0] = [str(ROOT/"src"), str(PREV)]
from locate_record_branch import build_index, compare_branch_runs, records, select
from python_components import onyx
from runpy import run_path

# Only repository-level search scopes and record schemas. No source symbol, guard or line is a query input.
ROOTS = {
    "eshop": [ARCHIVE/"eshop", DOMAIN, CACHE/"catalog.cs"],
    "onyx": [CACHE/"onyx.py"],
    "immich": [CACHE/"immich.ts", CACHE/"immich-web"],
    "otel": [ARCHIVE/"otel"],
    "aks-store": [ARCHIVE/"aks-store"],
    "banking": [ARCHIVE/"banking"],
    "weknora": [CACHE/"weknora.py", CACHE/"weknora_mcp.py"],
}


def rel(p):
    return p.relative_to(ROOT).as_posix()


def digest(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def execute(*args):
    p = subprocess.run(list(map(str,args)), capture_output=True, encoding="utf-8",
                       errors="replace", timeout=120)
    if p.returncode:
        raise RuntimeError(p.stderr[-4000:] or p.stdout[-4000:])
    return json.loads(p.stdout)


def corpus(indices):
    groups = {}
    hashes = {}
    def observe(system, path, n, field, kind, value):
        key = (system, kind, field.split(".")[-1], json.dumps(value, sort_keys=True))
        if key not in groups:
            groups[key] = {"system":system,"kind":kind,"field":key[2],"value":value,"count":0,
                           "witnesses":[],**indices[system].query(kind,value,key[2])}
        g = groups[key]
        g["count"] += 1
        if len(g["witnesses"]) < 3:
            g["witnesses"].append({"file":rel(path),"row":n,"field":field})
    # For JSONL, row = 1-based line. For results.json, row = 1-based position in cases[].
    for name, system, fields in [
        ("eshop","eshop",[("actual.events","event")]),
        ("onyx","onyx",[("blocked.has_associations","field"),("deleted.has_associations","field")]),
        ("onyx-first","onyx",[("result.has_associations","field")])
    ]:
        path = PROBES/(name+"-probe.jsonl")
        hashes[rel(path)] = digest(path)
        for n, row in enumerate(records(path),1):
            for field, kind in fields:
                observe(system,path,n,field,kind,select(row,field))
    path = PREV/"results.json"
    hashes[rel(path)] = digest(path)
    fields = {"immich":("result","return"),"otel":("handlerStatus","status"),
              "aks-store":("handlerReply","status"),"banking":("outcome","message"),
              "weknora":("error","message")}
    for n, row in enumerate(json.loads(path.read_text(encoding="utf-8"))["cases"],1):
        system = row["system"]
        if system in fields:
            field, kind = fields[system]
            if field in row:
                observe(system,path,n,field,kind,row[field])
    return list(groups.values()),hashes


def onyx_replays():
    path = CACHE/"onyx.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    branches = {n.lineno:n for n in ast.walk(tree) if isinstance(n,ast.If) and n.test.end_lineno==n.lineno}
    for p,a in ((0,0),(2,0),(0,2),(2,2)):
        lines = set()
        preceding, guards, boundary = {}, [], {}
        def trace(frame,event,arg):
            if frame.f_code.co_filename != str(path):
                return None
            if event == "line":
                lines.add(frame.f_lineno)
                branch = branches.get(preceding.get(frame))
                if branch is not None:
                    arm = branch.body[0].lineno <= frame.f_lineno <= branch.body[-1].end_lineno
                    guards.append({"line":branch.lineno,"arm":arm})
                preceding[frame] = frame.f_lineno
            elif event == "return":
                preceding.pop(frame,None)
                if not boundary and hasattr(arg,"has_associations"):
                    boundary.update(guards=list(guards),lines=sorted(lines),line=frame.f_lineno)
            return trace
        previous = sys.gettrace()
        try:
            sys.settrace(trace)
            observed, = onyx(CACHE,[(p,a)])
        finally:
            sys.settrace(previous)
        if not boundary:
            raise ValueError("Missing observed response boundary")
        yield {"system":"onyx","input":{"projects":p,"assistants":a},"output":observed,
               "lines":boundary["lines"],"guards":boundary["guards"],"response_line":boundary["line"],
               "guards_including_readback":guards}


def stream_replays():
    from requests import RequestException
    path = CACHE/"weknora_mcp.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    method, = [n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="_consume_sse_stream"]
    unit = ast.parse("from __future__ import annotations")
    unit.body.append(method)
    import logging
    scope = dict(json=json,logger=logging.getLogger(__name__),RequestException=RequestException,
                 MAX_SSE_EVENT_BYTES=65536,WEKNORA_CHAT_TIMEOUT=3)
    exec(compile(unit,str(path),"exec"),scope)
    for complete in (False,True):
        frames=[{"response_type":"answer","content":"A"}]
        if complete:
            frames.append({"response_type":"complete"})
        class Response:
            def __enter__(self): return self
            def __exit__(self,*exc): pass
            def raise_for_status(self): pass
            def iter_lines(self):
                for data in frames:
                    yield ("data: "+json.dumps(data)).encode()
                    yield b""
        client = SimpleNamespace(session=SimpleNamespace(post=lambda *a,**kw:Response()))
        lines = set()
        def trace(frame,event,arg):
            if frame.f_code.co_filename != str(path): return None
            if event=="line": lines.add(frame.f_lineno)
            return trace
        previous = sys.gettrace()
        try:
            sys.settrace(trace)
            try:
                result = scope[method.name](client,"fixture",{})
                output = {"error":None,"answer":result["answer"]}
            except RequestException as exc:
                output = {"error":str(exc)}
        finally:
            sys.settrace(previous)
        expected = {"error":None,"answer":"A"} if complete else {"error":"SSE stream ended before complete event"}
        if output != expected:
            raise AssertionError(output)
        yield {"system":"weknora","input":{"complete":complete},"output":output,"lines":sorted(lines)}


def instrument_cs(source, enabled):
    if not enabled:
        return source
    # These two pinned components use brace blocks. Keep line coordinates from the unmodified file.
    def replace(m):
        line = source.count("\n",0,m.start())+1
        return f"if (BranchWitness.Mark({line}, ({m[1]})))"
    return re.sub(r"\bif \(([^\n{}]*(?:\n\s+[^{};\n]+)*)\)(?=\s*\{)",replace,source)


def cs_replays(tmp):
    methods = run_path(str(PREV/"run.py"))["method"]
    inputs = [{"before":before,"action":action}
              for before in ("Submitted","AwaitingValidation","StockConfirmed","Paid","Shipped")
              for action in ("SetAwaitingValidationStatus","SetStockConfirmedStatus","SetPaidStatus",
                             "SetShippedStatus","SetCancelledStatus")]
    path = tmp/"inputs.json"
    path.write_text(json.dumps(inputs),encoding="utf-8")
    order, = DOMAIN.rglob("Order.cs")
    transfer, = (ARCHIVE/"banking").rglob("TransferExecutor.cs")
    results = []
    for enabled in (False,True):
        work = tmp/str(enabled)
        shutil.copytree(DOMAIN,work/"source")
        domain_copy = work/"source"/order.relative_to(DOMAIN)
        domain_copy.write_text(instrument_cs(order.read_text(encoding="utf-8-sig"),enabled),encoding="utf-8")
        original = transfer.read_text(encoding="utf-8-sig")
        modified = work/"TransferExecutor.cs"
        modified.write_text(instrument_cs(original,enabled),encoding="utf-8")
        part = methods(modified,"public async Task ExecuteAsync(")
        harness = (PREV/"TransferCheck.cs.in").read_text(encoding="utf-8")
        (work/"Transfer.cs").write_text(harness.replace("/* TRANSFER_METHOD */",part),encoding="utf-8")
        fixture = (REVIEW/"OrderFixture.cs").read_text(encoding="utf-8")
        # Drop setup hits before invoking the requested domain action.
        anchor = "order.ClearDomainEvents();"
        if fixture.count(anchor)!=1:
            raise ValueError("Order fixture boundary changed")
        fixture = fixture.replace(anchor,anchor+"\n        BranchWitness.Hits.Clear();")
        fixture += """
public static class BranchWitness {
    public static List<object> Hits = new();
    public static bool Mark(int line, bool arm) { Hits.Add(new {line, arm}); return arm; }
}
"""
        (work/"Fixture.cs").write_text(fixture,encoding="utf-8")
        results.append(execute("pwsh","-NoProfile","-File",HERE/"trace_cs.ps1",work/"source",
                               work/"Fixture.cs",work/"Transfer.cs",path))
    plain, marked = results
    for a,b in zip(plain,marked,strict=True):
        if {k:v for k,v in a.items() if k!="trace"} != {k:v for k,v in b.items() if k!="trace"}:
            raise ValueError("Instrumentation changed a C# business result")
        if not b["trace"]:
            raise ValueError("Missing C# execution trace")
        yield b


def replay(indices,tmp):
    otel, = (ARCHIVE/"otel").rglob("checkout.ts")
    aks = ARCHIVE/"aks-store/src/order-service/routes/root.js"
    js = execute("node",HERE/"trace_handlers.cjs",CACHE/"immich.ts",otel,aks)
    for row in [*js,*onyx_replays(),*stream_replays(),*cs_replays(tmp)]:
        system, out = row["system"], row["output"]
        if system == "eshop":
            q = ("event",out["events"],"")
        elif system == "onyx":
            q = ("field",out["hasAssociations"],"has_associations")
        elif system == "banking":
            q = ("message",out["outcome"],"")
        elif system == "weknora":
            q = ("message",out["error"],"")
        else:
            q = ("return" if system=="immich" else "status",out["value"],"")
        answer = indices[system].query(*q)
        # The harness supplies the code unit under execution only to the validator.
        # A matching line number from another source file cannot validate a candidate.
        source = {"eshop":next(DOMAIN.rglob("Order.cs")),"onyx":CACHE/"onyx.py",
                  "banking":next((ARCHIVE/"banking").rglob("TransferExecutor.cs")),
                  "immich":CACHE/"immich.ts","otel":otel,"aks-store":aks,"weknora":CACHE/"weknora_mcp.py"}[system]
        hits = []
        for site in answer["candidates"]:
            if site["file"] != rel(source):
                continue
            guards = site["guards"]
            if system in ("immich","otel","aks-store"):
                observed = site["line"] in row["returns"] and all(
                    {"line":g["line"],"arm":g["arm"]} in row["guards"] for g in guards)
            elif system in ("onyx","weknora"):
                observed = site["line"] in row["lines"] and all(
                    {"line":g["line"],"arm":g["arm"]} in row.get("guards",[]) for g in guards)
            else:
                # C# replays record the guard evaluation and the emitted output, not a sink-line trace.
                observed = bool(guards) and all({"line":g["line"],"arm":g["arm"]} in row["trace"] for g in guards)
            if observed:
                hits.append(site["line"])
        yield {**row,"source":rel(source),"observation":q[1],"static_state":answer["state"],
               "candidate_lines":[[s["file"],s["line"]] for s in answer["candidates"]],
               "corroborated_lines":hits}


def main():
    indices = {s:build_index(paths,ROOT) for s,paths in ROOTS.items()}
    groups, hashes = corpus(indices)
    # Remove repository identity as well as the source-file hint. Include unrelated archived repositories.
    pool = build_index([ARCHIVE, CACHE, DOMAIN], ROOT)
    pooled = []
    for i,g in enumerate(groups,1):
        found = pool.query(g["kind"], g["value"], g["field"])
        local = {(s["file"],s["line"]) for s in g["candidates"]}
        wide = {(s["file"],s["line"]) for s in found["candidates"]}
        if not local <= wide:
            raise AssertionError("Candidate lost when widening the source scope")
        pooled.append({"group":i,"system":g["system"],"value":g["value"],"state":found["state"],
                       "candidates":found["candidates"],"extra_sites":len(wide-local)})
    with tempfile.TemporaryDirectory() as tmp:
        trials = list(replay(indices,Path(tmp)))
    cohorts = {}
    for n,t in enumerate(trials,1):
        t["id"] = n
        action = t["input"]["action"] if t["system"]=="eshop" else "component"
        group = cohorts.setdefault((t["system"],t["source"],action),[])
        group.append({"id":n,"output":t["observation"],"guards":t.get("guards",t.get("trace",[]))})
    contrasts = [{"system":s,"source":p,"action":a,**c} for (s,p,a),rows in cohorts.items()
                 for c in compare_branch_runs(rows)]
    late_control = compare_branch_runs([{"id":t["id"],"output":t["observation"],
                          "guards":t["guards_including_readback"]} for t in trials if t["system"]=="onyx"])
    result = {"inputs_sha256_lf":hashes,"sources":{s:{"sha256_lf":ix.files,"skipped":ix.skipped}
              for s,ix in indices.items()},"groups":groups,"replays":trials,"branch_contrasts":contrasts,
              "onyx_including_later_readback":late_control,
              "mixed_scope":{"source_sha256_lf":pool.files,"skipped":pool.skipped,"groups":pooled}}
    path = HERE/"results.json"
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for system in ROOTS:
        gs = [g for g in groups if g["system"]==system]
        ts = [t for t in trials if t["system"]==system]
        print(system, sum(g["count"] for g in gs), dict(Counter(g["state"] for g in gs)),
              "replays",len(ts),"corroborated",sum(bool(t["corroborated_lines"]) for t in ts))


if __name__=="__main__":
    main()
