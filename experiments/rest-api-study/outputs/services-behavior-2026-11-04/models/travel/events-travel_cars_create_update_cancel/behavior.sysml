package ObservedBehavior {
    action def travel_cars_create_update_cancel {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:41200/api/v1/cars; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:41200/api/v1/bookings; observed HTTP 201; evidence /1 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:41200/api/v1/bookings/FBEAA332; observed HTTP 200; evidence /2 */
        }
        then action request_4 {
            doc /* PUT http://127.0.0.1:41200/api/v1/bookings/FBEAA332; observed HTTP 200; evidence /3 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:41200/api/v1/bookings/FBEAA332; observed HTTP 200; evidence /4 */
        }
        then action request_6 {
            doc /* DELETE http://127.0.0.1:41200/api/v1/bookings/FBEAA332; observed HTTP 200; evidence /5 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:41200/api/v1/bookings/FBEAA332; observed HTTP 200; evidence /6 */
        }
        then done;
    }
}
