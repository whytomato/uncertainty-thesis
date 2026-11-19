package ObservedBehavior {
    action def database_failure_no_phantom_album_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47001/api/albums; observed HTTP 500; evidence /54 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:47001/api/albums/87392bd2-55b4-482c-9dd0-f77a51307f2a; observed HTTP 500; evidence /56 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47001/api/albums/87392bd2-55b4-482c-9dd0-f77a51307f2a; observed HTTP 200; evidence /57 */
        }
        then done;
    }
}
