package ObservedBehavior {
    action def knowledge_base_database_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/models; observed HTTP 201; evidence /5 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47201/api/v1/models; observed HTTP 201; evidence /6 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:47201/api/v1/knowledge-bases; observed HTTP 201; evidence /8 */
        }
        then done;
    }
}
