package ObservedBehavior {
    action def petclinic_browser_gateway_date_fixed {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:41080/api/visit/owners/11/pets/14/visits; observed HTTP 201; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:41080/api/gateway/owners/11; observed HTTP 200; evidence /1 */
        }
        then done;
    }
}
