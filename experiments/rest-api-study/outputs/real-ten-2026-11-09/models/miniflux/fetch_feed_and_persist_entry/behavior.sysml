package ObservedBehavior {
    action def fetch_feed_and_persist_entry {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46904/v1/feeds; observed HTTP 201; evidence /12 */
        }
        then done;
    }
}
