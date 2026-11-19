from processes import *
repo=ROOT/'work/services-behavior-2026-11-04/repos/shopping'
for domain,port in [('products',45420),('orders',45430)]:
 for suffix,ownport in [('microservice',port),('mcp-server',port+1)]:
  folder=repo/domain/(domain+'-'+suffix);name='shopping-'+domain+'-'+suffix
  start(name,[J25,'-Xmx192m','-jar',jar(folder),f'--server.port={ownport}','--server.address=127.0.0.1'],ownport,folder,{domain.upper()+'_API_BASE_URI':f'http://127.0.0.1:{port}'})
  ready(f'http://127.0.0.1:{ownport}/'+('actuator/health' if suffix=='microservice' else 'mcp'),name,(200,) if suffix=='microservice' else (200,400,405,406))
folder=repo/'agent'
start('shopping-agent',[J25,'-Xmx384m','-jar',jar(folder),'--spring.profiles.active=local-research','--server.port=45500','--server.address=127.0.0.1'],45500,folder,{'OLLAMA_BASE_URL':'http://127.0.0.1:11435','MONGO_DB_URI':'mongodb://127.0.0.1:37017/?directConnection=true','MONGO_DB_NAME':'research_shopping_20261104','PRODUCTS_MCP_URL':'http://127.0.0.1:45421','ORDERS_MCP_URL':'http://127.0.0.1:45431'})
ready('http://127.0.0.1:45500/api/v1/agent','shopping-agent',(400,))
if (repo/'agent-chat-ui/build/index.html').exists():
 start('shopping-web',[sys.executable,Path(__file__).parent/'shopping_web.py'],45580)
 ready('http://127.0.0.1:45580','shopping-web')
