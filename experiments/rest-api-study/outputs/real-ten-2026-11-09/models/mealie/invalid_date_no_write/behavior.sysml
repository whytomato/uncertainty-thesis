package ObservedBehavior {
    action def invalid_date_no_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/households/mealplans; observed HTTP 422; evidence /25 */
        }
        then done;
    }
}
