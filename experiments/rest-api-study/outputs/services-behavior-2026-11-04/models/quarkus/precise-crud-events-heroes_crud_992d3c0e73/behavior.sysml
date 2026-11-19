package ObservedBehavior {
    action def heroes_crud_992d3c0e73 {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:42003/api/heroes; observed HTTP 201; evidence /events/0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:42003/api/heroes/5051; observed HTTP 200; evidence /events/1 */
        }
        then action request_3 {
            doc /* PUT http://127.0.0.1:42003/api/heroes/5051; observed HTTP 204; evidence /events/2 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:42003/api/heroes/5051; observed HTTP 200; evidence /events/3 */
        }
        then action request_5 {
            doc /* PATCH http://127.0.0.1:42003/api/heroes/5051; observed HTTP 200; evidence /events/4 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:42003/api/heroes/5051; observed HTTP 200; evidence /events/5 */
        }
        then action request_7 {
            doc /* DELETE http://127.0.0.1:42003/api/heroes/5051; observed HTTP 204; evidence /events/6 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:42003/api/heroes/5051; observed HTTP 404; evidence /events/7 */
        }
        then done;
    }
}
