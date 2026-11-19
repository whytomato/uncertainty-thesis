package ObservedBehavior {
    action def provider_failure_is_not_default_success {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47101/auth/login; observed HTTP 204; evidence /1 */
        }
        then action request_2 {
            doc /* PUT http://127.0.0.1:47101/admin/llm/provider?is_creation=true; observed HTTP 200; evidence /2 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:47101/chat/create-chat-session; observed HTTP 200; evidence /3 */
        }
        then action request_4 {
            doc /* POST http://127.0.0.1:47101/chat/send-chat-message; observed HTTP 200; evidence /6 */
        }
        then done;
    }
}
