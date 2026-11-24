"""Business checks with pinned Python functions and fresh in-memory databases."""
import ast
import builtins
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import logging
import re
import sqlite3
import threading
from types import SimpleNamespace as NS
from typing import List, Optional

from sqlalchemy import Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, relationship, Session
import requests


def selected_definitions(path, names, scope, *, route=False):
    """Run original bodies. FastAPI defaults and decorators belong to the HTTP boundary."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    selected = [n for n in tree.body if getattr(n, "name", None) in names or
                isinstance(n, ast.Assign) and any(getattr(t, "id", "") in names for t in n.targets)]
    if len(selected) != len(names):
        raise ValueError(f"Missing definitions in {path}")
    if route:
        for n in selected:
            n.decorator_list = []
            n.args.defaults = []
    unit = ast.parse("from __future__ import annotations")
    unit.body.extend(selected)
    exec(compile(unit, str(path), "exec"), scope)
    return scope


def onyx(cache, cases=None, observe=None):
    base = declarative_base()

    class File(base):
        __tablename__ = "files"
        id = Column(Integer, primary_key=True)
        status = Column(String)
        user_id = Column(Integer)
        projects = relationship("Project")
        assistants = relationship("Assistant")

    class Project(base):
        __tablename__ = "projects"
        id = Column(Integer, primary_key=True)
        name = Column(String)
        file_id = Column(Integer, ForeignKey("files.id"))

    class Assistant(base):
        __tablename__ = "assistants"
        id = Column(Integer, primary_key=True)
        name = Column(String)
        file_id = Column(Integer, ForeignKey("files.id"))

    class HttpError(Exception):
        def __init__(self, status_code, detail):
            self.status_code = status_code
            super().__init__(detail)

    def boundary_import(name, *args, **kwargs):
        if name == "onyx.background.task_utils":
            return NS(drain_delete_loop=lambda tenant: None)
        return builtins.__import__(name, *args, **kwargs)

    scope = dict(__builtins__={**vars(builtins), "__import__": boundary_import},
                 UserFile=File, UserFileDeleteResult=NS, UserFileStatus=NS(DELETING="DELETING"),
                 DISABLE_VECTOR_DB=True, get_current_tenant_id=lambda: "fixture",
                 UserFileSnapshot=NS(from_model=lambda row: row.status), HTTPException=HttpError,
                 logger=logging.getLogger(__name__))
    selected_definitions(cache/"onyx.py", {"get_user_file","delete_user_file"}, scope, route=True)
    engine = create_engine("sqlite://")
    base.metadata.create_all(engine)
    rows = []
    try:
        conditions = [(0,0),(1,0),(0,1),(1,1),(0,2)] if cases is None else cases
        for idx, condition in enumerate(conditions, 1):
            p, a = condition[:2]
            primary = condition[2] if len(condition) == 3 else False
            if primary and not p:
                raise ValueError("A selected project requires a project association")
            with Session(engine) as db:
                db.add(File(id=idx,status="COMPLETED",user_id=1,
                            projects=[Project(name="primary" if primary and i == 0 else f"p{i}") for i in range(p)],
                            assistants=[Assistant(name=f"a{i}") for i in range(a)]))
                db.commit()
                observed_before = {"selected_file_exists":True, "selected_file_status":db.get(File,idx).status,
                                   "selected_linked":any(project.name=="primary" for project in db.get(File,idx).projects)}
                calls = []
                bg = NS(add_task=lambda fn, tenant: calls.append(tenant))
                if observe:
                    with Session(engine) as witness:
                        prediction = observe(witness.get(File, idx))
                result = scope["delete_user_file"](idx,bg,NS(id=1),db)
            with Session(engine) as observer:
                physical = observer.get(File,idx).status
                try:
                    api = scope["get_user_file"](idx,NS(id=1),observer)
                except HttpError as e:
                    api = e.status_code
            linked = bool(p or a)
            assert result.has_associations == linked and len(calls) == int(not linked)
            assert (physical,api) == (("COMPLETED","COMPLETED") if linked else ("DELETING",404))
            assert len(result.project_names)==p and len(result.assistant_names)==a
            rows.append(dict(system="onyx",before=observed_before,projects=p,assistants=a,rowStatus=physical,
                             getFile=api,queued=len(calls),hasAssociations=result.has_associations))
            if observe:
                rows[-1]["predictionBeforeDelete"] = prediction
    finally:
        engine.dispose()
    return rows


def banking(archive):
    path, = (archive/"banking").rglob("agent_tools.py")
    fn = selected_definitions(path, {"_sanitize_account_data","_mask_account_number"}, {})["_sanitize_account_data"]
    rows = []
    for condition, original, expected in [("explicit-zero",{"balance":0},0),
            ("missing",{},0),("explicit-null",{"balance":None},None),("positive",{"balance":25},25)]:
        account = {"id":"A","accountType":"checking","currency":"USD",**original}
        actual, = fn([account])
        assert actual["balance"]==expected and actual["id"]=="A"
        rows.append(dict(system="banking",condition=condition,source=original,toolBalance=actual["balance"]))
    return rows


def weknora(cache):
    names = {"MarkdownTableUtil","_SEPARATOR_CELL","_ESCAPE_OR_PIPE","_ALIGNMENT_CELL","_CODE_FENCE"}
    util = selected_definitions(cache/"weknora.py",names,dict(re=re,List=List,Optional=Optional))["MarkdownTableUtil"]()
    rows = []
    inputs = [("ordinary","A17","room 42"),("empty-cell","A17",""),("escaped-pipe","A17",r"room A\|B")]
    for scenario, item, value in inputs:
        original = f"|item|location|\n|---|---|\n|{item}|{value}|"
        normalized = util.format_table(original)
        cells = util._split_row_cells(normalized.splitlines()[-1])
        assert cells == [item,value]
        rows.append(dict(system="weknora",condition=scenario,source=original,normalized=normalized,cells=cells))
    original="\x60\x60\x60text\n|item|location|\n|---|---|\n|A17|room 42|\n\x60\x60\x60"
    actual=util.format_table(original)
    assert actual==original
    rows.append(dict(system="weknora",condition="code-example",source=original,normalized=actual))
    return rows


def weknora_chat(cache):
    """Exercise upstream chat and SSE assembly over loopback using controlled server events."""
    tree = ast.parse((cache/"weknora_mcp.py").read_text(encoding="utf-8"))
    cls, = [n for n in tree.body if isinstance(n,ast.ClassDef) and
            any(getattr(m,"name",None)=="_consume_sse_stream" for m in n.body)]
    cls.body = [m for m in cls.body if getattr(m,"name",None) in {"chat","_consume_sse_stream"}]
    cls.decorator_list=[]; cls.bases=[]
    unit=ast.parse("from __future__ import annotations")
    unit.body.append(cls)
    scope=dict(json=json,logger=logging.getLogger(__name__),RequestException=requests.RequestException,
               WEKNORA_CHAT_TIMEOUT=3,MAX_SSE_EVENT_BYTES=65536)
    exec(compile(unit,"weknora_mcp.py","exec"),scope)
    client=scope[cls.name]()
    answer={"response_type":"answer","content":"The room is A17."}
    references={"response_type":"references","knowledge_references":[{"id":"chunk-17"}]}
    complete={"response_type":"complete"}
    cases={"answer-only":[answer,complete],"with-reference":[references,answer,complete],
           "reference-after-answer":[answer,references,complete],"missing-completion":[answer,references]}
    rows=[]

    class Stream(BaseHTTPRequestHandler):
        def do_POST(self):
            name=self.path.rsplit("/",1)[-1]
            body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if body.get("knowledge_base_ids")!=["kb-A"] or name not in cases:
                self.send_error(400)
                return
            self.send_response(200)
            self.send_header("Content-Type","text/event-stream")
            self.end_headers()
            for event in cases[name]:
                self.wfile.write(("data: "+json.dumps(event)+"\n\n").encode())
        def log_message(self,*_args):
            pass

    with HTTPServer(("127.0.0.1",0),Stream) as server, requests.Session() as session:
        session.trust_env=False
        client.session=session
        client.base_url=f"http://127.0.0.1:{server.server_port}"
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            for name in cases:
                try:
                    value=client.chat(name,"Where is the room?",["kb-A"])
                except requests.RequestException as exc:
                    if name!="missing-completion" or "ended before complete" not in str(exc):
                        raise
                    rows.append(dict(system="weknora",condition=name,returned=False,error="incomplete stream"))
                    continue
                assert name!="missing-completion" and value["answer"]==answer["content"]
                ids=[r["id"] for r in value["references"]]
                assert ids==([] if name=="answer-only" else ["chunk-17"])
                rows.append(dict(system="weknora",condition=name,returned=True,answer=value["answer"],references=ids))
        finally:
            server.shutdown()
            thread.join()
    return rows


def wrenai(evidence):
    original=[json.loads(l) for l in (evidence/"wrenai-probe.jsonl").read_text(encoding="utf-8").splitlines()]
    sql, = [r["sql"] for r in original if r["stage"]=="original" and r["query"]=="generated"]
    cases=[("empty",[]),("only-cancelled",[("cancelled",7)]),("paid-unknown",[("paid",None)]),
           ("paid-zero",[("paid",0)]),("offsetting",[("paid",5),("paid",-5)]),
           ("part-known",[("paid",7),("paid",None)]),("all-known",[("paid",7)])]
    rows=[]
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE public_orders(id INTEGER PRIMARY KEY, status TEXT, amount INTEGER)")
        for name,orders in cases:
            db.execute("DELETE FROM public_orders")
            db.executemany("INSERT INTO public_orders(status,amount) VALUES(?,?)",orders)
            paid=[a for s,a in orders if s=="paid"]
            known=[a for a in paid if a is not None]
            value=db.execute(sql).fetchone()[0]
            assert value==(sum(known) if known else None)
            rows.append(dict(system="wrenai",condition=name,orders=orders,value=value,paidRows=len(paid),
                             knownAmounts=len(known),complete=(len(known)==len(paid))))
    return rows

