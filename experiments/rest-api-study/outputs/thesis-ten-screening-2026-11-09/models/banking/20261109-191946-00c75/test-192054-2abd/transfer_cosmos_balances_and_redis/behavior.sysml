package ObservedBehavior {
    action def transfer_cosmos_balances_and_redis {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45600/api/auth/register; observed HTTP 201; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:45600/api/auth/login; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:45600/api/accounts; observed HTTP 200; evidence /2 */
        }
        then action request_4 {
            doc /* POST http://127.0.0.1:45600/api/accounts; observed HTTP 200; evidence /3 */
        }
        then action request_5 {
            doc /* POST http://127.0.0.1:45600/api/transfers; observed HTTP 201; evidence /5 */
        }
        then done;
    }
}
