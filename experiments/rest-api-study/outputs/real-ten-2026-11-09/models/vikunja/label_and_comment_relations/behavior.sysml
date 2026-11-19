package ObservedBehavior {
    action def label_and_comment_relations {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46901/api/v1/labels; observed HTTP 201; evidence /15 */
        }
        then action request_2 {
            doc /* PUT http://127.0.0.1:46901/api/v1/tasks/1/labels; observed HTTP 201; evidence /16 */
        }
        then action request_3 {
            doc /* PUT http://127.0.0.1:46901/api/v1/tasks/1/comments; observed HTTP 201; evidence /17 */
        }
        then done;
    }
}
