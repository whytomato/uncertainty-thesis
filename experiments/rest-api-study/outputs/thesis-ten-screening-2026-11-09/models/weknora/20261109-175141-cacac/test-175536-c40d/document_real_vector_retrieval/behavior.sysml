package ObservedBehavior {
    action def document_real_vector_retrieval {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/knowledge-bases/80c82224-e912-4a6c-bcf3-9da59d60830a/knowledge/file; observed HTTP 200; evidence /12 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/8d4b2e16-b54f-4bc8-9f53-072ab2e9e6a2; observed HTTP 200; evidence /13 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/8d4b2e16-b54f-4bc8-9f53-072ab2e9e6a2; observed HTTP 200; evidence /14 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/8d4b2e16-b54f-4bc8-9f53-072ab2e9e6a2; observed HTTP 200; evidence /15 */
        }
        then action request_5 {
            doc /* POST http://127.0.0.1:47201/api/v1/knowledge-search; observed HTTP 200; evidence /18 */
        }
        then done;
    }
}
