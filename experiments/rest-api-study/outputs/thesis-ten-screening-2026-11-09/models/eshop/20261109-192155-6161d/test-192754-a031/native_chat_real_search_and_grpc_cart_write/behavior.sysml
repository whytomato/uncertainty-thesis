package ObservedBehavior {
    action def native_chat_real_search_and_grpc_cart_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://localhost:5222/api/catalog/items/withsemanticrelevance?text=waterproof+mountain+jacket&pageIndex=0&pageSize=8&api-version=2.0; observed HTTP 200; evidence /9 */
        }
        then action request_2 {
            doc /* GET http://localhost:5222/api/catalog/items/99?api-version=2.0; observed HTTP 200; evidence /10 */
        }
        then action request_3 {
            doc /* GET http://localhost:5222/api/catalog/items/by?ids=99&api-version=2.0; observed HTTP 200; evidence /11 */
        }
        then done;
    }
}
