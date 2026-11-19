package ObservedBehavior {
    action def restart_direct_sql_hashes_unchanged {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/auth/login; observed HTTP 200; evidence /1 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/8d4b2e16-b54f-4bc8-9f53-072ab2e9e6a2; observed HTTP 200; evidence /7 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /8 */
        }
        then done;
    }
}
