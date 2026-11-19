package ObservedBehavior {
    action def aks_original_frontend_queue_database {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45380; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45380/api/products; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:45380/api/orders; observed HTTP 201; evidence /2 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:45309/order/fetch; observed HTTP 200; evidence /3 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:45309/order/fetch; observed HTTP 200; evidence /4 */
        }
        then done;
    }
}
