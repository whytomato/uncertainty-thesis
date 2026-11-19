package ObservedBehavior {
    action def plan_recipe_for_dinner {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/households/mealplans; observed HTTP 201; evidence /12 */
        }
        then done;
    }
}
