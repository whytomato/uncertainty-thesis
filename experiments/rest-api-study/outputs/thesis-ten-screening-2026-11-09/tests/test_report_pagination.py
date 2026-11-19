"""Offline delivery checks: navigation, retained evidence and exact model-to-figure binding."""
import unittest,json,hashlib,sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
O=Path(__file__).resolve().parents[1]
class Document(HTMLParser):
 def __init__(self,path):
  super().__init__();self.ids=[];self.links=[];self.frames=[];self.stack=[];self.errors=[];self.model_stack=[];self.bindings=[];self.page_h1=0;self.text=[];self.feed(path.read_text());self.errors += ['Unclosed '+tag for tag in self.stack]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if tag=='h1':self.page_h1+=1
  if tag in ['a','link','iframe']:
   u=a.get('href',a.get('src'))
   if u:self.links.append((tag,u,a))
  if tag=='details':self.model_stack.append(a.get('data-model-source'))
  if tag=='iframe':
   self.frames.append(a)
   if a.get('data-source-sha256'):self.bindings.append((next((v for v in reversed(self.model_stack) if v),None),a['data-source-sha256']))
  if tag not in ['area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr']:self.stack.append(tag)
 def handle_endtag(self,tag):
  if not self.stack or self.stack[-1]!=tag:self.errors.append('Unexpected closing '+tag)
  else:self.stack.pop()
  if tag=='details' and self.model_stack:self.model_stack.pop()
 def handle_data(self,data):self.text.append(data)
class PaginationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.manifest=json.loads((O/'evidence/report-pages.json').read_text());cls.pages=cls.manifest['pages'];cls.docs={p['file']:Document(O/p['file']) for p in cls.pages};cls.docs[cls.manifest['continuous']]=Document(O/cls.manifest['continuous'])
 def test_fourteen_pages_and_ten_repository_pages(self):
  self.assertEqual(len(self.pages),14);self.assertEqual(len({p['file'] for p in self.pages}),14);self.assertEqual({p['system'] for p in self.pages if p['system']},{p['system'] for p in json.loads((O/'selection.json').read_text())['selected']})
 def test_previous_next_and_directory_reach_every_page(self):
  for i,p in enumerate(self.pages):
   links=self.docs[p['file']].links;hrefs={u for tag,u,a in links if tag=='a'}
   self.assertTrue({q['file'] for q in self.pages}.issubset(hrefs))
   for direction,idx in [('prev',i-1),('next',i+1)]:
    actual=[u for tag,u,a in links if a.get('rel')==direction];expected=[self.pages[idx]['file']] if 0<=idx<len(self.pages) else [];self.assertEqual(actual,expected)
 def test_html_balanced_unique_ids_and_titles(self):
  for path,d in self.docs.items():
   self.assertEqual(d.errors,[],path);self.assertEqual(len(d.ids),len(set(d.ids)),path)
   if path!='report-print.html':self.assertEqual(d.page_h1,1,path)
 def test_all_page_links_fragments_and_assets_resolve(self):
  for path,d in self.docs.items():
   for tag,url,a in d.links:
    parsed=urlsplit(url)
    if parsed.scheme or parsed.netloc or parsed.path.startswith('/'):continue
    dest=unquote(parsed.path) or path;self.assertTrue((O/dest).is_file(),(path,url))
    if parsed.fragment and dest in self.docs:self.assertIn(unquote(parsed.fragment),self.docs[dest].ids,(path,url))
 def test_each_repo_explains_purpose_implementation_results(self):
  guides=json.loads((O/'content/repository-guides.json').read_text())
  for p in self.pages:
   if not p['system']:continue
   sid=p['system'];d=self.docs[p['file']]
   for suffix in ['purpose','implementation','tested','behavior']:self.assertIn(sid+'-'+suffix,d.ids)
   for source in guides[sid]['source_evidence']:self.assertEqual(hashlib.sha256(Path(source['local_path']).read_bytes()).hexdigest(),source['sha256'])
 def test_figures_match_their_exact_run_not_just_case_name(self):
  # Several OTel defect runs intentionally share a case name but have different evidence hashes.
  total=0
  for path,d in self.docs.items():
   if path=='report-print.html':continue
   for model_hash,figure_hash in d.bindings:self.assertEqual(model_hash,figure_hash,path);total+=1
  expected=sum(bool(f.get('ai_live')) or f['system']=='immich' for f in json.loads((O/'evidence/figure-index.json').read_text()))
  self.assertEqual(total,expected)
 def test_editing_did_not_change_runtime_evidence_or_models(self):
  baseline=json.loads((O/'content/editorial-baseline.json').read_text())['protected_files'];self.assertGreater(len(baseline),100)
  for path,entry in baseline.items():self.assertEqual(hashlib.sha256((O/path).read_bytes()).hexdigest(),entry['sha256'],path)
 def test_continuous_version_retains_all_repository_guides(self):
  text=''.join(self.docs['report-print.html'].text)
  for g in json.loads((O/'content/repository-guides.json').read_text()).values():self.assertIn(g['subtitle'],text);self.assertIn(g['tested'],text)
if __name__=='__main__':unittest.main()
