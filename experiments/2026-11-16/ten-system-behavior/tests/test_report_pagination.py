"""Static page provenance, navigation, and counting regression guards."""
import json,re,unittest,hashlib
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
 def __init__(self):super().__init__();self.refs=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag in ['a','img','link']:
   v=a.get('src') or a.get('href')
   if v:self.refs.append(v)
class Pagination(unittest.TestCase):
 def test_sixteen_real_pages_with_navigation_and_local_assets(self):
  manifest=json.loads((ROOT/'evidence/report-pages.json').read_text());pages=manifest['pages'];self.assertEqual(len(pages),16);self.assertEqual(len({p['path'] for p in pages}),16)
  self.assertEqual({p['system'] for p in pages if p['system']},{'petclinic','quarkus','banking','eshop','otel','aks-store','onyx','weknora','wrenai','immich'})
  for i,p in enumerate(pages):
   with self.subTest(page=p['path']):
    f=ROOT/p['path'];s=f.read_text();self.assertIn('data-page="'+str(i+1)+'"',s);self.assertEqual(len(re.findall('<h1>',s)),1)
    if i:self.assertIn('rel="prev"',s)
    if i+1<len(pages):self.assertIn('rel="next"',s)
    parser=Links();parser.feed(s)
    for ref in parser.refs:
     if re.match(r'^(?:https?:|data:|#)',ref):continue
     self.assertTrue((f.parent/ref.split('#')[0]).exists(),(p['path'],ref))
  text=(ROOT/'report-print.html').read_text();self.assertEqual(text.count('class="print-chapter"'),16);self.assertIn('break-before:page',(ROOT/'report.css').read_text())
 def test_page_numbers_use_supplement_without_inflating_business_novelty(self):
  p=json.loads((ROOT/'evidence/report-pages.json').read_text());c=p['counts']
  self.assertEqual((c['prior_sequences'],c['prior_steps']),(652,8223));self.assertEqual((c['supplemental_sequences'],c['supplemental_steps']),(2,9));self.assertEqual((c['total_sequences'],c['total_steps'],c['business_novel_sequences']),(654,8232,427));self.assertEqual((c['covered_transitions'],c['transitions']),(305,305))
  inv=json.loads((ROOT/'inventory.json').read_text())
  self.assertEqual(p['model_hashes'],{s['system']:s['current_validation']['model_sha256'] for s in inv['systems']})
 def test_prose_and_declared_content_sources_are_persisted(self):
  p=json.loads((ROOT/'evidence/report-pages.json').read_text())
  for path,digest in p['content_sources'].items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)
  guides=json.loads((ROOT/'content/system-guides.json').read_text());self.assertEqual(len(guides),10)
  for guide in guides.values():self.assertTrue(all(guide[k] for k in ['purpose','how','meaning','next']))
  main=json.loads((ROOT/'content/guide.json').read_text());self.assertTrue(all(main[k] for k in ['intro','method','reading','meaning','next']))
if __name__=='__main__':unittest.main()
