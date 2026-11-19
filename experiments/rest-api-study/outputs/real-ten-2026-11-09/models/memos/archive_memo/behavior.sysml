package ObservedBehavior {
    action def archive_memo {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* PATCH http://127.0.0.1:46902/api/memos/9xP4Xz5DdcDfFBmrMpZcNJ?updateMask=state; observed HTTP 200; evidence /29 */
        }
        then done;
    }
}
