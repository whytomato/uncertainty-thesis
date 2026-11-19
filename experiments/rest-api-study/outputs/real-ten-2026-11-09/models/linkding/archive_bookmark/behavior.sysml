package ObservedBehavior {
    action def archive_bookmark {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46903/api/bookmarks/1/archive/; observed HTTP 204; evidence /27 */
        }
        then done;
    }
}
