package ObservedBehavior {
    action def project_database_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:47101/admin/llm/provider?is_creation=true; observed HTTP 200; evidence /6 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47101/admin/llm/default; observed HTTP 200; evidence /7 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:47101/user/projects/create?name=Research-792e8d9a0907; observed HTTP 200; evidence /9 */
        }
        then done;
    }
}
