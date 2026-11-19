package ObservedBehavior {
    action def fetch_and_create_tagged_bookmark {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46903/api/bookmarks/; observed HTTP 201; evidence /8 */
        }
        then done;
    }
}
