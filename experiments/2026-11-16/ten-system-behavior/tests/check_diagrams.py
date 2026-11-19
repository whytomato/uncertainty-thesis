"""Real Chromium render checks for generated UML and expandable reports."""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
checks=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for base in (ROOT/'systems').iterdir():
  if not (base/'report.html').exists() or not (base/'view-manifest.json').exists():continue
  count=0
  for svg in (base/'diagrams').glob('*.svg'):
   page.goto(svg.as_uri());assert page.locator('svg').count()==1
   # State/activity images remain exportable. Long traces use scalable SVG directly.
   if svg.stem=='state-machine':page.locator('svg').screenshot(path=str(svg.with_suffix('.png')))
   count+=1
  page.goto((base/'report.html').as_uri());page.locator('details').first.click();assert page.locator('details').first.get_attribute('open') is not None
  assert page.locator('img').evaluate_all('(els)=>els.every(e=>e.complete&&e.naturalWidth>0)')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  page.screenshot(path=str(base/'report-desktop.png'),full_page=False)
  page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  page.set_viewport_size({'width':1440,'height':1000});checks.append({'system':base.name,'model_sha256':json.loads((base/'view-manifest.json').read_text())['model_sha256'],'svg_sha256':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in (base/'diagrams').glob('*.svg')},'svg_count':count,'actual_details_click':True,'all_images_loaded':True,'mobile_no_page_overflow':True})
 assert not errors;browser.close()
(ROOT/'evidence').mkdir(exist_ok=True);(ROOT/'evidence/visual-check.json').write_text(json.dumps({'checks':checks,'browser_errors':errors},indent=2));print(json.dumps([{'system':x['system'],'svg_count':x['svg_count'],'verified':x['all_images_loaded']} for x in checks]))
