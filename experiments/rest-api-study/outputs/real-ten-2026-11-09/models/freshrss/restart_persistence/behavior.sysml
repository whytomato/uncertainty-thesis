package ObservedBehavior {
    action def restart_persistence {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:46906/api/greader.php/reader/api/0/subscription/list?output=json; observed HTTP 200; evidence /40 */
        }
        then done;
    }
}
