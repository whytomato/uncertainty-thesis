package ObservedBehavior {
    action def database_outage_write_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/sessions; observed HTTP 401; evidence /26 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47201/api/v1/sessions; observed HTTP 201; evidence /29 */
        }
        then done;
    }
}
