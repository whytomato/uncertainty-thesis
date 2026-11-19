package ObservedBehavior {
    action def real_text_to_sql_and_execution {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /7 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /8 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /9 */
        }
        then action request_4 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /10 */
        }
        then action request_5 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /11 */
        }
        then action request_6 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /12 */
        }
        then action request_7 {
            doc /* POST http://127.0.0.1:47302/api/graphql; observed HTTP 200; evidence /13 */
        }
        then done;
    }
}
