package ObservedBehavior {
    action def agent_cart_read_matches_database {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47410/prompt; observed HTTP 200; evidence /7 */
        }
        then done;
    }
}
