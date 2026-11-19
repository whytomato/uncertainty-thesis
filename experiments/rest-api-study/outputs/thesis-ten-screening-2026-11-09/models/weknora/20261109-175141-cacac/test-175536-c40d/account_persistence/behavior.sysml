package ObservedBehavior {
    action def account_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/auth/register; observed HTTP 201; evidence /1 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47201/api/v1/auth/login; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
