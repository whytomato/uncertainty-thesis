// Independent component replay. Coordinates are relative to the archived production source.
const fs = require('node:fs');
const vm = require('node:vm');
const {stripTypeScriptTypes} = require('node:module');
const assert = require('node:assert/strict');
const [immichFile, otelFile, aksFile] = process.argv.slice(2);
const rows = [];

function component(file, first, last, prefix, suffix, scope, trace, instrument) {
  const lines = fs.readFileSync(file, 'utf8').split(/\r?\n/);
  const start = lines.findIndex(x => x.startsWith(first));
  const end = lines.findIndex((x, i) => i > start && x.startsWith(last));
  assert(start >= 0 && end > start);
  const body = lines.slice(start, end).map((line, i) => {
    if (!instrument) return line;
    const n = start+i+1;
    // The two pinned methods use braced, single-line if headers. Record each evaluated predicate once.
    return line.replace(/^(\s*)if \((.*)\) \{$/, (_, indent, expr) =>
      indent+'if (traceGuard('+n+', ('+expr+'))) {'
    ).replace(/^(\s*)return (?=\S)/, '$1return traceReturn('+n+'), ');
  }).join('\n');
  return vm.runInNewContext(stripTypeScriptTypes(prefix+body+suffix), {
    ...scope,
    traceGuard: (line, value) => {trace.guards.push({line, arm:Boolean(value)});return value;},
    traceReturn: line => trace.returns.push(line)
  });
}

async function runImmich(mode, trace, instrument) {
  const Worker = component(immichFile, '  async handleEncodeClip(', '  }', 'class Worker {\n','\n  }\n}\nWorker', {
    isSmartSearchEnabled: cfg => cfg.enabled, JobStatus: {Skipped:'skipped', Success:'success', Failed:'failed'},
    AssetVisibility:{Hidden:'hidden'}, DatabaseLock:{CLIPDimSize:'clip'}
  }, trace, instrument);
  const worker = new Worker();
  let n=0, writes=0;
  worker.getConfig=async()=>({machineLearning:{enabled:mode!=='disabled',clip:{modelName: ++n===2 && mode==='changed'?'B':'A'}}});
  worker.assetJobRepository={getForClipEncoding:async()=>({files:mode==='missing'?[]:[{path:'image'}],visibility:mode==='hidden'?'hidden':'timeline'})};
  worker.machineLearningRepository={encodeImage:async()=>[1,0]};
  worker.databaseRepository={isBusy:()=>false};
  worker.searchRepository={upsert:async()=>{writes++;}};
  const value=await worker.handleEncodeClip({id:'fixture'});
  return {value, writes};
}

async function runOtel(mode, trace, instrument) {
  const errors = {declined:'failed to charge card: declined', unavailable:'failed to charge card: code = Unavailable',
    internal:'failed to charge card: code = Internal', other:'gateway unavailable'};
  const handler=component(otelFile, 'const PAYMENT_FAILURE_PREFIX', 'export default', '', '\nhandler', {
    trace:{getSpan(){}}, context:{active(){}}, SpanStatusCode:{ERROR:2}, logger:{error(){},info(){}},
    CheckoutGateway:{placeOrder:async()=>{if(mode in errors) throw Error(errors[mode]);return {order:{items:[]}};}}
  }, trace, instrument);
  let value, code=null;
  await handler({method:mode==='get'?'GET':'POST',body:{},query:{}},{
    status(n){value=n;return this;},json(body){code=body.code??null;},send(){}
  });
  return {value,code};
}

(async()=>{
  for(const [system, run, cases] of [
    ['immich', runImmich, {unchanged:'success', disabled:'skipped',hidden:'skipped',changed:'skipped',missing:'failed'}],
    ['otel', runOtel, {success:200,declined:422,unavailable:500,internal:500,other:500,get:405}]
  ]){
    for(const [input,expected] of Object.entries(cases)){
      const trace={guards:[],returns:[]};
      const plain=await run(input,trace,false);
      const observed=await run(input,trace,true);
      assert.deepEqual(observed,plain);
      assert.equal(plain.value,expected);
      if(system==='immich') assert.equal(plain.writes,Number(expected==='success'));
      if(system==='otel') assert.equal(plain.code,expected===422?'PAYMENT_FAILED':null);
      rows.push({system,input,output:plain,...trace});
    }
  }
  let post;
  for(const reject of [false,true]){
    const sites=[];
    const sent=[];
    let value=null;
    await require(aksFile)({get(){},post(_,fn){post=fn;},
      async sendMessage(bytes){sent.push(JSON.parse(bytes));if(reject)throw Error('queue refused');}}, {});
    const pending=post({body:{orderId:'audit'}},{code(n){
      value=n;
      const frame=new Error().stack.split('\n').find(line=>line.includes(aksFile));
      assert(frame);
      sites.push(Number(frame.match(/:(\d+):\d+\)?$/)[1]));
    }});
    if(reject) await assert.rejects(pending,/queue refused/);
    else await pending;
    assert.deepEqual(sent,[{orderId:'audit'}]);
    assert.equal(value,reject?null:201);
    rows.push({system:'aks-store',input:reject?'reject':'accept',output:{value,sent},returns:sites,guards:[]});
  }
  process.stdout.write(JSON.stringify(rows));
})().catch(e=>{console.error(e);process.exitCode=1;});
