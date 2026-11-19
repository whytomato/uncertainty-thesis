package ObservedBehavior {
    action def legitimate_empty_then_saved_visit {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:29180/api/customer/owners; observed HTTP 201; evidence /6 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:29180/api/customer/owners/11/pets; observed HTTP 201; evidence /8 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:29180/api/gateway/owners/11; observed HTTP 200; evidence /9 */
        }
        then action request_4 {
            doc /* POST http://127.0.0.1:29180/api/visit/owners/11/pets/14/visits; observed HTTP 201; evidence /10 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:29180/api/gateway/owners/11; observed HTTP 200; evidence /11 */
        }
        then done;
    }
}
