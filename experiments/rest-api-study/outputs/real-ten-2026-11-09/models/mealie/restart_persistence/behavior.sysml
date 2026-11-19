package ObservedBehavior {
    action def restart_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:46908/api/households/shopping/items/f77a1303-40ce-43eb-bedb-dcb36e723511; observed HTTP 200; evidence /41 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46908/api/recipes/coverage-soup; observed HTTP 200; evidence /42 */
        }
        then done;
    }
}
