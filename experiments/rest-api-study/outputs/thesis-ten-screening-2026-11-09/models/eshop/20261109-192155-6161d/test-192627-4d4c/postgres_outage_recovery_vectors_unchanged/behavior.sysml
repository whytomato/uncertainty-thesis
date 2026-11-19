package ObservedBehavior {
    action def postgres_outage_recovery_vectors_unchanged {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 500; evidence /9 */
        }
        then action request_2 {
            doc /* GET http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /11 */
        }
        then done;
    }
}
