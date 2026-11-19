package ObservedBehavior {
    action def otel_checkout_cart_cleared {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45200/api/checkout?currencyCode=USD; observed HTTP 200; evidence /5 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45200/api/cart?sessionId=research-b76cac2a71f145a594e66f74718c8979&currencyCode=USD; observed HTTP 200; evidence /6 */
        }
        then done;
    }
}
