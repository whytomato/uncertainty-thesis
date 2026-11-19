package ObservedBehavior {
    action def restart_preserves_knowledge_and_session {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:47201/api/v1/sessions/4d6776c7-aa93-4b31-af55-2f73d97b2d5a; observed HTTP 200; evidence /33 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47201/api/v1/knowledge-search; observed HTTP 200; evidence /34 */
        }
        then done;
    }
}
