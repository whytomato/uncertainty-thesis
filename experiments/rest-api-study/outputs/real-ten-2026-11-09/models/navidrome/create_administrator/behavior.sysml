package ObservedBehavior {
    action def create_administrator {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/auth/createAdmin; observed HTTP 200; evidence /5 */
        }
        then done;
    }
}
