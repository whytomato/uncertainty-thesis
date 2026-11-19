package ObservedBehavior {
    action def rag_answer_and_persisted_message {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/sessions; observed HTTP 201; evidence /20 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47201/api/v1/knowledge-chat/4d6776c7-aa93-4b31-af55-2f73d97b2d5a; observed HTTP 200; evidence /22 */
        }
        then done;
    }
}
