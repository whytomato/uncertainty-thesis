package ObservedBehavior {
    action def shopping_rest_order_cancel {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45420/api/v1/products; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:45430/api/v1/orders; observed HTTP 201; evidence /1 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45430/api/v1/orders/f5fbad5e-ce92-4931-b14e-7eb169c55614; observed HTTP 200; evidence /2 */
        }
        then action request_4 {
            doc /* DELETE http://127.0.0.1:45430/api/v1/orders/f5fbad5e-ce92-4931-b14e-7eb169c55614; observed HTTP 200; evidence /3 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:45430/api/v1/orders/f5fbad5e-ce92-4931-b14e-7eb169c55614; observed HTTP 200; evidence /4 */
        }
        then done;
    }
}
