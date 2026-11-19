package ObservedBehavior {
    action def create_issue {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues; observed HTTP 201; evidence /11 */
        }
        then done;
    }
}
