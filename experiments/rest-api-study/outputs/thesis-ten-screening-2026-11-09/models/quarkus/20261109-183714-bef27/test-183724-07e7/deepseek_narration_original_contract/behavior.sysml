package ObservedBehavior {
    action def deepseek_narration_original_contract {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:42002/api/fights/narrate; observed HTTP 200; evidence /21 */
        }
        then done;
    }
}
