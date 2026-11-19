package ObservedBehavior {
    action def invalid_task_no_state_change {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46901/api/v1/projects/2/tasks; observed HTTP 400; evidence /20 */
        }
        then done;
    }
}
