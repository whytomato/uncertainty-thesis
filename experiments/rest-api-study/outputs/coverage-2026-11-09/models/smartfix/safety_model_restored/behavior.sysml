package ObservedBehavior {
    action def safety_model_restored {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45703/safety/evaluate; observed HTTP 200; evidence /6 */
        }
        then done;
    }
}
