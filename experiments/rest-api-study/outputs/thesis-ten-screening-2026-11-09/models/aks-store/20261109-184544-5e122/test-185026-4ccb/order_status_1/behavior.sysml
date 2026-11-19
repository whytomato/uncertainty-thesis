package ObservedBehavior {
    action def order_status_1 {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:45309/order; observed HTTP 200; evidence /19 */
        }
        then done;
    }
}
