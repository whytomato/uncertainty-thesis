package ObservedBehavior {
    action def original_service_login {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/token/; observed HTTP 200; evidence /7 */
        }
        then done;
    }
}
