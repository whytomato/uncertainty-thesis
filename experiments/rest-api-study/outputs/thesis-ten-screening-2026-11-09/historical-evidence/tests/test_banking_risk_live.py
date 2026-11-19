"""Missing Foundry must not become a successful zero-risk assessment."""
import argparse,json,secrets,time,uuid
from pathlib import Path
import requests
def main():
 p=argparse.ArgumentParser();p.add_argument('--baseline',action='store_true');a=p.parse_args()
 username='riskprobe_'+uuid.uuid4().hex[:10];password=secrets.token_urlsafe(24);session=requests.Session()
 r=session.post('http://127.0.0.1:45600/api/auth/register',json=dict(username=username,password=password,email=username+'@example.com',firstName='Research',lastName='RiskProbe'),timeout=30);assert r.status_code==201
 r=session.post('http://127.0.0.1:45600/api/auth/login',json=dict(username=username,password=password),timeout=30);assert r.status_code==200
 session.headers['Authorization']='Bearer '+r.json()['token'];password=None
 body=dict(transactionId='research-risk-unavailable',accountId='research-synthetic-account',amount=25,type='Transfer',category='Transfer',description='Failure transparency probe')
 start=time.time();r=session.post('http://127.0.0.1:45622/detect',json=body,timeout=30);end=time.time()
 events=[dict(kind='http',start=start,end=end,time=end,seconds=end-start,method='POST',url='http://127.0.0.1:45622/detect',status=r.status_code,request=body,response=r.json())]
 out=Path(__file__).resolve().parents[1]/'evidence/banking'/('risk-baseline-events.json' if a.baseline else 'risk-fixed-events.json')
 out.write_text(json.dumps(events,indent=2))
 if a.baseline:assert r.status_code==200 and r.json()['riskScore']==0 and 'no_analyzers' in r.json()['flags'],r.text
 else:assert r.status_code==503 and 'riskScore' not in r.json(),r.text
 events.append(dict(kind='verified',time=time.time(),case='banking_risk_missing_provider_'+('baseline' if a.baseline else 'fixed'),facts={'status':r.status_code,'response':r.json()}));out.write_text(json.dumps(events,indent=2))
 print('PASS baseline characterization' if a.baseline else 'PASS: missing real provider is HTTP 503, no invented risk score')
if __name__=='__main__':main()
