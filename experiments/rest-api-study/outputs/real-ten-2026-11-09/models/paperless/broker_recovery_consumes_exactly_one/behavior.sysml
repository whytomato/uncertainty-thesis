package ObservedBehavior {
    action def broker_recovery_consumes_exactly_one {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/documents/post_document/; observed HTTP 200; evidence /44 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /45 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /46 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /47 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /48 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /49 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /50 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /51 */
        }
        then action request_9 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /52 */
        }
        then action request_10 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /53 */
        }
        then action request_11 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /54 */
        }
        then action request_12 {
            doc /* GET http://127.0.0.1:46909/api/tasks/?task_id=6ffd9e60-6488-49e3-87d4-323704984fac; observed HTTP 200; evidence /55 */
        }
        then done;
    }
}
