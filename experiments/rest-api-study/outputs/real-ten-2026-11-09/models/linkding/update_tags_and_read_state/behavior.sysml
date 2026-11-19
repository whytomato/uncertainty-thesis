package ObservedBehavior {
    action def update_tags_and_read_state {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PATCH http://127.0.0.1:46903/api/bookmarks/1/; observed HTTP 200; evidence /14 */
        }
        then done;
    }
}
