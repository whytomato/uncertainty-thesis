package ObservedBehavior {
    action def petclinic_visible_visits_snapshot {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:41082/owners; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:41083/pets/visits?petId=1%2C2%2C3%2C4%2C5%2C6%2C7%2C8%2C9%2C10%2C11%2C12%2C13%2C14; observed HTTP 200; evidence /1 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:41083/pets/visits?petId=1%2C2%2C3%2C4%2C5%2C6%2C7%2C8%2C9%2C10%2C11%2C12%2C13%2C14; observed HTTP 200; evidence /2 */
        }
        then done;
    }
}
