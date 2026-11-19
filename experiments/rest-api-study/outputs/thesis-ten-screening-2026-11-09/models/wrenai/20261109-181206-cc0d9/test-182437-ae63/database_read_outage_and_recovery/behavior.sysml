package ObservedBehavior {
    action def database_read_outage_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /22 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /24 */
        }
        then done;
    }
}
