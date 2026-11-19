"""Do not count a read-padded old business word as a new business validation."""
import json,hashlib,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BusinessNovelty(unittest.TestCase):
 def test_classification_matches_original_query_lines(self):
  reports=json.loads((ROOT/'evidence/business-novelty.json').read_text())
  for name,r in reports.items():
   with self.subTest(system=name):
    paths={x['source'] for x in r['novel']+r['other_conformance_sequences']}
    files={p:[json.loads(x) for x in Path(p).read_text().splitlines()] for p in paths}
    def projection(q):return [s['input'] for s in q['steps'] if s['input'] not in r['ignored_read_actions']]
    trained={tuple(projection(q)) for rows in files.values() for q in rows if q['phase'] in ['learning','training']};unique=set()
    for ref in r['novel']:
     q=files[ref['source']][ref['line']-1];word=projection(q)
     self.assertEqual(word,ref['business_word']);self.assertTrue(word);self.assertNotIn(tuple(word),trained);self.assertNotIn(tuple(word),unique);unique.add(tuple(word))
    self.assertEqual(len(unique),r['business_novel_sequences'])
    self.assertEqual(len(r['novel'])+len(r['other_conformance_sequences']),r['validation_sequences_total'])
    self.assertGreater(r['business_novel_sequences'],0)
 def test_read_padded_cases_are_explicitly_separate(self):
  reports=json.loads((ROOT/'evidence/business-novelty.json').read_text())
  self.assertEqual({k:v['business_novel_sequences'] for k,v in reports.items()},{'petclinic':106,'eshop':208,'aks-store':20,'banking':41})
  self.assertEqual(reports['eshop']['business_novel_covered_transitions'],42)
if __name__=='__main__':unittest.main()
