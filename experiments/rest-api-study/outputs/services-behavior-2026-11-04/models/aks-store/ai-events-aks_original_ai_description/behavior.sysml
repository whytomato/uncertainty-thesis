package ObservedBehavior {
    action def aks_original_ai_description {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:45381/api/ai/generate/description; observed HTTP 200; evidence /0 */
        }
        then done;
    }
}
