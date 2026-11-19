package ObservedBehavior {
    action def travel_flights_create_update_cancel {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:41400/api/v1/flights; observed HTTP 200; evidence /17 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:41400/api/v1/bookings; observed HTTP 201; evidence /18 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:41400/api/v1/bookings/BE6288BA; observed HTTP 200; evidence /19 */
        }
        then action request_4 {
            doc /* PUT http://127.0.0.1:41400/api/v1/bookings/BE6288BA; observed HTTP 200; evidence /20 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:41400/api/v1/bookings/BE6288BA; observed HTTP 200; evidence /21 */
        }
        then action request_6 {
            doc /* DELETE http://127.0.0.1:41400/api/v1/bookings/BE6288BA; observed HTTP 200; evidence /22 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:41400/api/v1/bookings/BE6288BA; observed HTTP 200; evidence /23 */
        }
        then done;
    }
}
