package ObservedBehavior {
    action def comment_and_relation {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46902/api/memos/9xP4Xz5DdcDfFBmrMpZcNJ/comments; observed HTTP 200; evidence /13 */
        }
        then done;
    }
}
