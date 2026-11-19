package ObservedBehavior {
    action def document_real_embedding_and_index {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47101/user/projects/file/upload; observed HTTP 200; evidence /13 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:47101/user/projects/files/1; observed HTTP 200; evidence /14 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47101/user/projects/files/1; observed HTTP 200; evidence /15 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:47101/user/projects/files/1; observed HTTP 200; evidence /16 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:47101/user/projects/files/1; observed HTTP 200; evidence /17 */
        }
        then done;
    }
}
