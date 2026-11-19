package ObservedBehavior {
    action def agent_downstream_failure_no_write_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47410/prompt; observed HTTP 200; evidence /12 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47410/prompt; observed HTTP 200; evidence /15 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45200/api/cart?sessionId=agent-115c4bbc71d6480ba72804f4f0298ce2&currencyCode=USD; observed HTTP 200; evidence /16 */
        }
        then done;
    }
}
