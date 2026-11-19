package ObservedBehavior {
    action def duplicate_document_async_failure_no_duplicate {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/documents/post_document/; observed HTTP 200; evidence /26 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=5a0275bb-3946-4143-b92f-422198e587d9; observed HTTP 200; evidence /27 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=5a0275bb-3946-4143-b92f-422198e587d9; observed HTTP 200; evidence /28 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=5a0275bb-3946-4143-b92f-422198e587d9; observed HTTP 200; evidence /29 */
        }
        then done;
    }
}
