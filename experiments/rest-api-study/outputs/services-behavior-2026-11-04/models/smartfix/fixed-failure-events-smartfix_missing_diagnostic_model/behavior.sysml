package ObservedBehavior {
    action def smartfix_missing_diagnostic_model {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45707/llm/generate; observed HTTP 503; evidence /0 */
        }
        then done;
    }
}
