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
            doc /* GET http://127.0.0.1:45600/api/transfers/c494461d-18bb-4f6d-a188-9d1352565149; observed HTTP 200; evidence /5 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:45600/api/accounts/9cf2511d-e20e-41f7-acbb-2264ff6899e5; observed HTTP 200; evidence /6 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:45600/api/transactions/account/9cf2511d-e20e-41f7-acbb-2264ff6899e5; observed HTTP 200; evidence /7 */
        }
        then action request_9 {
            doc /* GET http://127.0.0.1:45600/api/accounts/f9c5c0cd-886e-4ff1-a8eb-1f2c33e50edd; observed HTTP 200; evidence /8 */
        }
        then action request_10 {
            doc /* GET http://127.0.0.1:45600/api/transactions/account/f9c5c0cd-886e-4ff1-a8eb-1f2c33e50edd; observed HTTP 200; evidence /9 */
        }
        then done;
    }
}
