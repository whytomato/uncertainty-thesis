package ObservedBehavior {
    action def create_subtask_and_comment {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46905/jsonrpc.php; observed HTTP 200; evidence /15 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46905/jsonrpc.php; observed HTTP 200; evidence /16 */
        }
        then done;
    }
}
