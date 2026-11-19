package ObservedBehavior {
    action def ai_outage_visible_recovery_orders_unchanged {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45381/api/ai/generate/description; observed HTTP 500; evidence /28 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:45381/api/ai/generate/description; observed HTTP 200; evidence /30 */
        }
        then done;
    }
}
