package ObservedBehavior {
    action def database_lock_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46906/api/greader.php/reader/api/0/subscription/quickadd; observed HTTP 200; evidence /36 */
        }
        then done;
    }
}
