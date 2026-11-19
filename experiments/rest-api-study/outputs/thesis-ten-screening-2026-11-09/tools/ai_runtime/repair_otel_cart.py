from common import *
import subprocess
d=Deployment('otel',attach=True);repo=ROOT/'work/services-behavior-2026-11-04/repos/otel';raw=(repo/'src/shared/tools.py').read_bytes();buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w') as t:
 info=tarfile.TarInfo('tools.py');info.size=len(raw);info.mode=0o644;t.addfile(info,io.BytesIO(raw))
x=d.role('agent');x.put_archive('/app/src/agents',buf.getvalue());x.restart(timeout=20);d.ready('agent',['python','-c','import urllib.request;urllib.request.urlopen("http://localhost:8010/openapi.json")'])
patch=subprocess.check_output(['git','diff','--','src/shared/tools.py'],cwd=repo,text=True);(d.dest/'agent-cart-parameter.patch').write_text(patch);d.record('source_repair',reason='Actual tool returned empty userId/items despite nonempty Valkey: get_cart used user_id but frontend requires sessionId. Pass sessionId and explicit optional currency_code=USD.',patch='agent-cart-parameter.patch',loaded_tools_sha256=hashlib.sha256(raw).hexdigest())
