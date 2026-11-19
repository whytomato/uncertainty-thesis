package ObservedBehavior {
    action def smartfix_provider_truncation_characterization {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:11435/api/generate; observed HTTP 200; evidence /0 */
        }
        then done;
    }
}
