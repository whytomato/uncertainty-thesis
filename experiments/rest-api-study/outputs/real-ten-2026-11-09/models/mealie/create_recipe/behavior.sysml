package ObservedBehavior {
    action def create_recipe {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/recipes; observed HTTP 201; evidence /7 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46908/api/recipes/coverage-soup; observed HTTP 200; evidence /8 */
        }
        then done;
    }
}
