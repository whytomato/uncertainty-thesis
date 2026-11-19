package ObservedBehavior {
    action def rag_answer_and_persisted_message {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47101/chat/create-chat-session; observed HTTP 200; evidence /21 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47101/chat/send-chat-message; observed HTTP 200; evidence /23 */
        }
        then done;
    }
}
