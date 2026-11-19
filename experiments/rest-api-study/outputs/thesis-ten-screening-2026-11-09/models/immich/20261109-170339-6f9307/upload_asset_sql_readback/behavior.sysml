package ObservedBehavior {
    action def upload_asset_sql_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47001/api/auth/admin-sign-up; observed HTTP 201; evidence /10 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47001/api/auth/login; observed HTTP 201; evidence /11 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47001/api/users/me; observed HTTP 200; evidence /12 */
        }
        then action request_4 {
            doc /* POST http://127.0.0.1:47001/api/assets; observed HTTP 201; evidence /15 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:47001/api/assets/0aad5211-8084-4db6-9add-dab384e3f4d1; observed HTTP 200; evidence /16 */
        }
        then done;
    }
}
