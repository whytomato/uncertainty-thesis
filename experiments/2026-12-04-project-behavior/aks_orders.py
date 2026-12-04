"""Run against a dedicated Compose project. Two synthetic orders remain in its disposable DB."""
import argparse
import json
import subprocess
import time
import uuid
from pathlib import Path
from petclinic_http import request


def run(compose):
    cli=["docker","compose","-p","thesis-20261204-model","-f",str(compose)]
    def docker(*args):
        return subprocess.check_output([*cli,*args],text=True).strip()
    def endpoint(service,port):
        address=docker("port",service,str(port))
        if not address.startswith("127.0.0.1:"):
            raise ValueError(address)
        return "http://"+address
    send=endpoint("order-service",3000)

    prefix="model-"+uuid.uuid4().hex[:10]
    clients=[prefix+"-a",prefix+"-b"]
    items=[{"productId":7,"quantity":2,"price":4.25}]
    def persisted():
        query="JSON.stringify(db.orders.find({customerid:{$in:"+json.dumps(clients)+"}},{_id:0}).toArray())"
        return json.loads(docker("exec","-T","documentdb","mongosh","--quiet","--tls","--tlsAllowInvalidCertificates",
                                 "--port","10260","-u","username","-p","password","--authenticationDatabase","admin","orderdb","--eval",query))
    def observe(path,method="GET",body=None):
        return request(store+path,method,body)
    assert not persisted()
    docker("stop","makeline-service")
    try:
        statuses=[request(send+"/","POST",{"customerId":c,"items":items})[0] for c in clients]
        assert statuses==[201,201]
        before=persisted()
        assert before==[]
    finally:
        docker("up","-d","--no-deps","makeline-service")
    store=endpoint("makeline-service",3001)
    for _ in range(90):
        dbrows=persisted()
        if len(dbrows)==2:break
        time.sleep(.4)
    assert len(dbrows)==2,dbrows
    status,pending=observe("/order/fetch")
    assert status==200
    chosen=[r for r in pending if r["customerId"] in clients]
    assert len(chosen)==2 and all(r["status"]==0 and r["items"]==items for r in chosen)
    target,control=sorted(chosen,key=lambda r:r["customerId"])
    assert target["orderId"]!=control["orderId"]
    status,body=observe("/order/"+target["orderId"])
    assert status==200 and body==target
    payload=dict(target,status=1)
    update,_=observe("/order","PUT",payload)
    assert 200<=update<300
    assert observe("/order/"+target["orderId"])==(200,payload)
    assert observe("/order/"+control["orderId"])==(200,control)
    status,later=observe("/order/fetch")
    assert status==200 and {x["customerId"] for x in later or [] if x["customerId"] in clients}=={control["customerId"]}
    stored={r["customerid"]:r["status"] for r in persisted()}
    assert stored=={target["customerId"]:1,control["customerId"]:0}
    missing_id_status,_=observe("/order/not-an-integer")
    assert missing_id_status==400
    return dict(customers=clients,submission_status=statuses,stored_while_consumer_stopped=before,
                pending_orders=chosen,update_http=update,readback_database_status=stored,invalid_id_http=missing_id_status)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("compose",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    a.out.write_text(json.dumps(run(a.compose),indent=2)+"\n",encoding="utf-8")
