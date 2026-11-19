package ObservedBehavior {
    action def invalid_issue_no_change {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues; observed HTTP 422; evidence /24 */
        }
        then done;
    }
}
