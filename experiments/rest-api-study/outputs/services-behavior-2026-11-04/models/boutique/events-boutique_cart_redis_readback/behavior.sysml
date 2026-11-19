package ObservedBehavior {
    action def boutique_cart_redis_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45100/; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:45100/cart; observed HTTP 302; evidence /1 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45100/cart; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
