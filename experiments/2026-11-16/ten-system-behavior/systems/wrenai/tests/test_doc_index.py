import importlib.util,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('doc_index',ROOT/'patches/doc_index.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class OfficialDocIndexSmoke(unittest.TestCase):
 def test_original_failure_and_actual_response(self):
  text=(ROOT/'external-doc-index-response.txt').read_text()
  with self.assertRaises(ValueError):path,content=text.split('\n---\n')[0].split('\n')
  docs=m.parse_index(text,'https://docs.getwren.ai/oss');self.assertEqual(len(docs),142);self.assertTrue(all(x['path'].startswith('https://docs.getwren.ai/oss/') and x['content'] for x in docs))
 def test_malformed_and_empty_index_fail_explicitly(self):
  for bad in ['', '# header only', 'bad.md\nsummary\nextra', '../private.md\nsummary','not-a-path\nsummary']:
   with self.subTest(bad=bad),self.assertRaises(ValueError):m.parse_index(bad,'https://docs.getwren.ai/oss')
if __name__=='__main__':unittest.main()
