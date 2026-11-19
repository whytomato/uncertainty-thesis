package ObservedBehavior {
    action def eshop_identity_and_grpc_basket {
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
        then action request_5 {
            doc /* GET http://localhost:5223/connect/authorize; observed HTTP 302; evidence /4 */
        }
        then action request_6 {
            doc /* GET http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /5 */
        }
        then done;
    }
}
