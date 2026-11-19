package ObservedBehavior {
    action def smartfix_real_manual_embedding_retrieval {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45701/documents/upload; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45701/documents; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:45701/rag/retrieve; observed HTTP 200; evidence /3 */
        }
        then done;
    }
}
