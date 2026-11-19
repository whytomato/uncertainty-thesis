package ObservedBehavior {
    action def database_outage_no_business_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/tags/; observed HTTP 500; evidence /61 */
        }
        then done;
    }
}
