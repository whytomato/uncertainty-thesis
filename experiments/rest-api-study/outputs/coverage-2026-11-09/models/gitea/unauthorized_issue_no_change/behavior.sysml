package ObservedBehavior {
    action def unauthorized_issue_no_change {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues; observed HTTP 401; evidence /27 */
        }
        then done;
    }
}
