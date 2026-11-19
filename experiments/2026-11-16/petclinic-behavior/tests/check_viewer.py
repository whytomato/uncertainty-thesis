"""Browser checks for state selection, model simulation, reset and SVG export."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def main():
    evidence=ROOT/'visual-checks';evidence.mkdir(exist_ok=True)
    results=[];errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'report.html').as_uri())
        assert page.locator('#states button').count()==18
        assert page.locator('#edges tr').count()==8
        # Business examples must retain the actual model edges, including orphan visits.
        assert page.locator('.business-example tbody tr').count()==7
        assert '当前主人已建档' in page.locator('.business-example').first.inner_text()
        assert '当前宠物不存在' in page.locator('.business-example').nth(1).inner_text()
        assert '201' in page.locator('.business-example').nth(1).inner_text()
        assert '当前主人不存在' in page.locator('[data-state="s0"]').inner_text()
        # Visit all states; their SVGs must expose the selected learned ID.
        for i in range(18):
            sid='s'+str(i);page.locator(f'[data-state="{sid}"]').click()
            assert page.locator('#stateTitle').inner_text()=='当前业务情况（'+sid+'）'
            assert sid in page.locator('#diagram svg text').first.text_content()
            assert page.locator('#edges tr').count()==8
        page.locator('#reset').click()
        page.locator('details summary').click()
        page.locator('[data-action="add_pet"]').click()
        assert json.loads(page.locator('#output').inner_text())['status']==404
        page.locator('[data-action="add_visit"]').click()
        output=json.loads(page.locator('#output').inner_text())
        assert output['status']==201 and not output['observed']['selected_pet_present']
        page.locator('#reset').click()
        for action in ['new_owner','add_pet','add_visit','aggregate']:
            page.locator('[data-action="'+action+'"]').click()
        output=json.loads(page.locator('#output').inner_text())
        assert output['aggregate']['selected_pet_visits']=='1'
        for width,height in [(1440,1000),(1920,1080),(390,844)]:
            page.set_viewport_size({'width':width,'height':height})
            bounds=page.evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth})')
            assert bounds['scroll']<=bounds['width'],bounds
            results.append(bounds)
            page.screenshot(path=str(evidence/f'viewer-{width}.png'),full_page=True)
        page.goto((ROOT/'model-focus.svg').as_uri())
        page.set_viewport_size({'width':1200,'height':1000})
        page.locator('svg').screenshot(path=str(ROOT/'model-focus.png'))
        assert not errors,errors
        browser.close()
    (evidence/'result.json').write_text(json.dumps({'passed':True,'states_checked':18,'viewport_checks':results,
        'checks':['all states and 8 inputs','invalid-order 404','orphan visit 201','full chain aggregate','reset','SVG raster export'],
        'page_errors':errors,'renderer':'Chrome via Playwright'},indent=2))
    print('Viewer and SVG render checks passed')

if __name__=='__main__':main()
