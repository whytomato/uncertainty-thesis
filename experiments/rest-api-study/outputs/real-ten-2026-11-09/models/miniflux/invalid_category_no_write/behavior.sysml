package ObservedBehavior {
    action def invalid_category_no_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46904/v1/categories; observed HTTP 400; evidence /19 */
        }
        then done;
    }
}
