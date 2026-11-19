package ObservedBehavior {
    action def database_write_lock_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46905/jsonrpc.php; observed HTTP 200; evidence /32 */
        }
        then done;
    }
}
