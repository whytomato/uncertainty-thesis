package ObservedBehavior {
    action def restart_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:46909/api/documents/1/; observed HTTP 200; evidence /69 */
        }
        then done;
    }
}
