from processes import *
repo=ROOT/'work/services-behavior-2026-11-04/repos/smartfix'
python=ROOT/'work/services-behavior-2026-11-04/smartfix-venv/bin/python'
data=ROOT/'work/services-behavior-2026-11-04/smartfix-data';data.mkdir(exist_ok=True)
env={'SMARTFIX_DATA_DIR':str(data),'OLLAMA_URL':'http://127.0.0.1:11435','OLLAMA_TIMEOUT_SECONDS':'180','OLLAMA_GUARD_TIMEOUT':'120','OLLAMA_NUM_PREDICT':'768'}
for key,offset in [('RAG',1),('EQUIPMENT',2),('SAFETY',3),('HISTORY',4),('SPARE_PARTS',5),('TICKET',6),('LLM',7)]:env[key+'_SERVICE_URL']=f'http://127.0.0.1:{45700+offset}'
for offset,module in [(2,'equipment'),(3,'safety'),(4,'history'),(5,'spare_parts'),(6,'tickets'),(7,'llm'),(1,'rag'),(0,'orchestrator')]:
 port=45700+offset;name='smartfix-'+module
 start(name,[python,'-m','uvicorn','services.'+module+'.main:app','--host','127.0.0.1','--port',str(port)],port,repo,env)
 ready(f'http://127.0.0.1:{port}/health',name,timeout=120)
web=repo/'frontend'
start('smartfix-web',['node',web/'node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','45780','--strictPort'],45780,web,{'SMARTFIX_API_URL':'http://127.0.0.1:45700','SMARTFIX_KB_URL':'http://127.0.0.1:45701'})
ready('http://127.0.0.1:45780','smartfix-web')
