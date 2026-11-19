package ObservedBehavior {
    action def business_smoke_pass {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:42002/api/fights/randomfighters; observed HTTP 200; evidence /events/19 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:42002/api/fights/randomlocation; observed HTTP 200; evidence /events/20 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:42003/api/heroes/701; observed HTTP 200; evidence /events/21 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:42004/api/villains/2201; observed HTTP 200; evidence /events/23 */
        }
        then action request_5 {
            doc /* POST http://127.0.0.1:42002/api/fights; observed HTTP 200; evidence /events/26 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:42002/api/fights/6aeaf67cfa02f449047ce4ff; observed HTTP 200; evidence /events/27 */
        }
        then action request_7 {
            doc /* POST http://127.0.0.1:42002/api/fights/narrate; observed HTTP 200; evidence /events/32 */
        }
        then done;
    }
}
