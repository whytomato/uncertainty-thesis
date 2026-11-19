"""Exercise every independent report page, navigation, diagrams and print layout in Chromium."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];manifest=json.loads((ROOT/'evidence/report-pages.json').read_text());pages=manifest['pages'];checks=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((ROOT/'report.html').as_uri());assert page.locator('.toc a').count()==16;page.screenshot(path=str(ROOT/'evidence/index-desktop.png'),full_page=True)
 for i,info in enumerate(pages):
  assert page.url==(ROOT/info['path']).as_uri();assert page.locator('h1').is_visible();assert page.locator('main').get_attribute('data-page')==str(i+1)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  clicks=0
  if page.locator('details.supporting-models').count():page.locator('details.supporting-models > summary').click()
  if page.locator('details.activity-catalog').count():page.locator('details.activity-catalog > summary').click()
  for detail in page.locator('details.figure').all():
   if detail.get_attribute('open') is None:detail.locator('summary').click();clicks+=1
   assert detail.locator('img').is_visible()
  assert page.locator('img').evaluate_all('(els)=>els.every(e=>e.complete&&e.naturalWidth>0)')
  if info['slug'] in ['method','reading','results','immich','next']:page.screenshot(path=str(ROOT/'evidence'/('page-'+info['slug']+'-desktop.png')),full_page=False)
  research_clicks=0
  if info['slug']=='next':
   for anchor in page.locator('.research-contents a').all():
    target=anchor.get_attribute('href');anchor.click()
    assert page.url.endswith(target)
    assert page.locator(target+' h2').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.top<innerHeight}')
    research_clicks+=1
   for target in ['research-example','research-roadmap']:
    page.locator('.research-contents a[href="#'+target+'"]').click();page.screenshot(path=str(ROOT/'evidence'/('page-'+target+'-desktop.png')),full_page=False)
   page.evaluate('scrollTo(0,0)')
  page.set_viewport_size({'width':390,'height':844});page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  if info['slug'] in ['overview','immich','next']:page.screenshot(path=str(ROOT/'evidence'/('page-'+info['slug']+'-mobile.png')),full_page=False)
  if info['slug']=='next':
   page.locator('.research-contents a[href="#research-roadmap"]').click()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
   page.screenshot(path=str(ROOT/'evidence/page-research-roadmap-mobile.png'),full_page=False)
  page.set_viewport_size({'width':1440,'height':1000});page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');checks.append({'page':info['path'],'forward_navigation':i+1<len(pages),'diagrams_expanded_by_click':clicks,'research_anchor_clicks':research_clicks,'all_images_loaded':True,'desktop_mobile_no_overflow':True})
  if i+1<len(pages):page.locator('a[rel=next]').first.click()
 # Traverse back using the real links, then use the contents directly.
 for _ in range(len(pages)-1):page.locator('a[rel=prev]').first.click()
 assert page.url==(ROOT/'report.html').as_uri()
 page.locator('.toc a').filter(has_text='Immich：').click();assert page.locator('h1').inner_text().startswith('Immich：')
 page.goto((ROOT/'report-print.html').as_uri());page.emulate_media(media='print');assert page.locator('article.print-chapter').count()==16
 assert page.locator('img').evaluate_all('(els)=>els.every(e=>e.complete&&e.naturalWidth>0&&e.getBoundingClientRect().height>0)')
 assert page.locator('article.print-chapter').nth(1).evaluate('(e)=>getComputedStyle(e).breakBefore')=='page'
 assert not errors;browser.close()
(ROOT/'evidence/index-visual.json').write_text(json.dumps({'page_count':16,'checks':checks,'actual_next_clicks':15,'actual_previous_clicks':15,'actual_contents_jump':True,'print_sections_visible':16,'browser_errors':errors},indent=2));print('16 pages, forward/back navigation, contents jump, diagrams, mobile and print layout verified')
