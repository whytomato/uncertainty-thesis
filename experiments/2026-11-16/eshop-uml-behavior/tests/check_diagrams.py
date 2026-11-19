from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
 page=browser.new_page(viewport={'width':1400,'height':1000});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 for path in (ROOT/'diagrams').glob('*.svg'):
  page.goto(path.as_uri());assert page.locator('svg').count()==1
  page.locator('svg').screenshot(path=str(path.with_suffix('.png')))
 page.goto((ROOT/'report.html').as_uri())
 assert page.locator('details').count()==7
 for el in page.locator('details').all():
  if el.get_attribute('open') is None:el.locator('summary').click()
  assert el.get_attribute('open') is not None
 assert page.locator('img').evaluate_all('(els)=>els.every(e=>e.complete&&e.naturalWidth>0)')
 page.screenshot(path=str(ROOT/'evidence/report-desktop.png'),full_page=True)
 assert not errors
 browser.close()
(ROOT/'evidence/visual-check.json').write_text(json.dumps({'svg_count':len(list((ROOT/'diagrams').glob('*.svg'))),'actual_details_click':True,'rendered':True,'model_sha256':hashlib.sha256((ROOT/(ROOT/'LATEST').read_text().strip()/'model.json').read_bytes()).hexdigest(),'svg_sha256':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [*list((ROOT/'diagrams').glob('*.svg')),ROOT.parent/'ten-system-behavior/systems/eshop/diagrams/live-sequence.svg']},'browser_errors':errors,'note':'manual visual review is recorded separately'},indent=2))
print('All UML SVGs rendered; report loads all diagrams')
