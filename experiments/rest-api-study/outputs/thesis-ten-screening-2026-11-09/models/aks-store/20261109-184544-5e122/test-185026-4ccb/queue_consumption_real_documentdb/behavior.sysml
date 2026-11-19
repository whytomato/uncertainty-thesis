package ObservedBehavior {
    action def queue_consumption_real_documentdb {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45380/api/orders; observed HTTP 201; evidence /13 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45309/order/fetch; observed HTTP 200; evidence /14 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45309/order/fetch; observed HTTP 200; evidence /15 */
        }
        then done;
    }
}
