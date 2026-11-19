package ObservedBehavior {
    action def embedding_outage_retains_error_record {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45701/documents/upload; observed HTTP 500; evidence /15 */
        }
        then done;
    }
}
