package ObservedBehavior {
    action def boutique_checkout_and_cart_clear {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45100/cart/checkout; observed HTTP 200; evidence /5 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45100/cart; observed HTTP 200; evidence /7 */
        }
        then done;
    }
}
