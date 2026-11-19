package ObservedBehavior {
    action def customers_restart_direct_sql_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:28081/owners/11; observed HTTP 200; evidence /16 */
        }
        then done;
    }
}
