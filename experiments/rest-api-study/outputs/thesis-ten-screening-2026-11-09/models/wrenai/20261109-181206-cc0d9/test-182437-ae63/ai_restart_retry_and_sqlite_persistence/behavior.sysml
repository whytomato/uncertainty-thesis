package ObservedBehavior {
    action def ai_restart_retry_and_sqlite_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:47301/v1/asks/da8870df-7501-4144-8101-44fe94b2ca93/result; observed HTTP 200; evidence /28 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /30 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /31 */
        }
        then action request_4 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /32 */
        }
        then action request_5 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /33 */
        }
        then action request_6 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /34 */
        }
        then action request_7 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /35 */
        }
        then action request_8 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /36 */
        }
        then done;
    }
}
