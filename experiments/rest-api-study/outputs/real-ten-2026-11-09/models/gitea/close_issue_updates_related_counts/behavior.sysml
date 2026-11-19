package ObservedBehavior {
    action def close_issue_updates_related_counts {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PATCH http://127.0.0.1:46800/api/v1/repos/coverageuser/database-recovery/issues/1; observed HTTP 201; evidence /42 */
        }
        then done;
    }
}
