package ObservedBehavior {
    action def embedding_restored_new_document {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45701/documents/upload; observed HTTP 200; evidence /19 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45701/documents/8e29f7a4-5d9a-4534-978a-1e9c1c572e5b; observed HTTP 200; evidence /21 */
        }
        then done;
    }
}
