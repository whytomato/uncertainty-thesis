package ObservedBehavior {
    action def foundry_missing_is_503_not_zero_risk {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45622/detect; observed HTTP 503; evidence /22 */
        }
        then done;
    }
}
