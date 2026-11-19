package ObservedBehavior {
    action def database_lock_no_partial_recipe {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/recipes; observed HTTP 500; evidence /32 */
        }
        then done;
    }
}
