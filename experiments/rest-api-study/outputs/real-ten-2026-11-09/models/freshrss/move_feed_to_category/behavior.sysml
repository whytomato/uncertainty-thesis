package ObservedBehavior {
    action def move_feed_to_category {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46906/api/greader.php/reader/api/0/subscription/edit; observed HTTP 200; evidence /15 */
        }
        then done;
    }
}
