package ObservedBehavior {
    action def database_reconnect_and_retry {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46904/v1/categories; observed HTTP 201; evidence /33 */
        }
        then done;
    }
}
