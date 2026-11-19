package ObservedBehavior {
    action def nonexistent_playlist_rejected {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/rest/updatePlaylist.view; observed HTTP 200; evidence /29 */
        }
        then done;
    }
}
