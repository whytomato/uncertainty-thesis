package ObservedBehavior {
    action def shopping_agent_catalog {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45500/api/v1/agent?conversationId=eefc3b45-de69-4d1a-b121-e46256d13b5c&userInput=Please+use+the+products+tool+to+list+the+current+name%2C+price+and+id+of+product+1.+Do+not+place+an+order.; observed HTTP 200; evidence /6 */
        }
        then done;
    }
}
