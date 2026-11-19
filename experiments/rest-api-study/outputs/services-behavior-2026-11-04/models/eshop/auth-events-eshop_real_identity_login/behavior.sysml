package ObservedBehavior {
    action def eshop_real_identity_login {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://localhost:5223/connect/authorize; observed HTTP 302; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://localhost:5223/Account/Login; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* POST http://localhost:5223/Account/Login; observed HTTP 302; evidence /2 */
        }
        then action request_4 {
            doc /* GET http://localhost:5223/connect/authorize/callback; observed HTTP 302; evidence /3 */
        }
        then done;
    }
}
