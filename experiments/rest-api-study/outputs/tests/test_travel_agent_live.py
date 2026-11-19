"""Central Agent + real Ollama + Atlas Local + upstream six-service chain.
Requires built local-research Agent and Atlas Local at 127.0.0.1:37017.
Run with python3 -m unittest discover -s outputs/tests -p test_travel_agent_live.py -v.
"""
import json,os,pathlib,time,unittest,uuid,urllib.parse
from live_support import Lab,ROOT,REPOS
import test_travel_live as business

class TravelAgentLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab=Lab('travel-agent');cls.addClassCleanup(cls.lab.close)
        cls.lab.require_free_ports([38100,38101,38200,38201,38300,38301,38500,11437])
        cls.java=pathlib.Path(os.environ['RESEARCH_JAVA25_HOME'])/'bin/java' if os.environ.get('RESEARCH_JAVA25_HOME') else next((ROOT/'work/runtime').glob('jdk-25*/Contents/Home/bin/java'))
        cls.trace=ROOT/'work/evidence/travel-agent-continuation/model-trace.jsonl'
        cls.trace.parent.mkdir(parents=True,exist_ok=True);cls.trace.write_text('')
        cls.lab.start('travel-agent-model-proxy',['python3',ROOT/'outputs/tests/model_trace_proxy.py','--trace',cls.trace])
        for name,port in [('cars',38100),('flights',38200),('hotels',38300)]:
            for suffix,ownport in [('microservice',port),('mcp-server',port+1)]:
                folder=REPOS/'travel'/name/f'{name}-{suffix}';jar=next((folder/'target').glob('*.jar'))
                cls.lab.start(f'central-{name}-{suffix}',[cls.java,'-Xmx256m','-jar',jar,f'--server.port={ownport}','--server.address=127.0.0.1','--spring.lifecycle.timeout-per-shutdown-phase=2s'],cwd=folder,env={f'{name.upper()}_API_BASE_URI':f'http://127.0.0.1:{port}'})
            cls.lab.ready(f'http://127.0.0.1:{port}/actuator/health',90)
            deadline=time.monotonic()+90
            while True:
                try:business.Mcp(cls.lab,port+1);break
                except (OSError,TimeoutError):
                    if time.monotonic()>deadline:raise
                    time.sleep(1)
        cls.cid=os.environ.get('RESEARCH_CONVERSATION_ID') or str(uuid.uuid4());cls.lab.record('conversation',id=cls.cid);cls.start_agent()
    @classmethod
    def start_agent(cls):
        folder=REPOS/'travel/agent';jar=next((folder/'target').glob('*.jar'))
        cls.lab.start('travel-central-agent',[cls.java,'-Xmx512m','-jar',jar,'--spring.profiles.active=local-research','--server.port=38500','--server.address=127.0.0.1','--spring.lifecycle.timeout-per-shutdown-phase=2s'],cwd=folder,env={'OLLAMA_BASE_URL':'http://127.0.0.1:11437','MONGO_DB_URI':'mongodb://127.0.0.1:37017/?directConnection=true','MONGO_DB_NAME':'research_travel_agent','CARS_MCP_URL':'http://127.0.0.1:38101','FLIGHTS_MCP_URL':'http://127.0.0.1:38201','HOTELS_MCP_URL':'http://127.0.0.1:38301'})
        deadline=time.monotonic()+120
        while time.monotonic()<deadline:
            try:
                status,_=cls.lab.request('GET','http://127.0.0.1:38500/api/v1/agent',timeout=3,record=False)
                if status==400:
                    from pymongo import MongoClient
                    with MongoClient('mongodb://127.0.0.1:37017/?directConnection=true',serverSelectionTimeoutMS=3000) as mongo:
                        indexes=list(mongo['research_travel_agent']['ai_vector_store'].list_search_indexes())
                    if any(i.get('status')=='READY' or i.get('queryable') is True for i in indexes):return
            except OSError:pass
            p=cls.lab.processes['travel-central-agent']
            if p.poll() is not None:raise RuntimeError('Agent exited; inspect travel-central-agent.log')
            time.sleep(1)
        raise RuntimeError('Agent not ready')
    def ask(self,prompt,cid=None):
        return self.lab.request('GET','http://127.0.0.1:38500/api/v1/agent?'+urllib.parse.urlencode({'userInput':prompt,'conversationId':cid or self.cid}),timeout=600)
    def test_01_agent_creates_and_cancels_flight(self):
        _,flights=self.lab.request('GET','http://127.0.0.1:38200/api/v1/flights');flight=flights[0]
        prompt=f"Book flight {flight['flightNumber']} on 2027-01-10 for one passenger. First name Central, last name Research, date of birth 1990-01-15, passport TEST123, email central@example.com, phone +12025550123. I confirm the booking; complete it now."
        status,answer=self.ask(prompt);self.assertEqual(status,200,answer)
        _,rows=self.lab.request('GET','http://127.0.0.1:38200/api/v1/bookings');found=[b for b in rows if any(p.get('firstName')=='Central' for p in b['passengers']) and b['status']=='CONFIRMED']
        self.assertEqual(len(found),1,answer);ref=found[0]['bookingReference'];self.assertIn(ref,answer)
        self.lab.record('assertion_passed',case='central Agent actual model -> MCP -> REST flight created',booking=found[0])
        status,answer=self.ask(f'Please cancel my flight booking {ref} now.');self.assertEqual(status,200,answer)
        _,b=self.lab.request('GET','http://127.0.0.1:38200/api/v1/bookings/'+ref);self.assertEqual(b['status'],'CANCELLED')
        self.lab.record('assertion_passed',case='central Agent cancellation read back',booking=b)
    def test_02_chat_memory_survives_agent_restart(self):
        status,answer=self.ask('For my future trips, remember that I prefer quiet budget hotels and economy cars.');self.assertEqual(status,200,answer)
        self.lab.stop('travel-central-agent');self.start_agent()
        status,answer=self.ask('What hotel and car preferences did I tell you? Do not book anything.');self.assertEqual(status,200,answer)
        self.assertIn('budget',answer.lower());self.assertIn('economy',answer.lower())
        self.lab.record('assertion_passed',case='real Agent process restart retains MongoDB conversation history',response=answer)
    def test_03_vector_memory_reaches_model(self):
        from pymongo import MongoClient
        import urllib.request
        client=MongoClient('mongodb://127.0.0.1:37017/?directConnection=true',serverSelectionTimeoutMS=5000)
        self.addCleanup(client.close)
        db=client['research_travel_agent'];collection=db['ai_vector_store']
        docs=list(collection.find({'metadata.conversationId':self.cid},{'embedding':0}))
        self.assertTrue(docs,'Agent did not persist extracted vector memories')
        doc=next((d for d in docs if 'budget' in d['content'].lower()),docs[0]);query=doc['content']
        payload=json.dumps({'model':'nomic-embed-text','input':query}).encode()
        with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:11435/api/embed',payload,{'Content-Type':'application/json'}),timeout=60) as r:vector=json.load(r)['embeddings'][0]
        search={'index':'vector_index','path':'embedding','queryVector':vector,'numCandidates':100,'limit':5,'filter':{'metadata.conversationId':self.cid}}
        deadline=time.monotonic()+60
        while True:
            found=list(collection.aggregate([{'$vectorSearch':search},{'$project':{'embedding':0,'score':{'$meta':'vectorSearchScore'}}}]))
            if any(d['score']>=0.9 for d in found):break
            if time.monotonic()>deadline:self.fail('Vector index did not retrieve stored memory above upstream 0.9 threshold')
            time.sleep(1)
        self.lab.record('vector_database_observation',documents=json.loads(json.dumps(docs,default=str)),index=json.loads(json.dumps(list(collection.list_search_indexes()),default=str)),search_results=json.loads(json.dumps(found,default=str)))
        offset=len(self.trace.read_text().splitlines());status,answer=self.ask(query);self.assertEqual(status,200,answer)
        rows=[json.loads(l) for l in self.trace.read_text().splitlines()[offset:]]
        main_calls=[r for r in rows if r['path']=='/api/chat' and r['request'].get('tools')]
        self.assertTrue(main_calls)
        systems=[m['content'] for r in main_calls for m in r['request']['messages'] if m['role']=='system']
        self.lab.record('memory_prompt_observation',query=query,system_messages=systems,vector_score=found[0]['score'])
        self.assertTrue(any('----- MEMORY -----' in m and query in m for m in systems),'Vector search succeeds but retrieved memory is absent from actual model prompt')
        self.lab.record('assertion_passed',case='real Atlas vector retrieval enters actual model system prompt')
    def test_04_real_model_and_embeddings_receipts(self):
        rows=[json.loads(l) for l in self.trace.read_text().splitlines()]
        chats=[r for r in rows if r['path']=='/api/chat'];embeds=[r for r in rows if r['path'] in ['/api/embed','/api/embeddings']]
        calls=[c for r in chats for c in r.get('response',{}).get('message',{}).get('tool_calls',[])]
        self.assertTrue(calls);self.assertTrue(embeds);self.assertTrue(all(r['status']==200 for r in embeds))
        self.assertTrue(all(r['request']['model']=='qwen3-vl:8b-instruct' for r in chats))
        self.assertTrue(all(r['status']==200 for r in chats))
        tool_names={c['function']['name'] for c in calls}
        self.assertIn('createFlightBooking',tool_names);self.assertIn('cancelFlightBooking',tool_names)
        self.assertTrue(any(len(r['request'].get('tools',[]))==27 for r in chats))
        self.lab.record('assertion_passed',case='actual model requests recorded including tools and embeddings',chat_requests=len(chats),embedding_requests=len(embeds),tools=[c['function']['name'] for c in calls])
if __name__=='__main__':unittest.main(verbosity=2)
