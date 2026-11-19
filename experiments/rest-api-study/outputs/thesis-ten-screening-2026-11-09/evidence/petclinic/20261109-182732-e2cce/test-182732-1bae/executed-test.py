"""Original seven services, real DeepSeek tool writes, external file HSQL SQL readback."""
import sys,traceback,subprocess,csv,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from common import *
sys.path.insert(0,str(ROOT/'outputs/tests'));import live_support as native
native.JAVA=ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java';native.REPOS=ROOT/'work/services-behavior-2026-11-04/repos'
d=Deployment('petclinic');e=Evidence(d,__file__);native.EVIDENCE=d.dest;lab=native.Lab('native-processes');jdbc='jdbc:hsqldb:hsql://127.0.0.1:29001/petclinic';hsql=Path.home()/'.m2/repository/org/hsqldb/hsqldb/2.7.3/hsqldb-2.7.3.jar'
def sql(q,label):
 r=subprocess.run([str(native.JAVA),'--class-path',str(hsql),str(O/'tools/ai_runtime/ReadHsql.java'),jdbc,q],text=True,capture_output=True,check=True);rows=list(csv.DictReader(io.StringIO(r.stdout),delimiter='\t'));e.record('database_read',database='HSQLDB 2.7.3 persistent file via TCP',query=q,rows=rows,label=label);return rows
def ai(key='research-runtime'):
 lab.java('genai-service',28084,['--spring.ai.openai.base-url=http://127.0.0.1:47190','--spring.ai.openai.api-key='+key,'--spring.ai.openai.chat.options.model=deepseek-flash','--spring.ai.openai.chat.options.temperature=0','--spring.ai.retry.max-attempts=1']);lab.ready('http://127.0.0.1:28084/actuator/health',180)
def customer(init):
 lab.java('customers-service',28081,['--spring.datasource.url='+jdbc,'--spring.datasource.username=sa','--spring.datasource.password=','--spring.sql.init.mode='+('always' if init else 'never')]);lab.ready('http://127.0.0.1:28081/actuator/health',180)
def prompt(n):return f'Create exactly one new owner now using addOwnerToPetclinic. firstName={n}, lastName=Research, address=34 Test Road, city=Testville, telephone=1234567890. All fields supplied. Call the tool and report the returned id.'
try:
 lab.require_free_ports([18888,18761,28080,28081,28082,28083,28084,29001]);dbpath=ROOT/'work/real-ten-2026-11-09/petclinic-db'/d.state['prefix'];dbpath.mkdir(parents=True)
 lab.start('hsql',[native.JAVA,'-Xmx128m','-cp',hsql,'org.hsqldb.server.Server','--address','127.0.0.1','--port','29001','--database.0','file:'+str(dbpath/'customers'),'--dbname.0','petclinic'])
 lab.java('config-server',18888,['--spring.profiles.active=native','--spring.cloud.config.server.native.search-locations=file:'+str(ROOT/'work/repos/petclinic-config')+'/']);lab.ready('http://127.0.0.1:18888/customers-service/default')
 lab.java('discovery-server',18761);lab.ready('http://127.0.0.1:18761/actuator/health');customer(True)
 for name,port in [('visits-service',28082),('vets-service',28083),('api-gateway',28080)]:lab.java(name,port)
 for port in [28082,28083,28080]:lab.ready(f'http://127.0.0.1:{port}/actuator/health',180)
 ai();lab.ready('http://127.0.0.1:28080/api/customer/owners',90);time.sleep(3)
 d.record('deployed',scope='7 original Java services, external persistent HSQL Customers, in-memory Vets/Visits, live DeepSeek tool calling',customer_db_path=str(dbpath),excluded='Vet vector store bundled precomputed resource; no fresh embedding claim')
 before=sql('SELECT * FROM owners ORDER BY id','before AI write');nonce='Ai'+str(int(time.time()));status,answer=e.http('POST','http://127.0.0.1:28084/chatclient',prompt(nonce));after=sql('SELECT * FROM owners ORDER BY id','after AI write');matches=[r for r in after if r['FIRST_NAME']==nonce];assert status==200 and len(matches)==1 and len(after)==len(before)+1,(answer,matches)
 status,readback=e.http('GET','http://127.0.0.1:28080/api/customer/owners/'+matches[0]['ID']);assert readback['firstName']==nonce
 e.verified('deepseek_tool_write_direct_sql',before=before,after=after,api_readback=readback)
 e.record('fault_injection',service='genai-provider-auth',action='restart with rejected local relay credential');lab.stop('petclinic-genai-service');ai('deliberately-invalid');failednonce='Fail'+str(int(time.time()));before=sql('SELECT * FROM owners ORDER BY id','before rejected model call');status,answer=e.http('POST','http://127.0.0.1:28084/chatclient',prompt(failednonce));after=sql('SELECT * FROM owners ORDER BY id','after rejected model call');assert before==after and 'currently unavailable' in answer,(status,answer);e.record('observed_defect',description='Original controller converts provider error into HTTP 200 text',status=status)
 lab.stop('petclinic-genai-service');ai();e.record('recovery',service='genai-provider-auth',action='restore valid relay credential');nonce2='Retry'+str(int(time.time()));status,answer=e.http('POST','http://127.0.0.1:28084/chatclient',prompt(nonce2));recovered=sql('SELECT * FROM owners ORDER BY id','after recovery');assert len(recovered)==len(after)+1 and sum(r['FIRST_NAME']==nonce2 for r in recovered)==1
 e.verified('provider_failure_no_write_and_recovery',failed_http_status=status,before=before,failed_after=after,recovered=recovered)
 before=sql('SELECT * FROM owners ORDER BY id','before Customers restart');lab.stop('petclinic-customers-service');customer(False);after=sql('SELECT * FROM owners ORDER BY id','after Customers restart');assert before==after
 status,readback=e.http('GET','http://127.0.0.1:28081/owners/'+matches[0]['ID']);assert status==200 and readback['firstName']==nonce;e.verified('customers_restart_direct_sql_persistence',before=before,after=after,api_readback=readback)
 e.finish(real_deepseek=True,real_database=True,embedding_scope='bundled upstream vectorstore not reaccepted')
except BaseException:(e.dest/'failure.txt').write_text(traceback.format_exc());raise
finally:lab.close();d.clean()
