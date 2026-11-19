package ObservedBehavior {
    action def read_and_bookmark_entry {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PUT http://127.0.0.1:46904/v1/entries; observed HTTP 204; evidence /15 */
        }
        then action request_2 {
            doc /* PUT http://127.0.0.1:46904/v1/entries/1/bookmark; observed HTTP 204; evidence /16 */
        }
        then done;
    }
}
