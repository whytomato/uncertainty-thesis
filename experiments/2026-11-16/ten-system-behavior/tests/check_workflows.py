"""Render all full UML activities and exercise actual zoom controls in Chromium."""
import json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for item in json.loads((ROOT/'inventory.json').read_text())['systems']:
  folder=ROOT/'systems'/item['system']/'workflow';page.goto((folder/'viewer.html').as_uri())
  assert page.locator('svg g.node').count()>0
  old=page.locator('#scale').inner_text();page.locator('#plus').click();assert page.locator('#scale').inner_text()!=old
  page.locator('#actual').click();assert page.locator('#scale').inner_text()=='100%'
  page.locator('#fit').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  if item['system'] in ['quarkus','immich','petclinic']:page.screenshot(path=str(folder/'viewer-desktop.png'),full_page=False)
  page.set_viewport_size({'width':390,'height':844});page.locator('#fit').click();page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  page.set_viewport_size({'width':1440,'height':1000})
  for kind in ['overview','expanded']:
   svg=folder/('activity-'+kind+'.svg');page.goto(svg.as_uri());assert page.locator('svg').count()==1
   if kind=='overview' and item['system'] in ['quarkus','immich']:page.locator('svg').screenshot(path=str(folder/('activity-'+kind+'.png')))
  checks.append({'system':item['system'],'actual_zoom_clicks':3,'desktop_mobile_no_overflow':True,'svg_sha256':{str(s):hashlib.sha256(s.read_bytes()).hexdigest() for s in folder.glob('*.svg')}})
 assert not errors;browser.close()
(ROOT/'evidence/workflow-visual.json').write_text(json.dumps({'checks':checks,'browser_errors':errors},indent=2));print('Ten whole-activity viewers and 20 SVGs verified in Chromium')
