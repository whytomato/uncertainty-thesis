package ObservedBehavior {
    action def question_thread_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /17 */
        }
        then done;
    }
}
