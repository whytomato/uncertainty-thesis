package ObservedBehavior {
    action def eshop_original_mobile_bff_catalog {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://localhost:55303/catalog-api/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /1 */
        }
        then done;
    }
}
