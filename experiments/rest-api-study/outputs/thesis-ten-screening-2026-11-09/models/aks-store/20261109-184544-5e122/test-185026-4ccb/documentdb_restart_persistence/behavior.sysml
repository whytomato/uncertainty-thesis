package ObservedBehavior {
    action def documentdb_restart_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45309/order/57517; observed HTTP 200; evidence /36 */
        }
        then done;
    }
}
