"""One-time gateway route cutover after preserving Visits data; original Visits remains running."""
from processes import *
root=Path('/Users/whytomato/Desktop/REST接口调研与实测')
launcher=root/'browser_demo.py';statefile=root/'work/browser-demo/processes.json'
fixed=Path(__file__).with_name('start_petclinic_fixed_visits.py').resolve()
subprocess.run([sys.executable,str(fixed)],check=True)
source=launcher.read_text()
if 'start_petclinic_fixed_visits.py' not in source:
 backup=ROOT/'outputs/services-behavior-2026-11-04/evidence/petclinic/browser_demo.before-cutover.py'
 if not backup.exists():backup.write_text(source)
 old="def petclinic():\n"
 new=old+" subprocess.run([sys.executable, "+repr(str(fixed))+"],check=True)\n"
 source=source.replace(old,new,1)
 needle="  folder=repo/('spring-petclinic-'+module)"
 assert needle in source
 source=source.replace(needle,"  if module=='visits-service':continue  # Fixed service on 41093; old process retained for data recovery.\n"+needle,1)
 assert "('visits',41083)" in source
 source=source.replace("('visits',41083)","('visits',41093)",1)
 compile(source,str(launcher),'exec');launcher.write_text(source)
state=json.loads(statefile.read_text());row=state.get('petclinic-api-gateway')
if row and live(row) and any('visits-service' in x and ':41083' in x for x in row['command']):
 os.kill(row['pid'],signal.SIGTERM)
 deadline=time.monotonic()+30
 while live(row) and time.monotonic()<deadline:time.sleep(.2)
 if live(row):raise RuntimeError('Gateway did not stop; no forced kill')
 state.pop('petclinic-api-gateway');statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2))
subprocess.run([sys.executable,str(launcher),'petclinic'],check=True)
print('Original browser URL 41080 now routes Visits to 41093; old Visits 41083 retained')
