package ObservedBehavior {
    action def aks_order_state_2 {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:45309/order; observed HTTP 200; evidence /11 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45309/order/69918; observed HTTP 200; evidence /12 */
        }
        then done;
    }
}
