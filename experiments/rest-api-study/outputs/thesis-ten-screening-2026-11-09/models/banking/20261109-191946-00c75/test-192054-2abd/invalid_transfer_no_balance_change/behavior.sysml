package ObservedBehavior {
    action def invalid_transfer_no_balance_change {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45600/api/transfers; observed HTTP 400; evidence /10 */
        }
        then done;
    }
}
