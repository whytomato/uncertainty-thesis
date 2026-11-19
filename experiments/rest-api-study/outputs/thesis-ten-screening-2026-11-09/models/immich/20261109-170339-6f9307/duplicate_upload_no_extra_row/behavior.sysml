package ObservedBehavior {
    action def duplicate_upload_no_extra_row {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47001/api/assets; observed HTTP 200; evidence /20 */
        }
        then done;
    }
}
