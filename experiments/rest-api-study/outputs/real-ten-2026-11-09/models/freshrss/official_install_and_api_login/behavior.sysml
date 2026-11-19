package ObservedBehavior {
    action def official_install_and_api_login {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:46906/api/greader.php/accounts/ClientLogin; observed HTTP 200; evidence /6 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:46906/api/greader.php/reader/api/0/token; observed HTTP 200; evidence /7 */
        }
        then done;
    }
}
