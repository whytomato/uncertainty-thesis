const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {chromium}=require('/Users/whytomato/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--disable-background-networking']});
 try{
 const page=await browser.newPage({viewport:{width:1350,height:950}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 const dir=path.resolve('outputs/状态与不确定性'); await page.goto(pathToFileURL(path.join(dir,'十套系统状态图谱.html')).href);
 const keys=await page.locator('#systems button').evaluateAll(bs=>bs.map(b=>b.dataset.key));
 assert.equal(keys.length,10);let totals={states:0,edges:0,local:0};
 for(const k of keys){
  await page.locator('[data-key="'+k+'"]').click();const ref=JSON.parse(await page.locator('#data').textContent())[k];
  assert.equal(await page.locator('#view .edge').count(),ref.testEdges.length);
  await page.locator('#edgelist summary').click();await page.locator('#rows button').first().click();assert(await page.locator('#detail').textContent());
  await page.locator('#full').click();assert.equal(await page.locator('#view .edge').count(),ref.edges.length);assert.equal(await page.locator('#view .node').count(),ref.states.length);
  totals.states+=ref.states.length;totals.edges+=ref.edges.length;
  for(const s of ref.states){
   await page.selectOption('#state',s.id);assert.equal(await page.locator('#view .edge').count(),ref.edges.filter(e=>e.from===s.id).length);
   assert.equal(await page.locator('#rows tr').count(),ref.edges.filter(e=>e.from===s.id).length);totals.local++;
  }
 }
 assert.deepEqual(totals,{states:78,edges:305,local:78});
 await page.locator('[data-key="immich"]').click();await page.locator('#zoom').click();await page.locator('#fit').click();
 await page.screenshot({path:'work/deeper/atlas-desktop.png'});await page.setViewportSize({width:390,height:844});
 assert(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth));
 await page.screenshot({path:'work/deeper/atlas-mobile.png'});assert.deepEqual(errors,[]);
 await page.goto(pathToFileURL(path.resolve('work/deeper/print.html')).href);await page.emulateMedia({media:'print'});
 await page.evaluate(()=>document.fonts.ready);const metrics=await page.locator('section').evaluateAll(els=>els.map(e=>({height:e.getBoundingClientRect().height,clearance:e.getBoundingClientRect().bottom-e.lastElementChild.getBoundingClientRect().bottom})));
 assert(metrics.every(p=>p.clearance>18),JSON.stringify(metrics));
 await page.pdf({path:path.join(dir,'状态转移怎样影响后续业务.pdf'),preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});
 console.log(JSON.stringify({totals,metrics,errors}));}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
