package ObservedBehavior {
    action def agent_tool_cart_write_valkey {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45200/api/products?currencyCode=USD; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47410/prompt; observed HTTP 200; evidence /2 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45200/api/cart?sessionId=agent-115c4bbc71d6480ba72804f4f0298ce2&currencyCode=USD; observed HTTP 200; evidence /3 */
        }
        then done;
    }
}
