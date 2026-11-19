package ObservedBehavior {
    action def bootstrap_login {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/auth/token; observed HTTP 200; evidence /3 */
        }
        then done;
    }
}
