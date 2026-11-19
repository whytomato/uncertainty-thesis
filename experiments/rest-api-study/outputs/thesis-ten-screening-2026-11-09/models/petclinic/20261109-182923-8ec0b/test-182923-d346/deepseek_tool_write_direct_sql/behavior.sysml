package ObservedBehavior {
    action def deepseek_tool_write_direct_sql {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:28084/chatclient; observed HTTP 200; evidence /1 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:28080/api/customer/owners/11; observed HTTP 200; evidence /3 */
        }
        then done;
    }
}
