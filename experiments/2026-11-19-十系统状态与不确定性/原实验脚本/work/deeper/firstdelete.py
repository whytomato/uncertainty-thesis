import os,json,subprocess
from pathlib import Path
here=Path.cwd()
old=(here/'../../2026-10-28/zai/work').resolve()
archive=(here/'../../2026-11-16/new-chat').resolve()
dest=here/'work/deeper/onyx-first'
cli=str(old/'runtime/lima/bin/limactl');vm='real-business-lab'
env=os.environ|dict(LIMA_HOME=str(old/'lima'),TEN_SYSTEM_ROOT=str(archive/'outputs/ten-system-behavior'),OUTCOME_EVIDENCE=str(dest),RUN_ONYX_FIRST_DELETE='1')
started=json.loads(subprocess.check_output([cli,'list','--json',vm],env=env,text=True))['status']=='Stopped'
if started:subprocess.run([cli,'start','--tty=false',vm],env=env,check=True)
try:
 with (dest.with_suffix('.log')).open('w') as f:
  subprocess.run([str(archive/'work/venv/bin/python'),str(here/'outputs/状态与不确定性/tests/test_onyx_first_delete.py')],check=True,env=env,stdout=f,stderr=subprocess.STDOUT)
finally:
 if started:subprocess.run([cli,'stop',vm],env=env,check=True)
