"""Run before Hero/Villain/Locations startup; original Fight must be running."""
import pathlib,urllib.request,urllib.error,json,time
out=pathlib.Path(__file__).resolve().parents[1];rows=[]
for path in ['/api/fights/randomfighters','/api/fights/randomlocation']:
    start=time.monotonic()
    try:
        with urllib.request.urlopen('http://127.0.0.1:42002'+path,timeout=40) as r: status,body=r.status,r.read().decode()
    except urllib.error.HTTPError as r: status,body=r.code,r.read().decode()
    rows.append(dict(path=path,status=status,body=body,seconds=time.monotonic()-start))
(out/'downstream-unavailable-negative.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
assert all(x['status']>=500 for x in rows),rows
