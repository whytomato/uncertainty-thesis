const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const http = require('node:http')
const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))
const { chromium, expect } = require(require.resolve('@playwright/test',{paths:[cfg.web]}))
const out = { navigations: [], readbacks: {} }

async function read(url) {
  const res=await fetch(url)
  assert.equal(res.status,200)
  return res.json()
}

async function clinic(page,base) {
  const go=async route=>{await page.goto(base+route);out.navigations.push(route)}
  await go('/welcome')
  await expect(page.locator('body')).toContainText('Welcome')
  await go('/vets')
  await expect(page.locator('tbody tr').first()).toBeVisible()
  await go('/owners/new')
  for (const [field,value] of Object.entries({'first-name':'Page','last-name':'ClinicCase',address:'Sample street',city:'Lab',telephone:'1234567890'}))
    await page.locator('#owner-'+field).fill(value)
  await page.locator('form button[type=submit]').first().click()
  await page.waitForURL('**/owners')
  await page.locator('#owner-query').fill('ClinicCase')
  await expect(page.locator('tbody tr')).toHaveCount(1)
  const owners=await read(base+'/api/customer/owners')
  const id=owners.find(o=>o.lastName==='ClinicCase').id
  await go('/owners/'+id+'/edit')
  await page.locator('#owner-city').fill('New City')
  await page.locator('form button[type=submit]').first().click()
  await page.waitForURL('**/owners/details/'+id)
  await expect(page.locator('body')).toContainText('New City')
  await go('/owners/'+id+'/new-pet')
  await page.locator('#pet-name').fill('PagePet')
  await page.locator('#pet-birth-date').fill('2020-02-01')
  await page.locator('#pet-type').selectOption({index:1})
  await page.locator('form button[type=submit]').first().click()
  await page.waitForURL('**/owners/details/'+id)
  const pet=(await read(base+'/api/gateway/owners/'+id)).pets[0].id
  await go('/owners/'+id+'/pets/'+pet)
  await page.locator('#pet-name').fill('RenamedPet')
  await page.locator('form button[type=submit]').first().click()
  await page.waitForURL('**/owners/details/'+id)
  await go('/owners/'+id+'/pets/'+pet+'/visits')
  await page.locator('#visit-date').fill('2022-01-01')
  await page.locator('#visit-description').fill('Browser check')
  await page.locator('form button[type=submit]').first().click()
  await page.waitForURL('**/owners/details/'+id)
  const saved=await read(base+'/api/gateway/owners/'+id)
  assert.equal(saved.city,'New City')
  assert.deepEqual(saved.pets.map(p=>[p.name,p.visits[0].description]),[['RenamedPet','Browser check']])
  await page.locator('#chat-message').fill('hello')
  await page.getByRole('button',{name:'Send',exact:true}).click()
  await expect(page.locator('body')).toContainText('fixture text')
  await go('/unknown-page')
  await expect(page.locator('body')).toContainText('Welcome')
  out.readbacks={owner:id,pet,city:saved.city,pet_name:saved.pets[0].name,visit:saved.pets[0].visits[0].description,chat:'fixture text'}
}

async function serve(dist) {
  const root=path.resolve(dist)
  const server=http.createServer((req,res)=>{
    let target=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname))
    if(!target.startsWith(root+path.sep)&&target!==root){res.writeHead(403);res.end();return}
    if(!fs.existsSync(target)||!fs.statSync(target).isFile()) target=path.join(root,'index.html')
    const types={'.js':'text/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml','.png':'image/png'}
    res.writeHead(200,{'content-type':types[path.extname(target)]||'application/octet-stream'})
    fs.createReadStream(target).pipe(res)
  })
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve))
  return [server,'http://127.0.0.1:'+server.address().port]
}

async function aks(page) {
  const [a,admin]=await serve(path.join(cfg.work,'store-admin/dist'))
  const [b,front]=await serve(path.join(cfg.work,'store-front/dist'))
  const go=async (base,p)=>{await page.goto(base+p);out.navigations.push((base===admin?'admin':'front')+p)}
  const mappings=[['/api/makeline',cfg.make],['/api/orders',cfg.orders],['/api/products',cfg.product],['/api/product',cfg.product],['/api/ai',cfg.product+'/ai']]
  try {
    await page.route('**/api/**',async route=>{
      const p=new URL(route.request().url()).pathname
      const pair=mappings.find(([k])=>p===k||p.startsWith(k+'/'))
      if(!pair)throw new Error('unexpected business route '+p)
      const url=pair[1]+(p.slice(pair[0].length)||'/')
      const response=await route.fetch({url})
      await route.fulfill({response})
    })
    page.on('dialog',d=>d.accept())
    await go(admin,'/products')
    await go(admin,'/product/add')
    await page.locator('#product-name').fill('Shelf Tea')
    await page.locator('#product-price').fill('3.25')
    await page.locator('#product-tags').fill('green,tea')
    await page.locator('.ai-button').first().click()
    await expect(page.locator('#product-description')).toHaveValue('fixture text')
    await page.locator('#product-image-btn').click()
    await expect(page.locator('#product-image-container img')).toHaveAttribute('src',/^data:image/)
    await page.locator('#product-price').fill('0')
    let submitted=0
    const countSave=r=>{if(new URL(r.url()).pathname==='/api/product' && r.method()==='POST') submitted++}
    page.on('request',countSave)
    await page.getByRole('button',{name:'Save Product'}).click()
    await expect(page.locator('.validation-errors')).toContainText('greater than 0')
    page.off('request',countSave)
    assert.equal(submitted,0)
    const direct=await fetch(cfg.product+'/',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({id:0,name:'ZeroControl',description:'control',image:'/z',price:0})})
    assert.equal(direct.status,200)
    const zero=await direct.json()
    assert.equal((await read(cfg.product+'/'+zero.id)).price,0)
    assert.equal((await fetch(cfg.product+'/'+zero.id,{method:'DELETE'})).status,200)
    await page.locator('#product-price').fill('3.25')
    await page.getByRole('button',{name:'Save Product'}).click()
    await page.waitForURL(/\/product\/\d+$/)
    const id=Number(page.url().split('/').pop())
    await page.getByRole('button',{name:'Edit Product'}).click()
    await page.waitForURL('**/product/'+id+'/edit')
    await expect(page.locator('#product-name')).toHaveValue('Shelf Tea')
    await page.locator('#product-price').fill('4.50')
    await page.getByRole('button',{name:'Save Product'}).click()
    await page.waitForURL('**/product/'+id)
    const product=await read(cfg.product+'/'+id)
    assert.equal(product.price,4.5)
    await go(front,'/')
    await go(front,'/product/'+id)
    await page.locator('.quantity-input').fill('2')
    await page.getByRole('button',{name:'Add to Cart'}).click()
    await go(front,'/cart')
    await expect(page.locator('body')).toContainText('Shelf Tea')
    const sent=page.waitForRequest(r=>new URL(r.url()).pathname==='/api/orders'&&r.method()==='POST')
    await page.locator('.checkout-button').click()
    const payload=(await sent).postDataJSON()
    await expect.poll(async()=>JSON.parse(await page.evaluate(()=>localStorage.getItem('cart')))).toEqual([])
    let order
    await expect.poll(async()=>{
      order=(await read(cfg.make+'/order/fetch')||[]).find(r=>r.customerId===payload.customerId)
      return order?.status
    },{timeout:25000}).toBe(0)
    await go(admin,'/orders')
    await go(admin,'/order/'+order.orderId)
    await page.route('**/api/makeline/order', route=>route.fulfill({status:503,body:'injected failure'}),{times:1})
    const failed=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/makeline/order' && r.request().method()==='PUT')
    await page.getByRole('button',{name:'Complete Order'}).click()
    assert.equal((await failed).status(),503)
    await expect(page.locator('.status-completed')).toContainText('Completed')
    assert.equal((await read(cfg.make+'/order/'+order.orderId)).status,0)
    await go(admin,'/order/'+order.orderId)
    await page.getByRole('button',{name:'Complete Order'}).click()
    await expect.poll(async()=>(await read(cfg.make+'/order/'+order.orderId)).status).toBe(1)
    const final=await read(cfg.make+'/order/'+order.orderId)
    assert.deepEqual(final.items,[{productId:id,quantity:2,price:4.5}])
    out.readbacks={product_id:id,edited_price:product.price,order_id:order.orderId,items:final.items,status:final.status,cart_after:[],zero_price:{ui_sent:submitted,direct_http:direct.status},injected_update_503:{ui:"Completed",backend_status:0}}
  } finally {await page.unrouteAll({behavior:"wait"});a.close();b.close()}
}

async function main(){
  const browser=await chromium.launch({executablePath:cfg.browser,headless:true})
  try {
    const page=await browser.newPage()
    page.setDefaultTimeout(10000)
    if(cfg.mode==='clinic')await clinic(page,cfg.gateway)
    else await aks(page)
    out.browser=browser.version()
    fs.writeFileSync(cfg.out,JSON.stringify(out,null,2)+'\n')
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
