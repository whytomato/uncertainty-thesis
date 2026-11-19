"""Audit author-supplied F1 traces without executing or relabeling the system."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib, json, subprocess
ROOT=Path(__file__).resolve().parents[1]
repo=ROOT/'work/repos/train-ticket-fault-replicate'
sha='ddd6760e00495b3cbca23df794490edfa8cc584d'
assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==sha
base=repo/'faults-dingding/F1/step2_fault_origin_traces'
records=[]
for file in sorted(base.glob('*/*/cancel2.json')):
    raw=file.read_bytes(); spans=json.loads(raw)
    byname={x['name']:x for x in spans}
    refund=byname.get('draw-back-money-for-order-cancel')
    cancel=byname.get('update-other-order-status-to-cancel')
    if not refund or not cancel:
        raise ValueError(f'Missing expected async span in {file.relative_to(repo)}')
    trace_ids={x['traceId'] for x in spans}
    # Compare completions within one trace; do not infer data payload values.
    refund_end=refund['timestamp']+refund['duration'];cancel_end=cancel['timestamp']+cancel['duration']
    records.append(dict(file=str(file.relative_to(repo)),folder_label=file.parent.name,
        canonical_sha256=hashlib.sha256(json.dumps(spans,sort_keys=True).encode()).hexdigest(),
        raw_sha256=hashlib.sha256(raw).hexdigest(),span_count=len(spans),trace_count=len(trace_ids),
        captured_at_utc=datetime.fromtimestamp(min(x['timestamp'] for x in spans)/1e6,tz=timezone.utc).isoformat(),
        refund_duration_ms=refund['duration']/1000,cancel_duration_ms=cancel['duration']/1000,
        completion_order='refund_then_cancel' if refund_end<cancel_end else 'cancel_then_refund',
        payload_status_present=any(a.get('key') in {'order.status','request.body','http.request.body'} for x in spans for a in x.get('binaryAnnotations',[]))))
groups=defaultdict(list)
for r in records:groups[r['canonical_sha256']].append(r['file'])
result=dict(materials_sha=sha,fault_source_sha='4d660725abdc138eba1e94ea81c45d91baaa04a6',
    scope='Author archived data analysis; not newly executed experiments. Labels taken from folder names, not independently validated order outcomes.',
    snapshot_count=len(records),unique_canonical_snapshots=len(groups),
    labels=dict(Counter(r['folder_label'] for r in records)),
    label_and_completion_order=dict(Counter(r['folder_label']+':'+r['completion_order'] for r in records)),
    duplicate_groups=[v for v in groups.values() if len(v)>1],records=records,
    version_limit='No producing source commit found in the inspected F1 text notes or trace records. Archived fast-refund success traces cannot be attributed to the inspected branch with unconditional 8 second delay without additional provenance.')
(ROOT/'work/evidence/train-ticket-trace-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in {'records','duplicate_groups'}},ensure_ascii=False,indent=2))
print('Duplicate group sizes:',[len(v) for v in result['duplicate_groups']])
