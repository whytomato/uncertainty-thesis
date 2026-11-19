"""Real packaged Visits HTTP + real HSQLDB roundtrips under two JVM timezones."""
import json,os,subprocess,sys,time,urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 root=Path(__file__).resolve().parents[3];w=root/'work/services-behavior-2026-11-04';out=root/'outputs/services-behavior-2026-11-04/evidence/petclinic';out.mkdir(parents=True,exist_ok=True)
 java=root/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java';jar=next((w/'repos/petclinic/spring-petclinic-visits-service/target').glob('*.jar'))
 e=Evidence(out/'date-fixed-events.json')
 for zone in ['Asia/Shanghai','UTC']:
  with (out/('visits-'+zone.replace('/','-')+'.log')).open('w') as log:
   proc=subprocess.Popen([str(java),'-Xmx192m','-Duser.timezone='+zone,'-jar',str(jar),'--server.address=127.0.0.1','--server.port=47983','--eureka.client.enabled=false','--spring.cloud.config.enabled=false','--spring.sql.init.schema-locations=classpath:db/hsqldb/schema.sql','--spring.sql.init.data-locations=classpath:db/hsqldb/data.sql','--spring.jpa.hibernate.ddl-auto=none'],stdout=log,stderr=log)
   try:
    for i in range(90):
     if proc.poll() is not None:raise RuntimeError('Visits startup failed; inspect log')
     try:
      with urllib.request.urlopen('http://127.0.0.1:47983/actuator/health',timeout=2) as response:
       if response.status==200:break
     except OSError:time.sleep(1)
    else:raise RuntimeError('Visits readiness timeout')
    for date in ['2024-02-29','2026-11-04','2026-12-31']:
     s,created=e.request('POST','http://127.0.0.1:47983/owners/1/pets/1/visits',{'date':date,'description':'Research date roundtrip '+zone});assert s==201 and created['date']==date
     s,rows=e.request('GET','http://127.0.0.1:47983/owners/1/pets/1/visits');stored=next(x for x in rows if x['id']==created['id']);assert s==200 and stored['date']==date,(zone,date,stored)
     e.verified('visit_date_'+zone.replace('/','_')+'_'+date,timezone=zone,expected_date=date,stored_date=stored['date'])
   finally:
    proc.terminate()
    try:proc.wait(timeout=15)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
 print('6 real HTTP/database date roundtrips passed across Asia/Shanghai and UTC')

if __name__ == "__main__":main()
