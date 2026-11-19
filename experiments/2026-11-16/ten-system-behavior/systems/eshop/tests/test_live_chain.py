import unittest,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class EShopLiveSmoke(unittest.TestCase):
 def test_four_new_business_chains_and_database_results(self):
  d=ROOT/(ROOT/'LATEST').read_text().strip();r=json.loads((d/'result.json').read_text());self.assertTrue(r['passed']);self.assertTrue(r['original_authentication']);self.assertTrue(r['new_databases'])
  expected={'cancel':'Cancelled','ship':'Shipped','stock_rejected':'Cancelled','payment_failed':'Cancelled'}
  actual={s['scenario']:s['observed'][-1] for s in r['scenarios']};self.assertEqual(actual,expected)
  sql={x['Id']:x['OrderStatus'] for x in r['database_rows']}
  for s in r['scenarios']:self.assertEqual(sql[s['id']],s['observed'][-1])
  origin=ROOT.parents[2]/'eshop-uml-behavior';model=origin/(origin/'LATEST').read_text().strip()/'model.json';self.assertEqual(hashlib.sha256(model.read_bytes()).hexdigest(),r['domain_model_sha256'])
 def test_message_links_have_same_uuid_and_type(self):
  d=ROOT/(ROOT/'LATEST').read_text().strip();r=json.loads((d/'message-correlations.json').read_text());self.assertTrue(r)
  matched=0
  for ident,group in r['messages'].items():
   for side in ['publish','handle']:
    for item in group[side]:
     line=(d/item['file']).read_text().splitlines()[item['line']-1]
     self.assertIn(ident,line);self.assertIn(item['type'],line)
   if group['publish'] and group['handle']:
    kinds={x['type'] for x in group['publish']+group['handle']};self.assertEqual(len(kinds),1);matched+=len(group['handle'])
  self.assertEqual(matched,18)
  self.assertTrue((ROOT/'diagrams/live-sequence.puml').is_file())
if __name__=='__main__':unittest.main()
