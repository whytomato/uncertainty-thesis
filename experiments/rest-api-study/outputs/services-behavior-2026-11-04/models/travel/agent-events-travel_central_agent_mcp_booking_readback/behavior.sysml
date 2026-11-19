package ObservedBehavior {
    action def travel_central_agent_mcp_booking_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:41500/api/v1/agent?userInput=%E8%AF%B7%E4%B8%BA%E6%9C%AC%E5%9C%B0%E6%B5%8B%E8%AF%95%E5%88%9B%E5%BB%BA%E4%B8%80%E5%BC%A0+AA100+%E8%88%AA%E7%8F%AD%E7%9A%84%E8%AE%A2%E5%8D%95%EF%BC%8C%E6%97%A5%E6%9C%9F+2027-07-10%E3%80%82%E4%B9%98%E5%AE%A2+Research+Travel%EF%BC%8C%E7%94%9F%E6%97%A5+1990-01-01%EF%BC%8C%E6%8A%A4%E7%85%A7+TEST-ONLY%EF%BC%8C%E9%82%AE%E7%AE%B1+agent-44c9189b%40example.com%EF%BC%8C%E7%94%B5%E8%AF%9D+0000000000%E3%80%82%E6%88%91%E5%B7%B2%E7%A1%AE%E8%AE%A4%E5%88%9B%E5%BB%BA%EF%BC%8C%E8%AF%B7%E8%B0%83%E7%94%A8%E7%9C%9F%E5%AE%9E%E8%88%AA%E7%8F%AD%E9%A2%84%E8%AE%A2%E5%B7%A5%E5%85%B7%EF%BC%8C%E5%8F%AA%E9%A2%84%E8%AE%A2%E4%B8%80%E6%AC%A1%EF%BC%8C%E5%B9%B6%E8%BF%94%E5%9B%9E%E9%A2%84%E8%AE%A2%E7%BC%96%E5%8F%B7%E3%80%82&conversationId=9a3ecf91-9499-4a5d-b864-8b825d8b5f92; observed HTTP 200; evidence /0 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:41400/api/v1/bookings; observed HTTP 200; evidence /1 */
        }
        then done;
    }
}
