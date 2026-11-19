package ObservedBehavior {
    action def banking_risk_missing_provider_baseline {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45622/detect; observed HTTP 200; evidence /0 */
        }
        then done;
    }
}
