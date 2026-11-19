package ObservedBehavior {
    action def space_visibility_requires_space {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46902/api/memos; observed HTTP 400; evidence /16 */
        }
        then done;
    }
}
