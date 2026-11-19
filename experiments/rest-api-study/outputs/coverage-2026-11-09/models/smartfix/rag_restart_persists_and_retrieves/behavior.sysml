package ObservedBehavior {
    action def rag_restart_persists_and_retrieves {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45701/rag/retrieve; observed HTTP 200; evidence /24 */
        }
        then done;
    }
}
