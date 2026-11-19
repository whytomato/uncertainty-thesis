"""No-slash POST must reach authentication, not be redirected to port 80."""
import requests,json
from pathlib import Path
def main():
 rows=[]
 for path in ['/api/transfers','/api/transactions']:
  r=requests.post('http://127.0.0.1:45600'+path,json={},allow_redirects=False,timeout=15)
  rows.append(dict(path=path,status=r.status_code,location=r.headers.get('Location')))
  assert r.status_code==401 and 'Location' not in r.headers,rows
 (Path(__file__).resolve().parents[1]/'evidence/banking/gateway-no-redirect.json').write_text(json.dumps(rows,indent=2))
 print('PASS: both gateway POST routes reach authentication without redirects')
if __name__=='__main__':main()
