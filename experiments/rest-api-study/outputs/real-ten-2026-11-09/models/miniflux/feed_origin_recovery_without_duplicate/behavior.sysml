package ObservedBehavior {
    action def feed_origin_recovery_without_duplicate {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46904/v1/feeds/1/refresh; observed HTTP 204; evidence /26 */
        }
        then done;
    }
}
