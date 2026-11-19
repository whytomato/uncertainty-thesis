package ObservedBehavior {
    action def smartfix_real_models_rag_ticket_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45700/ask; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45706/tickets/TKT-1001; observed HTTP 200; evidence /1 */
        }
        then done;
    }
}
