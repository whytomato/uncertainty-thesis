"""Witness a failed insert, message release and eventual readback in the dedicated lab."""
import argparse
import datetime
import json
import subprocess
import time
import uuid
from pathlib import Path
from petclinic_http import request


def execute(compose):
    cli=["docker","compose","-p","thesis-20261204-model","-f",str(compose)]
    def run(*args):
        return subprocess.check_output([*cli,*args],text=True,stderr=subprocess.STDOUT)
    send=run("port","order-service","3000").strip()
    assert send.startswith("127.0.0.1:")
    client="retry-"+uuid.uuid4().hex[:12]
    since=datetime.datetime.now(datetime.timezone.utc).isoformat()
    # At this point the caller has already witnessed working inserts and reads.
    run("stop","documentdb")
    try:
        status,_=request("http://"+send+"/","POST",{"customerId":client,"items":[{"productId":7,"price":1,"quantity":1}]})
        assert status==201
        deadline=time.monotonic()+110
        while time.monotonic()<deadline:
            log=run("logs","--no-color","--since",since,"makeline-service")
            if "releasing message" in log:break
            time.sleep(1)
        else:raise RuntimeError("no persistence-failure witness")
    finally:
        run("up","-d","--no-deps","documentdb")
    query="JSON.stringify(db.orders.find({customerid:"+json.dumps(client)+"},{_id:0}).toArray())"
    deadline=time.monotonic()+110
    while time.monotonic()<deadline:
        try:
            reply=run("exec","-T","documentdb","mongosh","--quiet","--tls","--tlsAllowInvalidCertificates","--port","10260","-u","username","-p","password","--authenticationDatabase","admin","orderdb","--eval",query)
            rows=json.loads(reply[reply.index("["):])
            if rows:break
        except (subprocess.CalledProcessError, ValueError):pass
        time.sleep(1)
    else:raise RuntimeError("no database readback after recovery")
    assert len(rows)==1 and rows[0]["customerid"]==client and rows[0]["status"]==0
    return {"customer":client,"producer_status":status,"consumer_observation":"failed to persist order ... releasing message","data_after_recovery":{"rows_at_read":len(rows),"order_id":rows[0]["orderid"],"status":rows[0]["status"]}}


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("compose",type=Path);p.add_argument("out",type=Path)
    args=p.parse_args()
    args.out.write_text(json.dumps(execute(args.compose),indent=2)+"\n",encoding="utf-8")
