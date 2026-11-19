package ObservedBehavior {
    action def database_write_lock_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PATCH http://127.0.0.1:46903/api/bookmarks/1/; observed HTTP 200; evidence /24 */
        }
        then done;
    }
}
