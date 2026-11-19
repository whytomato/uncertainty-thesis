package ObservedBehavior {
    action def create_space_membership {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46902/api/spaces; observed HTTP 200; evidence /7 */
        }
        then done;
    }
}
