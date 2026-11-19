package ObservedBehavior {
    action def associate_issue_label {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/labels; observed HTTP 201; evidence /19 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues/1/labels; observed HTTP 200; evidence /20 */
        }
        then done;
    }
}
