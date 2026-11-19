package ObservedBehavior {
    action def database_outage_no_partial_business_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46904/v1/categories; observed HTTP 401; evidence /30 */
        }
        then done;
    }
}
