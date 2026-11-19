package ObservedBehavior {
    action def broker_outage_no_document_commit {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/documents/post_document/; observed HTTP 500; evidence /39 */
        }
        then done;
    }
}
