package ObservedBehavior {
    action def missing_safety_model {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45703/safety/evaluate; observed HTTP 503; evidence /4 */
        }
        then done;
    }
}
