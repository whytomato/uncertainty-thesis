package ObservedBehavior {
    action def star_song {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/rest/star.view; observed HTTP 200; evidence /21 */
        }
        then done;
    }
}
