package ObservedBehavior {
    action def delete_bookmark_clears_associations {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* DELETE http://127.0.0.1:46903/api/bookmarks/1/; observed HTTP 204; evidence /33 */
        }
        then done;
    }
}
