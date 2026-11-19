package ObservedBehavior {
    action def provider_failure_no_write_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:28084/chatclient; observed HTTP 200; evidence /7 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:28084/chatclient; observed HTTP 200; evidence /11 */
        }
        then done;
    }
}
