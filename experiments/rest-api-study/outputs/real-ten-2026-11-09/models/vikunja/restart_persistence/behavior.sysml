package ObservedBehavior {
    action def restart_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:46901/api/v1/tasks/1; observed HTTP 200; evidence /36 */
        }
        then done;
    }
}
