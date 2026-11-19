package ObservedBehavior {
    action def get_cart_contract_same_data_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47410/prompt; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
