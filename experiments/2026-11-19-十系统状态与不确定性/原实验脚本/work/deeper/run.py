import subprocess,os,json
from pathlib import Path
here=Path.cwd(); archive=(here/'../../2026-11-16/new-chat').resolve(); older=(here/'../../2026-10-28/zai/work').resolve()
env=os.environ|{'TEN_SYSTEM_ROOT':str(archive/'outputs/ten-system-behavior'),'LAB_MODEL_DIR':str(archive/'work/ollama-models'),'LIMA_HOME':str(older/'lima')}
cli=str(older/'runtime/lima/bin/limactl')
for vm,cases in [('travel-atlas',['quarkus']),('real-business-lab',['immich','weknora','onyx','wrenai']),('services-lab',['aks-store','banking','otel']),(None,['eshop','petclinic'])]:
    started=False
    if vm:
        status=json.loads(subprocess.check_output([cli,'list','--json',vm],env=env,text=True))['status']
        if status=='Stopped':
            subprocess.run([cli,'start','--tty=false',vm],env=env,check=True);started=True
    try:
        for name in cases:
            script='test_sql_datasets.py' if name=='wrenai' else 'test_probes.py'
            dest=here/'work/deeper'/name
            with dest.with_suffix('.log').open('w') as f:
                proc=subprocess.run([str(archive/'work/venv/bin/python'),str(here/'outputs/状态与不确定性/tests'/script)],env=env|{'OUTCOME_EVIDENCE':str(dest),'RUN_WRENAI_OUTCOME':'1','LAB_CASE':name},stdout=f,stderr=subprocess.STDOUT)
            print(name,proc.returncode,flush=True)
    finally:
        if started:subprocess.run([cli,'stop',vm],env=env,check=True)
