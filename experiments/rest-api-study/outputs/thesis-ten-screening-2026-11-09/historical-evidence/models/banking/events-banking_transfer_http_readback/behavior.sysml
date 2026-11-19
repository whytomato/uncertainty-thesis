package ObservedBehavior {
    action def banking_transfer_http_readback {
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
            doc /* POST http://127.0.0.1:45600/api/transfers; observed HTTP 201; evidence /4 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:45600/api/transfers/bc95079c-5836-4c8d-8fdc-6852be2bca71; observed HTTP 200; evidence /5 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:45600/api/accounts/d0f549f4-ed7d-429a-9b33-7819454b5f96; observed HTTP 200; evidence /6 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:45600/api/transactions/account/d0f549f4-ed7d-429a-9b33-7819454b5f96; observed HTTP 200; evidence /7 */
        }
        then action request_9 {
            doc /* GET http://127.0.0.1:45600/api/accounts/b24cafd6-fdb3-4113-865f-c85d1c4e7df0; observed HTTP 200; evidence /8 */
        }
        then action request_10 {
            doc /* GET http://127.0.0.1:45600/api/transactions/account/b24cafd6-fdb3-4113-865f-c85d1c4e7df0; observed HTTP 200; evidence /9 */
        }
        then done;
    }
}
