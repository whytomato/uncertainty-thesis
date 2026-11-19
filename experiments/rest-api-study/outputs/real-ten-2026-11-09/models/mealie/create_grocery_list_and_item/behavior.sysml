package ObservedBehavior {
    action def create_grocery_list_and_item {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46908/api/households/shopping/lists; observed HTTP 201; evidence /16 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46908/api/households/shopping/items; observed HTTP 201; evidence /17 */
        }
        then done;
    }
}
