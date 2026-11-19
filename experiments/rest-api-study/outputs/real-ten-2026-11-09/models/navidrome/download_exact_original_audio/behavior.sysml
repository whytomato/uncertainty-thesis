package ObservedBehavior {
    action def download_exact_original_audio {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/rest/download.view; observed HTTP 200; evidence /25 */
        }
        then done;
    }
}
