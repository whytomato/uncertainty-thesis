package ObservedBehavior {
    action def account_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47101/auth/register; observed HTTP 201; evidence /1 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47101/auth/login; observed HTTP 204; evidence /2 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47101/me; observed HTTP 200; evidence /3 */
        }
        then done;
    }
}
