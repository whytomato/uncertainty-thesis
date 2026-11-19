package ObservedBehavior {
    action def otel_cart_valkey {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45200; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45200/api/products?currencyCode=USD; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:45200/api/cart; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
