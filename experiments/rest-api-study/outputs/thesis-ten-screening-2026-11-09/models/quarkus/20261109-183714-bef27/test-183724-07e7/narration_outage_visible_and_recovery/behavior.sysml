package ObservedBehavior {
    action def narration_outage_visible_and_recovery {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:42002/api/fights/narrate; observed HTTP 500; evidence /26 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:42002/api/fights/narrate; observed HTTP 200; evidence /29 */
        }
        then done;
    }
}
