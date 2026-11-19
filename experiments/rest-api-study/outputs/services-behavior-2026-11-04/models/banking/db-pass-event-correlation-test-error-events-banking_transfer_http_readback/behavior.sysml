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
            doc /* GET http://127.0.0.1:45600/api/transfers/2d225ea2-0bbb-4de1-9eed-14f43a154410; observed HTTP 200; evidence /5 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:45600/api/accounts/4e5590eb-82c0-4917-95d5-6ef8680494c0; observed HTTP 200; evidence /6 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:45600/api/transactions/account/4e5590eb-82c0-4917-95d5-6ef8680494c0; observed HTTP 200; evidence /7 */
        }
        then action request_9 {
            doc /* GET http://127.0.0.1:45600/api/accounts/39c98d22-2347-495f-9306-789a79a49e0b; observed HTTP 200; evidence /8 */
        }
        then action request_10 {
            doc /* GET http://127.0.0.1:45600/api/transactions/account/39c98d22-2347-495f-9306-789a79a49e0b; observed HTTP 200; evidence /9 */
        }
        then done;
    }
}
