package ObservedBehavior {
    action def smartfix_baseline_missing_model_characterization {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45707/llm/generate; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:45703/safety/evaluate; observed HTTP 200; evidence /1 */
        }
        then done;
    }
}
