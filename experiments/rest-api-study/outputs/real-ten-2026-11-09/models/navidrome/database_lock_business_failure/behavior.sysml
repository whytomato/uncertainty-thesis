package ObservedBehavior {
    action def database_lock_business_failure {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/rest/createPlaylist.view; observed HTTP 200; evidence /36 */
        }
        then done;
    }
}
