package ObservedBehavior {
    action def travel_hotels_create_update_cancel {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:41300/api/v1/hotels; observed HTTP 200; evidence /8 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:41300/api/v1/hotels/HTL-JFK-001/rooms; observed HTTP 200; evidence /9 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:41300/api/v1/bookings; observed HTTP 201; evidence /10 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:41300/api/v1/bookings/40B40C1D; observed HTTP 200; evidence /11 */
        }
        then action request_5 {
            doc /* PUT http://127.0.0.1:41300/api/v1/bookings/40B40C1D; observed HTTP 200; evidence /12 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:41300/api/v1/bookings/40B40C1D; observed HTTP 200; evidence /13 */
        }
        then action request_7 {
            doc /* DELETE http://127.0.0.1:41300/api/v1/bookings/40B40C1D; observed HTTP 200; evidence /14 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:41300/api/v1/bookings/40B40C1D; observed HTTP 200; evidence /15 */
        }
        then done;
    }
}
