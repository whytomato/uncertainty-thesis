package ObservedBehavior {
    action def restart_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/rest/getPlaylist.view; observed HTTP 200; evidence /45 */
        }
        then done;
    }
}
