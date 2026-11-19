package ObservedBehavior {
    action def shopping_agent_order_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45420/api/v1/products/1; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45500/api/v1/agent?conversationId=a79bf91d-7ec8-4406-b034-e267226cef81&userInput=Please+call+createOrder+exactly+once+with+this+data%2C+then+return+its+orderId%3A+%7B%22customerName%22%3A+%22Research+Agent%22%2C+%22customerEmail%22%3A+%22agent-8c5e424b%40example.com%22%2C+%22items%22%3A+%5B%7B%22productId%22%3A+1%2C+%22productName%22%3A+%22Wireless+Gaming+Mouse%22%2C+%22quantity%22%3A+1%2C+%22unitPrice%22%3A+59.99%7D%5D%7D; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45430/api/v1/orders; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
