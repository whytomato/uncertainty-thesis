package ObservedBehavior {
    action def database_locked_no_partial_task {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46901/api/v1/projects/2/tasks; observed HTTP 500; evidence /26 */
        }
        then done;
    }
}
