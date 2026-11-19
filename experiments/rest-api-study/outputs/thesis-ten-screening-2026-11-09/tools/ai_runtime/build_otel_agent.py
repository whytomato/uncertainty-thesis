from common import *
import subprocess
repo=ROOT/'work/services-behavior-2026-11-04/repos/otel';commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();tag='research-otel-agent:'+commit[:12];c=client();dest=O/'evidence/otel-agent-build';dest.mkdir(exist_ok=True)
with (dest/'build.log').open('w') as log:
 for event in c.api.build(path=str(repo),dockerfile='src/agent/Dockerfile',tag=tag,rm=True,decode=True,labels={'research.source.commit':commit,'research.workspace':'thesis-ten-screening-2026-11-09'}):
  log.write(json.dumps(event)+'\n');log.flush()
  if event.get('error'):raise RuntimeError(event['error'])
image=c.images.get(tag);(dest/'result.json').write_text(json.dumps({'tag':tag,'image_id':image.id,'commit':commit,'arch':image.attrs['Architecture'],'source_diff_sha256':hashlib.sha256(subprocess.check_output(['git','diff','HEAD'],cwd=repo)).hexdigest(),'dockerfile_sha256':hashlib.sha256((repo/'src/agent/Dockerfile').read_bytes()).hexdigest()},indent=2));print('Agent image built',tag,flush=True)
