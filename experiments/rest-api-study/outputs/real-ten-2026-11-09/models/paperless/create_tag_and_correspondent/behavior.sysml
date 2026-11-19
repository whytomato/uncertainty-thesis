package ObservedBehavior {
    action def create_tag_and_correspondent {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46909/api/tags/; observed HTTP 201; evidence /11 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46909/api/correspondents/; observed HTTP 201; evidence /12 */
        }
        then done;
    }
}
