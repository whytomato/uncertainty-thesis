"""Create a reviewable integrity manifest; never records environment values."""
import hashlib,json,re,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
entries=[];sensitive_paths=[]
for p in sorted(ROOT.rglob('*')):
 if not p.is_file() or any(x in p.parts for x in ['__pycache__','native']) or p.name=='integrity-manifest.json':continue
 data=p.read_bytes()
 if p.suffix in ['.json','.jsonl','.py','.md','.txt','.log','.yaml'] and re.search(rb'(?<![A-Za-z0-9])sk-[A-Za-z0-9]{20,}',data):sensitive_paths.append(str(p.relative_to(ROOT)))
 entries.append({'path':str(p.relative_to(ROOT)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
if sensitive_paths:raise RuntimeError('Potential provider secret detected; paths only: '+str(sensitive_paths))
(ROOT/'integrity-manifest.json').write_text(json.dumps({'created_at':time.time(),'entries':entries,'excluded':'native binary copies (per-run source manifests retained), Python bytecode, this manifest itself','provider_secret_pattern_hits':0},indent=2));print('Hashed',len(entries),'files; provider secret pattern hits: 0')
