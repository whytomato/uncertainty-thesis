package ObservedBehavior {
    action def visit_date_Asia_Shanghai_2024_02_29 {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47983/owners/1/pets/1/visits; observed HTTP 201; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:47983/owners/1/pets/1/visits; observed HTTP 200; evidence /1 */
        }
        then done;
    }
}
