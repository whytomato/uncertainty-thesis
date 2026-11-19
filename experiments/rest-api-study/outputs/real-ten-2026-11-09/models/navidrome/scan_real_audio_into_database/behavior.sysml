package ObservedBehavior {
    action def scan_real_audio_into_database {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46907/rest/startScan.view; observed HTTP 200; evidence /12 */
        }
        then done;
    }
}
