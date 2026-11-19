package ObservedBehavior {
    action def delete_memo_comment_subtree {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* DELETE http://127.0.0.1:46902/api/memos/9xP4Xz5DdcDfFBmrMpZcNJ; observed HTTP 200; evidence /35 */
        }
        then done;
    }
}
