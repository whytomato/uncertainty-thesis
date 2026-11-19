package ObservedBehavior {
    action def mobile_yarp_catalog_same_data {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://localhost:5222/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /1 */
        }
        then action request_2 {
            doc /* GET http://localhost:63299/catalog-api/api/catalog/items?api-version=1.0; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
