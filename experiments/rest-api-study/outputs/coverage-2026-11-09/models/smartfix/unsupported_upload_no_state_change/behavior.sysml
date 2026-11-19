package ObservedBehavior {
    action def unsupported_upload_no_state_change {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45701/documents/upload; observed HTTP 400; evidence /11 */
        }
        then done;
    }
}
