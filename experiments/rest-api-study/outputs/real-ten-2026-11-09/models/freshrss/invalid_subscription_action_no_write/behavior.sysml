package ObservedBehavior {
    action def invalid_subscription_action_no_write {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46906/api/greader.php/reader/api/0/subscription/edit; observed HTTP 400; evidence /24 */
        }
        then done;
    }
}
