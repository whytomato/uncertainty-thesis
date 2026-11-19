package ObservedBehavior {
    action def villains_crud_135a9feab0 {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:42004/api/villains; observed HTTP 201; evidence /events/8 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:42004/api/villains/5002; observed HTTP 200; evidence /events/9 */
        }
        then action request_3 {
            doc /* PUT http://127.0.0.1:42004/api/villains/5002; observed HTTP 204; evidence /events/10 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:42004/api/villains/5002; observed HTTP 200; evidence /events/11 */
        }
        then action request_5 {
            doc /* PATCH http://127.0.0.1:42004/api/villains/5002; observed HTTP 200; evidence /events/12 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:42004/api/villains/5002; observed HTTP 200; evidence /events/13 */
        }
        then action request_7 {
            doc /* DELETE http://127.0.0.1:42004/api/villains/5002; observed HTTP 204; evidence /events/14 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:42004/api/villains/5002; observed HTTP 404; evidence /events/15 */
        }
        then done;
    }
}
