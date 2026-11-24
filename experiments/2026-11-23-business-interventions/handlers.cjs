/* Execute the pinned branch code. Network, ML and message dependencies are controlled. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {stripTypeScriptTypes} = require('node:module');
const {DatabaseSync} = require('node:sqlite');
const assert = require('node:assert/strict');
const [cache, archive, output] = process.argv.slice(2);
const source = (filename) => fs.readFileSync(filename,'utf8');
const rows = [];

function deferred() {
  let resolve;
  const promise = new Promise(r => { resolve = r; });
  return {promise, resolve};
}

async function immich() {
  const ts = source(path.join(cache,'immich.ts'));
  const start = ts.indexOf('  async handleEncodeClip(');
  const end = ts.indexOf('\n  }', start);
  assert(start >= 0 && end > start);
  const production = stripTypeScriptTypes('class Worker {' + ts.slice(start,end+4) + '}\nWorker');
  const Worker = vm.runInNewContext(production,{
    isSmartSearchEnabled: cfg => cfg.enabled, AssetVisibility:{Hidden:'hidden'},
    DatabaseLock:{CLIPDimSize:'clip'}, JobStatus:{Failed:'failed',Skipped:'skipped',Success:'success'}
  });
  const db = new DatabaseSync(':memory:');
  db.exec('CREATE TABLE embeddings(asset TEXT PRIMARY KEY, value TEXT)');
  try {
    for (const mode of ['stable','switch-during-encode','stable-through-lock','switch-during-lock',
                         'disabled','missing-preview','encoding-failure']) {
      const worker = new Worker(), started=deferred(), resume=deferred(), locked=deferred(), unlock=deferred();
      const events=[]; let model='A';
      const read = () => !!db.prepare('SELECT asset FROM embeddings WHERE asset=?').get(mode);
      const hasLock=mode.includes('lock');
      worker.getConfig=async()=>({machineLearning:{enabled:mode!=='disabled',clip:{modelName:model}}});
      worker.assetJobRepository={getForClipEncoding:async()=>({id:mode,visibility:'timeline',files:mode==='missing-preview'?[]:[{path:'square.png'}]})};
      worker.machineLearningRepository={encodeImage:async()=>{events.push('encode-start');started.resolve();await resume.promise;
        if(mode==='encoding-failure')throw Error('controlled ML error');
        events.push('encode-return');return '[1,0]';}};
      worker.databaseRepository={isBusy:()=>hasLock,wait:async()=>{events.push('lock-wait');locked.resolve();await unlock.promise;}};
      worker.logger={verbose(){}};
      worker.searchRepository={upsert:async(id,v)=>{db.prepare('INSERT INTO embeddings VALUES(?,?)').run(id,v);events.push('upsert');}};
      const job=worker.handleEncodeClip({id:mode}).catch(e=>{if(e.message!=='controlled ML error')throw e;return 'encoding-error';});
      const reads={before:read()};
      if(!['disabled','missing-preview'].includes(mode)) {
        await started.promise;reads.duringEncoding=read();
        if(mode==='switch-during-encode')model='B';
        resume.resolve();
        if(hasLock){await locked.promise;reads.duringLock=read();if(mode==='switch-during-lock')model='B';unlock.resolve();}
      }
      const result=await job;reads.after=read();
      const expected={stable:'success','stable-through-lock':'success','switch-during-encode':'skipped',
        'switch-during-lock':'skipped',disabled:'skipped','missing-preview':'failed','encoding-failure':'encoding-error'}[mode];
      assert.equal(result,expected);assert.equal(reads.after,expected==='success');
      assert(Object.entries(reads).every(([point,value])=>point==='after'||!value));
      const row={system:'immich',condition:mode,events:[...events],reads,result};
      if(mode.startsWith('switch-during-')) {
        events.length=0;
        const retry=await worker.handleEncodeClip({id:mode});
        assert.equal(retry,'success');assert.equal(read(),true);
        row.retry={result:retry,events:[...events],after:read()};
      }
      rows.push(row);
    }
  } finally {db.close();}
}

async function aks() {
  const route = require(path.resolve(archive,'aks-store/src/order-service/routes/root.js'));
  for (const condition of ['queue-accepts','queue-rejects']) {
    const inSend=deferred(), release=deferred(), events=[];let handler, code=null, payload;
    await route({post:(_p,h)=>{handler=h;},get(){},
      sendMessage:async(buf)=>{payload=JSON.parse(buf.toString());events.push('send');inSend.resolve();await release.promise;
        if(condition==='queue-rejects')throw Error('controlled queue error');events.push('accepted');}}, {});
    const order={orderId:condition,items:[{productId:1,quantity:3}]};
    const call=handler({body:order},{code:n=>{code=n;events.push('reply');}}).then(()=>true,e=>{if(e.message!=='controlled queue error')throw e;return false;});
    await inSend.promise;assert.equal(code,null);release.resolve();
    const returned=await call;assert.deepEqual(payload,order);assert.equal(code,returned?201:null);
    assert.equal(returned,condition==='queue-accepts');
    rows.push({system:'aks-store',condition,events,replyBeforeQueue:null,handlerReply:code,returned});
  }
}

async function otel() {
  const ts=source(path.join(archive,'otel/src/frontend/pages/api/checkout.ts'));
  const start=ts.indexOf('const PAYMENT_FAILURE_PREFIX'),end=ts.indexOf('export default InstrumentationMiddleware');
  assert(start>=0 && end>start);
  const original=stripTypeScriptTypes(ts.slice(start,end)+'\nhandler');
  for(const condition of ['accepted','catalog-read-fails','card-declined','payment-unavailable','checkout-error','non-post']){
    const calls=[];let status=null,body=null,rejected=null;
    const handler=vm.runInNewContext(original,{
      logger:{info(){},error(){}},trace:{getSpan(){}},context:{active(){}}, SpanStatusCode:{ERROR:2},
      CheckoutGateway:{placeOrder:async()=>{calls.push('place');
        const errors={'card-declined':'failed to charge card: declined','payment-unavailable':'failed to charge card: code = Unavailable','checkout-error':'checkout unavailable'};
        if(errors[condition])throw Error(errors[condition]);
        calls.push('gateway-returned-order');return {order:{orderId:'new-order',items:[{item:{productId:'item',quantity:2},cost:15}]}};}},
      ProductCatalogService:{getProduct:async()=>{calls.push('catalog');if(condition==='catalog-read-fails')throw Error('catalog unavailable');return {id:'item'};}}
    });
    const response={status(n){status=n;return this;},json(v){body=v;},send(v){body=v;}};
    try {await handler({method:condition==='non-post'?'GET':'POST',body:{},query:{}},response);}
    catch(e){rejected=e.message;}
    const expected={accepted:200,'catalog-read-fails':null,'card-declined':422,'payment-unavailable':500,'checkout-error':500,'non-post':405};
    assert.equal(status,expected[condition]);assert.equal(rejected,condition==='catalog-read-fails'?'catalog unavailable':null);
    if(condition==='accepted')assert.equal(body.items[0].item.quantity,2);
    assert.equal(calls.includes('gateway-returned-order'),['accepted','catalog-read-fails'].includes(condition));
    rows.push({system:'otel',condition,calls,handlerStatus:status,code:body?.code||null,rejected});
  }
}

(async()=>{await immich();await aks();await otel();fs.writeFileSync(output,JSON.stringify(rows,null,2));})().catch(e=>{console.error(e);process.exitCode=1;});

