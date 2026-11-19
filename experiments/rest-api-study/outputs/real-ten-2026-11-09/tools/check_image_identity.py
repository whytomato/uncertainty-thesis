from pathlib import Path
import json
O=Path(__file__).resolve().parents[1];rows=[]
for r in json.loads((O/'evidence/repository-scale.json').read_text())['systems']:
 result=sorted((O/'evidence'/r['system']).glob('*/result.json'))[-1];ev=json.loads((result.parent/'events.json').read_text());app=next((e for e in ev if e['kind']=='container_started' and e['role']=='app'),None)
 if app:
  im=next(e for e in ev if e['kind']=='image' and e['id']==app['image_id']);labels=im.get('labels') or {};rev=labels.get('org.opencontainers.image.revision')
  assert rev is None or rev==r['commit'],r['system']+' OCI revision differs from checked source'
  rows.append({'system':r['system'],'source_commit':r['commit'],'official_image_reference':im['reference'],'image_id':im['id'],'digests':im['repo_digests'],'oci_version':labels.get('org.opencontainers.image.version'),'oci_revision':rev,'commit_match':rev==r['commit'] if rev else None,'limit':'OCI label verifies declared revision, not an independent reproducible-build attestation' if rev else 'Image has no OCI source-revision label; association uses official release tag and immutable image digest, not independent bit-for-bit source proof'})
 else:rows.append({'system':r['system'],'source_commit':r['commit'],'native_binary_evidence':'evidence/gitea-binary.json','runtime_setup':[e for e in ev if e['kind']=='setup'],'limit':'Official binary hash and reported version; no independent source rebuild'})
(O/'evidence/image-source-identity.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
