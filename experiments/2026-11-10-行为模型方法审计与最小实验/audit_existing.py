"""Read-only audit of archived observations; writes only to the chosen output.
No services are started, no model is learned, no business result is reaccepted.
"""
import argparse, collections, hashlib, importlib.util, json, pathlib, tempfile

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def audit(root):
    index = read(root/'evidence/live-model-correspondence.json')
    spec = importlib.util.spec_from_file_location('archived_generator',root/'tools/trace_to_behavior.py')
    module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    result = {'scope':'archived evidence, not new live execution','model_count':len(index),
              'generator_sha256':sha(root/'tools/trace_to_behavior.py'), 'systems':{},
              'source_hash_ok':0,'replayed_steps_exact':0,'replayed_sysml_exact':0,
              'model_kinds':collections.Counter(),'source_run_flags':collections.Counter(),
              'models_with_explicit_state_or_transition_fields':0,
              'models_with_source_run_passed_in_model_itself':0,
              'models_with_database_side_evidence':0,'models_with_fault_side_evidence':0,
              'models_with_transport_error_side_evidence':0,'side_event_kinds':collections.Counter(),
              'source_event_kinds':collections.Counter(),'source_files':[],'failures':[]}
    sources={}
    with tempfile.TemporaryDirectory(prefix='behavior-replay-') as td:
        for i,item in enumerate(index):
            model=read(root/item['model']);source=root/item['source'];sources[str(source)]=source
            sid=item['system'];result['systems'][sid]=result['systems'].get(sid,0)+1
            result['model_kinds'][model['kind']]+=1
            result['source_run_flags'][str(item.get('source_run_passed','not_in_sidecar'))]+=1
            result['models_with_source_run_passed_in_model_itself']+= 'source_run_passed' in model
            result['models_with_explicit_state_or_transition_fields']+=any(k in model for k in ('states','transitions','guards','probabilities'))
            ok=sha(source)==model['evidence_sha256']==item['source_sha256'];result['source_hash_ok']+=ok
            if not ok:result['failures'].append({'model':item['model'],'check':'source hash'})
            kinds=collections.Counter(x['event']['kind'] for x in item['side_evidence'])
            result['side_event_kinds'].update(kinds)
            result['models_with_database_side_evidence']+=bool(kinds['database_read'])
            result['models_with_fault_side_evidence']+=bool(kinds['fault_injection'])
            result['models_with_transport_error_side_evidence']+=bool(kinds['transport_error'])
            try:
                dest=pathlib.Path(td)/str(i);regen=module.generate(source,dest,item['case'])
                same=regen['steps']==model['steps'];result['replayed_steps_exact']+=same
                same_sysml=(dest/'behavior.sysml').read_bytes()==(root/item['sysml']).read_bytes();result['replayed_sysml_exact']+=same_sysml
                if not same or not same_sysml:result['failures'].append({'model':item['model'],'check':'replay'})
            except Exception as exc:result['failures'].append({'model':item['model'],'check':'replay','error':str(exc)})
    for path in sources.values():
        d=read(path);events=d['events'] if isinstance(d,dict) else d
        result['source_event_kinds'].update(x.get('kind','missing') for x in events)
        result['source_files'].append({'path':str(path.relative_to(root)),'sha256':sha(path)})
    result['unique_model_source_files']=len(sources)
    attempts=read(root/'evidence/ai-run-attempts.json')
    result['ai_attempts']={'total':len(attempts),'passed':sum(x['passed'] for x in attempts),'failed':sum(not x['passed'] for x in attempts)}
    result['otel_late_commit_assertions']=[{'source':x['source'],'case':x['case'],'source_run_passed':x.get('source_run_passed')} for x in index if x['system']=='otel' and x['case']=='observed_timeout_late_commit_without_retry']
    result['otel_nonreproduction_records']=[{'run':x['run'],'reason':'Late commit not reproduced within 90 seconds'} for x in attempts if x['system']=='otel' and 'Late commit not reproduced within 90 seconds' in (x.get('failure') or '')]
    result['interpretation_limits']=['A case label is a human test boundary, not an inferred system state.',
      'Database and fault events are linked side evidence, not learned states in behavior.json.',
      'The accepted-model corpus selects completed verified cases; use all attempt logs for a learning experiment.',
      'A failed source run may contain a completed defect assertion; neither discard it nor mark the whole run passed.',
      'Replay agreement establishes traceability only, not business correctness or model generalization.']
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
    result=audit(a.root);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ('source_files','interpretation_limits','otel_late_commit_assertions')},ensure_ascii=False,indent=2))
    raise SystemExit(bool(result['failures']))
