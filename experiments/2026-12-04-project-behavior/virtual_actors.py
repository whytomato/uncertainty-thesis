import json
import os
from pathlib import Path
import subprocess
import sys
import time
from petclinic_http import request


def run(compose, bin_dir):
    def endpoint(svc,port):
        address=subprocess.check_output(["docker","compose","-p","thesis-20261204-model","-f",str(compose),"port",svc,str(port)],text=True).strip()
        assert address.startswith("127.0.0.1:")
        return "http://"+address
    orders=endpoint("order-service",3000)
    backend=endpoint("makeline-service",3001)
    def pending():
        status, rows=request(backend+"/order/fetch")
        assert status==200
        return {r["orderId"]:r for r in rows or []}
    before=pending()
    env=dict(os.environ,ORDERS_PER_HOUR="1",ORDER_SERVICE_URL=orders+"/",MAKELINE_SERVICE_URL=backend)
    customer=subprocess.Popen([str(bin_dir/"virtual-customer.exe")],env=env,stdout=subprocess.DEVNULL)
    try:
        for _ in range(100):
            current=pending()
            new=current.keys()-before.keys()
            if new:break
            if customer.poll() is not None:raise RuntimeError("customer stopped")
            time.sleep(.15)
        assert len(new)==1
        key,=new
        assert current[key]["items"] and current[key]["status"]==0
    finally:
        customer.terminate()
        customer.wait(timeout=10)
    subprocess.run([str(bin_dir/"virtual-worker.exe")],env=dict(env,ORDERS_PER_HOUR="0"),check=True,
                   timeout=40,stdout=subprocess.DEVNULL)
    status,updated=request(backend+"/order/"+key)
    assert status==200 and updated["status"]==1 and key not in pending()
    assert updated["customerId"]==current[key]["customerId"] and updated["items"]==current[key]["items"]
    return {"order_id":key,"item_count":len(updated["items"]),"before":current[key]["status"],"after":updated["status"],
            "same_customer_and_items":True,"pending_after":False}


if __name__=="__main__":
    out=run(Path(sys.argv[1]),Path(sys.argv[2]).resolve())
    Path(sys.argv[3]).write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
