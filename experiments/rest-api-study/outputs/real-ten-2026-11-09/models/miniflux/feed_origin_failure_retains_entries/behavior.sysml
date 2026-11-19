package ObservedBehavior {
    action def feed_origin_failure_retains_entries {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46904/v1/feeds/1/refresh; observed HTTP 500; evidence /23 */
        }
        then done;
    }
}
