package ObservedBehavior {
    action def invalid_tag_no_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PATCH http://127.0.0.1:46909/api/documents/1/; observed HTTP 400; evidence /34 */
        }
        then done;
    }
}
