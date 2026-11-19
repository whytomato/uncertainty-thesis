package ObservedBehavior {
    action def provider_recovery_citation_and_message {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47101/chat/send-chat-message; observed HTTP 200; evidence /10 */
        }
        then done;
    }
}
