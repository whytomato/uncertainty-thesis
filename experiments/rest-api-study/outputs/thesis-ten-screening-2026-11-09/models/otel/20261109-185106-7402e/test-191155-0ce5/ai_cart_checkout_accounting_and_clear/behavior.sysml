package ObservedBehavior {
    action def ai_cart_checkout_accounting_and_clear {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45200/api/checkout?currencyCode=USD; observed HTTP 200; evidence /20 */
        }
        then done;
    }
}
