package ObservedBehavior {
    action def upload_queue_extract_and_persist_document {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/documents/post_document/; observed HTTP 200; evidence /16 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=a0ee1b14-e391-4305-9ae7-89ad86988734; observed HTTP 200; evidence /17 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=a0ee1b14-e391-4305-9ae7-89ad86988734; observed HTTP 200; evidence /18 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=a0ee1b14-e391-4305-9ae7-89ad86988734; observed HTTP 200; evidence /19 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=a0ee1b14-e391-4305-9ae7-89ad86988734; observed HTTP 200; evidence /20 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:46909/api/documents/1/; observed HTTP 200; evidence /22 */
        }
        then done;
    }
}
