package ObservedBehavior {
    action def database_outage_write_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47101/user/projects/create?name=Fault-792e8d9a0907; observed HTTP 500; evidence /27 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47101/user/projects/create?name=Recovered-792e8d9a0907; observed HTTP 200; evidence /30 */
        }
        then done;
    }
}
