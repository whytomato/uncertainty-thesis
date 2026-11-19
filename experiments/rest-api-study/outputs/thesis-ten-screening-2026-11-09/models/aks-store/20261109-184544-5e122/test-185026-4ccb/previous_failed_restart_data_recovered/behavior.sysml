package ObservedBehavior {
    action def previous_failed_restart_data_recovered {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45309/order/57309; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
