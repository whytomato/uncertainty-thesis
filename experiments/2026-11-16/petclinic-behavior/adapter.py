"""Explicit finite I/O abstraction, not a hand-authored state machine.

Inputs select the most recently created owner and pet. new_owner starts a new
selected chain; repeated creates still issue POST and create additional rows.
No operation is skipped based on existence. Counts retain 0, 1, >=2; raw counts
and IDs remain in evidence. Reset uses fresh object namespaces, not DB deletion.
"""
import json, time
from aalpy.base import SUL
from runtime import BASE, http

ALPHABET = ['new_owner','add_pet','add_visit','aggregate','read_visits','rename_pet','invalid_owner','invalid_pet']

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def bucket(n):
    if type(n) is not int or n<0:raise ValueError('Invalid count')
    return str(n) if n<2 else '2+'
def body_kind(value):
    if value is None:return 'null'
    if value=='':return 'empty'
    if isinstance(value,dict):return 'object'
    if isinstance(value,list):return 'array'
    raise ValueError('Unexpected plain-text response; no fallback classification')

def project(owner_event,visits_event,owner_id,pet_id):
    if owner_event['status']!=200 or visits_event['status']!=200:
        raise ValueError('Observation failed; cannot replace with an empty state')
    owner,visits=owner_event['response'],visits_event['response']
    if owner is not None and (not isinstance(owner,dict) or owner.get('id')!=owner_id or not isinstance(owner.get('pets'),list)):
        raise ValueError('Missing or wrong owner observation')
    if not isinstance(visits,list) or any(v.get('petId')!=pet_id for v in visits):
        raise ValueError('Missing or wrong visit observation')
    pets=[] if owner is None else owner['pets']
    if len({p['id'] for p in pets})!=len(pets):raise ValueError('Duplicate pet IDs')
    selected=[p for p in pets if p['id']==pet_id]
    return {'owner_present':owner is not None,'owner_pet_count':bucket(len(pets)),
            'selected_pet_present':bool(selected),
            'selected_pet_name':selected[0]['name'] if selected else None,
            'selected_pet_visit_count':bucket(len(visits))}

class PetclinicSUL(SUL):
    def __init__(self,dest):
        super().__init__();self.dest=dest;self.phase='training';self.qid=0;self.event_id=0
        self.event_file=(dest/'http.jsonl').open('w');self.query_file=(dest/'queries.jsonl').open('w')
        self.completed=[];self.active=None;self.last_progress=time.monotonic()
    def call(self,method,path,body=None,role='action'):
        e=http(method,BASE+path,body);self.event_id+=1
        e.update(event_id=self.event_id,query_id=self.qid,phase=self.phase,role=role)
        self.event_file.write(canonical(e)+'\n');self.event_file.flush()
        if e['status']>=500:raise RuntimeError('Service error retained in http.jsonl: '+str(e['event_id']))
        return e
    def snapshot(self):
        o=self.call('GET',f'/api/customer/owners/{self.owner}',role='observation')
        v=self.call('GET',f'/api/visit/owners/{self.owner}/pets/{self.pet}/visits',role='observation')
        obs=project(o,v,self.owner,self.pet)
        return {'value':obs,'events':[o['event_id'],v['event_id']]}
    def missing(self):
        self.ref+=1
        return 1000000000+self.qid*1000+self.ref
    def pre(self):
        if self.active is not None:raise RuntimeError('Previous query not closed')
        self.qid+=1;self.ref=0;self.owner=self.missing();self.pet=self.missing()
        self.active={'id':self.qid,'phase':self.phase,'steps':[],'started_ns':time.time_ns()}
        self.before=self.snapshot();self.active['initial']=self.before
        if self.before['value']!={'owner_present':False,'owner_pet_count':'0','selected_pet_present':False,'selected_pet_name':None,'selected_pet_visit_count':'0'}:
            raise RuntimeError('Fresh namespace is not empty')
    def post(self):
        if self.active is not None:
            self.active['finished_ns']=time.time_ns();self.completed.append(self.active)
            self.query_file.write(canonical(self.active)+'\n');self.query_file.flush();self.active=None
        if time.monotonic()-self.last_progress>20:
            print(f'progress phase={self.phase} queries={self.qid} http={self.event_id}',flush=True);self.last_progress=time.monotonic()
    def step(self,letter):
        if letter not in ALPHABET:raise ValueError(letter)
        refs={'owner':self.owner,'pet':self.pet}
        owner_body={'firstName':'ModelOwner','lastName':'Research','address':'1 Test Road','city':'Testville','telephone':'1234567890'}
        pet_body={'name':'ModelPet','birthDate':'2024-01-01','typeId':2}
        if letter in ('new_owner','invalid_owner'):
            if letter=='invalid_owner':owner_body['telephone']='invalid'
            e=self.call('POST','/api/customer/owners',owner_body)
            if letter=='new_owner' and e['status']==201:
                self.owner=e['response']['id'];self.pet=self.missing()
        elif letter in ('add_pet','invalid_pet'):
            if letter=='invalid_pet':pet_body['name']=''
            e=self.call('POST',f'/api/customer/owners/{self.owner}/pets',pet_body)
            if letter=='add_pet' and e['status']==201:self.pet=e['response']['id']
        elif letter=='add_visit':
            e=self.call('POST',f'/api/visit/owners/{self.owner}/pets/{self.pet}/visits',{'date':'2026-11-16','description':'ModelVisit'})
        elif letter=='aggregate':e=self.call('GET',f'/api/gateway/owners/{self.owner}')
        elif letter=='read_visits':e=self.call('GET',f'/api/visit/owners/{self.owner}/pets/{self.pet}/visits')
        elif letter=='rename_pet':
            pet_body['name']='EditedPet';e=self.call('PUT',f'/api/customer/owners/{self.owner}/pets/{self.pet}',pet_body)
        after=self.snapshot()
        result={'status':e['status'],'body_kind':body_kind(e['response']),'observed':after['value']}
        if letter=='aggregate' and isinstance(e['response'],dict):
            aggregate=e['response']
            if aggregate.get('id')!=self.owner:raise ValueError('Aggregate wrong owner')
            pets=aggregate['pets'];selected=[p for p in pets if p['id']==self.pet]
            result['aggregate']={'pet_count':bucket(len(pets)),
                'selected_pet_name':selected[0]['name'] if selected else None,
                'selected_pet_visits':bucket(len(selected[0]['visits'])) if selected else None}
            if result['aggregate']['pet_count']!=after['value']['owner_pet_count']:raise ValueError('Aggregate pet count differs from Customers')
            if selected and (result['aggregate']['selected_pet_visits']!=after['value']['selected_pet_visit_count'] or result['aggregate']['selected_pet_name']!=after['value']['selected_pet_name']):
                raise ValueError('Aggregate does not match independent services')
        output=canonical(result)
        self.active['steps'].append({'input':letter,'output':output,'action_event':e['event_id'],
                                    'refs_before':refs,'refs_after':{'owner':self.owner,'pet':self.pet},
                                    'before':self.before,'after':after})
        self.before=after
        return output
    def close(self):
        if self.active is not None:
            self.active['incomplete']=True;self.post()
        self.event_file.close();self.query_file.close()
