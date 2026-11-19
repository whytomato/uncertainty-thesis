package ObservedBehavior {
    action def check_grocery_item {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46908/api/households/shopping/items/f77a1303-40ce-43eb-bedb-dcb36e723511; observed HTTP 200; evidence /21 */
        }
        then done;
    }
}
