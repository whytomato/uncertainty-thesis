"""Behavioral regression tests for the parse-only extractor, not hand-made models."""
import json,os,pathlib,subprocess,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[3]
JDK=pathlib.Path(os.environ.get('RESEARCH_JAVA25_HOME',ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home'))
SRC=pathlib.Path(__file__).resolve().parents[1]/'tools/SourceFacts.java'
class SourceFactsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
        cls.classes=pathlib.Path(cls.tmp.name)/'classes'
        subprocess.run([str(JDK/'bin/javac'),'-d',str(cls.classes),str(SRC)],check=True,capture_output=True)
    def extract(self,source,expected_exit=0):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'src/main/java/example/Example.java';p.parent.mkdir(parents=True);p.write_text(source)
            r=subprocess.run([str(JDK/'bin/java'),'-cp',str(self.classes),'SourceFacts',d],capture_output=True,text=True)
            self.assertEqual(r.returncode,expected_exit,r.stderr)
            return json.loads(r.stdout)
    def test_literals_arrays_overloads_and_ignored_comments(self):
        data=self.extract('''package example;
        // @GetMapping("/fake") void ignored() { x.retry(); }
        @RequestMapping({"/a","/b"}) class Example {
          @GetMapping public String run(){ return "@GetMapping(/pretend)"; }
          @PostMapping(path={"/x","/y"}) public void run(int id){}
        }''')
        eps=[x for x in data['facts'] if x['kind']=='http_mapping']
        self.assertEqual(len(eps),2)
        self.assertEqual(eps[0]['paths'],['/a','/b'])
        self.assertEqual(eps[1]['paths'],['/a/x','/a/y','/b/x','/b/y'])
        self.assertNotEqual(eps[0]['method'],eps[1]['method'])
        self.assertFalse([x for x in data['facts'] if x['kind']=='resilience_hint'])
    def test_unknown_path_and_invocation_are_not_invented(self):
        data=self.extract('''package example; class Example {
          static final String PATH="/computed";
          @GetMapping(PATH) public Object read(){ return factory().fetch(); }
          Object factory(){return null;}
        }''')
        ep=next(x for x in data['facts'] if x['kind']=='http_mapping')
        self.assertIsNone(ep['paths']);self.assertEqual(ep['path_resolution'],'unresolved_expression')
        call=next(x for x in data['facts'] if x['kind']=='invocation' and x['name']=='fetch')
        self.assertEqual(call['target_status'],'unresolved')
    def test_jaxrs_paths_and_catch_are_separate_facts(self):
        data=self.extract('''package example; @Path("/tasks") class Example {
          @GET @Path("/{id}") public String read(){try{return load();}catch(Exception e){return "unknown";}}
          String load(){return "ok";}
        }''')
        ep=next(x for x in data['facts'] if x['kind']=='http_mapping')
        self.assertEqual(ep['paths'],['/tasks/{id}']);self.assertEqual(ep['verbs'],['GET'])
        self.assertEqual(len([x for x in data['facts'] if x['kind']=='catch']),1)
    def test_http_exchange_contract_is_not_counted_as_server(self):
        data=self.extract('''@HttpExchange("/bookings") interface Contract {
          @PostExchange String create();
        }
        @RestController class Example implements Contract { public String create(){return "ok";} }''')
        ep=next(x for x in data['facts'] if x['kind']=='http_mapping')
        self.assertEqual(ep['role'],'interface_contract')
        self.assertEqual(ep['paths'],['/bookings'])
        impl=next(x for x in data['facts'] if x['kind']=='type_declaration' and x['class']=='Example')
        self.assertEqual(impl['implements'],['Contract'])
        self.assertEqual(len([x for x in data['facts'] if x['kind']=='http_mapping']),1)
    def test_parse_errors_fail_the_run(self):
        data=self.extract('class Example { void broken( { }',2)
        self.assertGreater(len(data['parse_errors']),0)
    def test_renamed_symbols_and_changed_route_change_output(self):
        a=self.extract('class Example { @GetMapping("/one") void a(){client.send();} Client client; }')
        b=self.extract('class Example { @GetMapping("/two") void b(){remote.load();} Remote remote; }')
        self.assertEqual(next(x for x in b['facts'] if x['kind']=='http_mapping')['paths'],['/two'])
        call=next(x for x in b['facts'] if x['kind']=='invocation')
        self.assertEqual((call['method'],call['name'],call['declared_receiver_type']),('b()','load','Remote'))
        self.assertNotEqual(a['files'][0]['sha256'],b['files'][0]['sha256'])
if __name__=='__main__':unittest.main(verbosity=2)
