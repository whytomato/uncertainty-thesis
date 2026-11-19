package ObservedBehavior {
    action def observed_timeout_late_commit_without_retry {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47410/prompt; observed HTTP 200; evidence /12 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45200/api/cart?sessionId=agent-bd1571872ea9406aaf27ba0a85d5d9ab&currencyCode=USD; observed HTTP 200; evidence /15 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45200/api/cart?sessionId=agent-bd1571872ea9406aaf27ba0a85d5d9ab&currencyCode=USD; observed HTTP 200; evidence /16 */
        }
        then done;
    }
}
