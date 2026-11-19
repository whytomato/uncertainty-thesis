package ObservedBehavior {
    action def restart_preserves_project_and_chat {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:47101/user/projects; observed HTTP 200; evidence /34 */
        }
        then done;
    }
}
