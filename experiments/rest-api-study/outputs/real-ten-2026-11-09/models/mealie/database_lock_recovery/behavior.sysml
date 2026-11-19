package ObservedBehavior {
    action def database_lock_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/recipes; observed HTTP 201; evidence /37 */
        }
        then done;
    }
}
