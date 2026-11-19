package ObservedBehavior {
    action def register_and_login {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46901/api/v1/register; observed HTTP 200; evidence /5 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46901/api/v1/login; observed HTTP 200; evidence /6 */
        }
        then done;
    }
}
