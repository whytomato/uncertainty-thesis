package ObservedBehavior {
    action def catalog_real_384_vectors_and_semantic_search {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 201; evidence /2 */
        }
        then action request_3 {
            doc /* POST http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 201; evidence /3 */
        }
        then action request_4 {
            doc /* GET http://localhost:5222/api/catalog/items/withsemanticrelevance/waterproof%20mountain%20jacket?api-version=1.0; observed HTTP 200; evidence /5 */
        }
        then done;
    }
}
