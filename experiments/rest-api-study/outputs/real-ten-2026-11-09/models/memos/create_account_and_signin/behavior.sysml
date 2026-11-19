package ObservedBehavior {
    action def create_account_and_signin {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46902/api/users; observed HTTP 200; evidence /3 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:46902/api/auth/signin; observed HTTP 200; evidence /4 */
        }
        then done;
    }
}
