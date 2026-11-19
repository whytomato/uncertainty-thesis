package ObservedBehavior {
    action def real_ml_vector_and_semantic_search {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:47001/api/queues/smartSearch; observed HTTP 200; evidence /33 */
        }
        then action request_2 {
            doc /* PUT http://127.0.0.1:47001/api/jobs/smartSearch; observed HTTP 200; evidence /35 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:47001/api/search/smart; observed HTTP 200; evidence /51 */
        }
        then done;
    }
}
