package ObservedBehavior {
    action def create_project {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46901/api/v1/projects; observed HTTP 201; evidence /9 */
        }
        then done;
    }
}
