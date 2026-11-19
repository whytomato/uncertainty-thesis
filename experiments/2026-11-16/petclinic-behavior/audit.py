"""Check all trace predictions, provenance, frozen holdout and actual database rows."""
import collections,csv,io,json,subprocess
from pathlib import Path
from adapter import canonical
from runtime import ROOT,JAVA,HSQL,sha

def latest():return ROOT/(ROOT/'LATEST').read_text().strip()
def jsonl(p):return [json.loads(line) for line in p.read_text().splitlines()]

def audit(dest):
    model=json.loads((dest/'model.json').read_text());qs=jsonl(dest/'queries.jsonl');http=jsonl(dest/'http.jsonl')
    transitions={(t['from'],t['input']):t for t in model['transitions']}
    support=collections.defaultdict(list);state_obs=collections.defaultdict(set)
    failures=[];train_words=set();heldout_words=set()
    for q in qs:
        state=model['initial_state'];state_obs[state].add(canonical(q['initial']['value']))
        word=tuple(s['input'] for s in q['steps'])
        (heldout_words if q['phase']=='heldout' else train_words).add(word)
        for i,s in enumerate(q['steps']):
            t=transitions[(state,s['input'])]
            if canonical(t['output'])!=s['output']:failures.append([q['id'],i])
            support[(state,s['input'])].append({'query_id':q['id'],'step_index':i,'action_event':s['action_event'],'phase':q['phase']})
            state=t['to'];state_obs[state].add(canonical(s['after']['value']))
    enriched=json.loads(json.dumps(model))
    for t in enriched['transitions']:t['witnesses']=support[(t['from'],t['input'])]
    for s in enriched['states']:s['observed_snapshots']=[json.loads(v) for v in sorted(state_obs[s['id']])]
    (dest/'model-evidence.json').write_text(json.dumps(enriched,indent=2))
    val=json.loads((dest/'validation.json').read_text())
    report={'trace_replay_mismatches':failures,'training_heldout_overlap':len(train_words & heldout_words),
            'states':len(model['states']),'transitions':len(transitions),
            'transitions_with_training_evidence':sum(any(w['phase']!='heldout' for w in support[k]) for k in transitions),
            'transitions_with_heldout_evidence':sum(any(w['phase']=='heldout' for w in support[k]) for k in transitions),
            'model_still_frozen':sha(dest/'model.json')==val['model_sha256'],
            'queries':len(qs),'http_events':len(http), 'complete_queries':all(not q.get('incomplete') for q in qs)}
    (dest/'audit.json').write_text(json.dumps(report,indent=2))
    assert not failures and not report['training_heldout_overlap'] and report['model_still_frozen'] and report['complete_queries']
    assert report['transitions_with_training_evidence']==len(transitions)
    return report

def database_audit(dest):
    cleanup=json.loads((dest/'cleanup.json').read_text());assert not cleanup['listening_ports_after_cleanup']
    events={e['event_id']:e for e in jsonl(dest/'http.jsonl')}
    expected={'owners':{},'pets':{},'visits':{}}
    for q in jsonl(dest/'queries.jsonl'):
        for step in q['steps']:
            e=events[step['action_event']];b=e['response'];action=step['input']
            if action=='new_owner' and e['status']==201:expected['owners'][str(b['id'])]={'FIRST_NAME':b['firstName']}
            if action=='add_pet' and e['status']==201:expected['pets'][str(b['id'])]={'NAME':b['name'],'OWNER_ID':str(step['refs_before']['owner'])}
            if action=='rename_pet' and e['status']==204:expected['pets'][str(step['refs_before']['pet'])]['NAME']='EditedPet'
            if action=='add_visit' and e['status']==201:expected['visits'][str(b['id'])]={'PET_ID':str(b['petId']),'DESCRIPTION':b['description'],'VISIT_DATE':b['date']}
    report={}
    for table,rows in expected.items():
        db='visits' if table=='visits' else 'customers'
        url='jdbc:hsqldb:file:'+str(dest/'database'/db)+';readonly=true;ifexists=true'
        command=[str(JAVA),'-cp',str(HSQL),str(ROOT/'SqlRead.java'),url,'SELECT * FROM '+table+' ORDER BY id']
        r=subprocess.run(command,capture_output=True,text=True,check=True)
        (dest/(table+'-readback.tsv')).write_text(r.stdout)
        actual={x['ID']:x for x in csv.DictReader(io.StringIO(r.stdout),delimiter='\t')}
        mismatches=[{'id':k,'expected':v,'actual':actual.get(k)} for k,v in rows.items() if k not in actual or any(actual[k][f]!=value for f,value in v.items())]
        # Upstream data.sql seeds are identified by their exact IDs, not ignored by a broad prefix filter.
        seed=set(map(str,range(1,{'owners':10,'pets':13,'visits':4}[table]+1)))
        unexpected=set(actual)-set(rows)-seed
        report[table]={'expected_created_rows':len(rows),'actual_total_rows':len(actual),'mismatches':mismatches,'unexpected_ids':sorted(unexpected)}
        assert not mismatches and not unexpected,(table,report[table])
    (dest/'database-audit.json').write_text(json.dumps(report,indent=2));return report

if __name__=='__main__':
    d=latest();print(json.dumps(audit(d),indent=2));print(json.dumps(database_audit(d),indent=2))
