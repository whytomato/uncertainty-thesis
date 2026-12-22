// Exercise the archived checkout handler; intercept only its two service boundaries.
const fs = require('node:fs');
const vm = require('node:vm');
const {stripTypeScriptTypes} = require('node:module');
const [source, batch] = process.argv.slice(2);
const text = fs.readFileSync(source, 'utf8');
const start = text.indexOf('const PAYMENT_FAILURE_PREFIX');
const end = text.indexOf('export default InstrumentationMiddleware');
if (start < 0 || end <= start) throw Error('checkout handler source not found');
const js = stripTypeScriptTypes(text.slice(start, end) + '\nhandler');
const fresh = batch === 'validation';

async function trial(block, product, quantity, cost, fail) {
  const context = {order: batch + '-order-' + block, currency: fresh ? 'EUR' : 'USD'};
  const input = {order: context.order, currency: context.currency};
  const controls = {product, quantity, cost, fail};
  const events = [];
  let terminal = {};
  const items = [{item: {productId: product, quantity}, cost}];
  if (fresh) items.push({item: {productId: 'fixed-' + block, quantity: 1}, cost: 3});
  const handler = vm.runInNewContext(js, {
    logger:{info(){}, error(){}}, trace:{getSpan(){}}, context:{active(){}}, SpanStatusCode:{ERROR:2},
    CheckoutGateway:{placeOrder:async () => {
      events.push({result:'orderReply', fields:{productId:product, quantity, cost, orderId:context.order}});
      return {order:{orderId:context.order, items}};
    }},
    ProductCatalogService:{getProduct:async (id, currency) => {
      events.push({call:'getProduct', args:{id, currency}});
      if (fail) throw Error('controlled catalog failure');
      return {id};
    }}
  });
  const response = {status(n){this.code=n;return this;}, json(body){
    if (this.code !== 200) throw Error('unexpected checkout response');
    terminal = {productId:body.items[0].item.productId, quantity:body.items[0].item.quantity,
                cost:body.items[0].cost, orderId:body.orderId};
  }};
  let complete = true;
  try {await handler({method:'POST', body:{}, query:{currencyCode:context.currency}},response);}
  catch(e) {if (!fail || e.message !== 'controlled catalog failure') throw e; complete=false;}
  if (complete === fail || (complete && !terminal.orderId)) throw Error('incomplete observation');
  console.log(JSON.stringify({system:'OTel', context,input,controls,events,terminal,complete,
    interventions:{product:'orderReply',quantity:'orderReply',cost:'orderReply',fail:'getProduct'}}));
}

(async () => {
  for (const block of [1,2]) {
    const sku = fresh ? ['green','amber','violet'] : ['red','blue'];
    const quantities = fresh ? [3,8] : [1,2];
    const costs = fresh ? [17,29] : [5,11];
    for (const product of sku) for (const q of quantities) for (const c of costs)
      await trial(block, product+'-'+block, q, c, false);
    if (fresh) await trial(block, sku[0]+'-'+block, quantities[0], costs[0], true);
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
