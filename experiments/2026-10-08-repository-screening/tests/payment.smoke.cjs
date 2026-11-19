const { test, mock, after } = require('node:test');
const assert = require('node:assert/strict');
const { createRequire } = require('node:module');
const path = require('node:path');
const requirePayment = createRequire(path.resolve('work/repos/opentelemetry-demo/src/payment/package.json'));
const { OpenFeature } = requirePayment('@openfeature/server-sdk');
let variant = 0;
// Only the external flag service boundary is replaced; charge.js and its card
// validator execute unchanged. No payment network is used by this demo code.
mock.method(OpenFeature, 'setProviderAndWait', async () => {});
mock.method(OpenFeature, 'getClient', () => ({ getNumberValue: async () => variant, getBooleanValue: async () => false }));
mock.method(Math, 'random', () => 0.92);
const { charge } = requirePayment('./charge.js');
const request = { creditCard: { creditCardNumber: '4111111111111111', creditCardCvv: 123, creditCardExpirationYear: 2099, creditCardExpirationMonth: 12 }, amount: { units: 1, nanos: 0, currencyCode: 'USD' } };
after(() => mock.restoreAll());
test('off permits a valid synthetic card request', async () => {
  variant = 0;
  assert.ok((await charge(request)).transactionId);
});
test('100% rejects the request before card processing', async () => {
  variant = 1;
  await assert.rejects(charge(request), /Payment request failed/);
});
test('90% label has numeric 0.95 and rejects random sample 0.92', async () => {
  const flags = require('../work/repos/opentelemetry-demo/src/flagd/demo.flagd.json');
  variant = flags.flags.paymentFailure.variants['90%'];
  assert.equal(variant, 0.95);
  await assert.rejects(charge(request), /Payment request failed/);
  variant = 0.9;
  assert.ok((await charge(request)).transactionId);
});
test('invalid card is a deterministic validation failure with flag off', async () => {
  variant = 0;
  await assert.rejects(charge({ ...request, creditCard: { ...request.creditCard, creditCardNumber: '0000000000000000' } }), /invalid/);
});
