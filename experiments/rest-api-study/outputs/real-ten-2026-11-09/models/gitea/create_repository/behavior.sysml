package ObservedBehavior {
    action def create_repository {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46800/api/v1/user/repos; observed HTTP 201; evidence /3 */
        }
        then done;
    }
}
