package ObservedBehavior {
    action def deepseek_description_and_product_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45380/api/products; observed HTTP 200; evidence /5 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:45381/api/ai/generate/description; observed HTTP 200; evidence /7 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:45312/; observed HTTP 200; evidence /8 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:45380/api/products; observed HTTP 200; evidence /9 */
        }
        then done;
    }
}
