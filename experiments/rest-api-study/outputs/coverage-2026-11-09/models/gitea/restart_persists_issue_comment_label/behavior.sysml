package ObservedBehavior {
    action def restart_persists_issue_comment_label {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues/1; observed HTTP 200; evidence /45 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues/1/comments; observed HTTP 200; evidence /46 */
        }
        then done;
    }
}
