package ObservedBehavior {
    action def provider_truncation {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:11435/api/generate; observed HTTP 200; evidence /8 */
        }
        then done;
    }
}
