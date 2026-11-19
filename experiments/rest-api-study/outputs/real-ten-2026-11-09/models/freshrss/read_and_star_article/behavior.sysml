package ObservedBehavior {
    action def read_and_star_article {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46906/api/greader.php/reader/api/0/edit-tag; observed HTTP 200; evidence /19 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46906/api/greader.php/reader/api/0/edit-tag; observed HTTP 200; evidence /20 */
        }
        then done;
    }
}
