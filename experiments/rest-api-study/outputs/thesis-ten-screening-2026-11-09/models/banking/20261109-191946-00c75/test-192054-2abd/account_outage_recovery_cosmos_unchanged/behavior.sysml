package ObservedBehavior {
    action def account_outage_recovery_cosmos_unchanged {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45600/api/accounts/2241499c-8aef-48b5-bb1b-0a441dd4b680; observed HTTP 502; evidence /15 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45600/api/accounts/2241499c-8aef-48b5-bb1b-0a441dd4b680; observed HTTP 502; evidence /17 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:45600/api/accounts/2241499c-8aef-48b5-bb1b-0a441dd4b680; observed HTTP 200; evidence /18 */
        }
        then done;
    }
}
