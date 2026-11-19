"""Reuse historical business sequence and raw responses; never invent snapshots."""
import json, shutil
from urllib.parse import urlsplit
from runtime import ROOT,HIST,sha

def archive():
    dest=ROOT/'historical';dest.mkdir(exist_ok=True)
    source=HIST/'outputs/evidence/petclinic-results.json'
    target=dest/source.name;shutil.copyfile(source,target)
    events=json.loads(target.read_text());steps=[];owner=None;pet=None
    for i,e in enumerate(events):
        if e.get('kind')!='http':continue
        path=urlsplit(e['url']).path;label=None
        if owner is None and e['method']=='POST' and path=='/api/customer/owners' and e['status']==201:
            owner=e['response']['id'];label='new_owner'
        elif owner is not None and pet is None and e['method']=='POST' and path==f'/api/customer/owners/{owner}/pets' and e['status']==201:
            pet=e['response']['id'];label='add_pet'
        elif pet is not None and e['method']=='POST' and path==f'/api/visit/owners/{owner}/pets/{pet}/visits':label='add_visit'
        elif pet is not None and e['method']=='GET' and path==f'/api/gateway/owners/{owner}':label='aggregate'
        if label:steps.append({'input':label,'pointer':'/'+str(i),'status':e['status']})
        if label=='aggregate':break
    if [s['input'] for s in steps]!=['new_owner','add_pet','add_visit','aggregate']:raise ValueError('Historical chain missing')
    data={'source':str(source),'copy':'historical/'+target.name,'sha256':sha(target),'steps':steps,
          'reuse':'derive real seed sequence; compare HTTP status and object relationships; replay with fresh objects',
          'not_reused_as_learning_outputs':'historical trace lacks per-step before/after snapshots and uses an older runtime; no fabricated missing fields'}
    (dest/'manifest.json').write_text(json.dumps(data,indent=2));return data
