package ObservedBehavior {
    action def write_lock_failure {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46902/api/memos; observed HTTP 500; evidence /22 */
        }
        then done;
    }
}
