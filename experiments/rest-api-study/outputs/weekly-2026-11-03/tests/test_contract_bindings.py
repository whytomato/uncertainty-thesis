"""End-to-end parse + conservative binding; negative fixtures must stay unresolved."""
import copy,json,pathlib,subprocess,sys,tempfile,unittest
O=pathlib.Path(__file__).resolve().parents[1];ROOT=O.parents[1];sys.path.insert(0,str(O/'tools'))
from bind_contracts import bind
from compare_travel_bindings import compare
JDK=ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home'
class ContractTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.temp.cleanup);cls.classes=pathlib.Path(cls.temp.name)/'classes'
  subprocess.run([str(JDK/'bin/javac'),'-d',str(cls.classes),str(O/'tools/SourceFacts.java')],check=True,capture_output=True)
 def extract(self,files):
  with tempfile.TemporaryDirectory() as tmp:
   for name,text in files.items():
    p=pathlib.Path(tmp)/'src/main/java'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
   r=subprocess.run([str(JDK/'bin/java'),'-cp',str(self.classes),'SourceFacts',tmp],capture_output=True,text=True,check=True)
   return bind(json.loads(r.stdout))
 def test_explicit_import_separates_same_named_contracts(self):
  d=self.extract({'a/Api.java':'package a; interface Api { @GetMapping("/a") void read(String x); }','b/Api.java':'package b; interface Api { @GetMapping("/b") void read(String x); }','c/Controller.java':'package c; import b.Api; class Controller implements Api { public void read(String x) {} }'})
  self.assertEqual(len(d['bindings']),1);self.assertEqual(d['bindings'][0]['paths'],['/b'])
 def test_overload_requires_exact_parameter_type(self):
  d=self.extract({'a/A.java':'package a; interface Api { @GetMapping("/a") void read(String x); } class Controller implements Api { public void read(int x) {} }'})
  self.assertEqual(d['bindings'],[]);self.assertEqual(len(d['unresolved']),1)
 def test_generic_contract_stays_unresolved(self):
  d=self.extract({'a/A.java':'package a; interface Api<T> { @GetMapping("/a") void read(T x); } class Controller implements Api<String> { public void read(String x) {} }'})
  self.assertEqual(d['bindings'],[]);self.assertTrue(d['unresolved'])
 def test_ambiguous_import_never_guesses(self):
  d=self.extract({'a/Api.java':'package a; interface Api { @GetMapping("/a") void read(); }','b/Api.java':'package b; interface Api { @GetMapping("/b") void read(); }','c/Controller.java':'package c; import a.*; import b.*; class Controller implements Api { public void read() {} }'})
  self.assertEqual(d['bindings'],[]);self.assertTrue(d['unresolved'])
 def test_direct_mapping_override_not_blindly_inherited(self):
  d=self.extract({'a/A.java':'package a; interface Api { @GetMapping("/old") void read(); } class Controller implements Api { @GetMapping("/new") public void read() {} }'})
  self.assertEqual(d['bindings'],[]);self.assertTrue(d['unresolved'])
 def test_actual_runtime_and_deleted_candidate_detection(self):
  e=O/'evidence/extension';d=json.loads((e/'travel-bindings.json').read_text());r=json.loads((e/'travel-baseline/runtime-mappings.json').read_text())
  self.assertTrue(compare(d,r)['passed']);self.assertEqual(compare(d,r)['matched_count'],27)
  altered=copy.deepcopy(d);altered['bindings'].pop();mismatch=compare(altered,r);self.assertFalse(mismatch['passed']);self.assertEqual(len(mismatch['missing_in_source']),1)
if __name__=='__main__':unittest.main(verbosity=2)
