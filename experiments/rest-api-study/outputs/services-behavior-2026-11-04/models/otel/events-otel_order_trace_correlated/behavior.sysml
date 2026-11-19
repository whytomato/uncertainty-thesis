package ObservedBehavior {
    action def otel_order_trace_correlated {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45266/jaeger/ui/api/v3/traces?query.service_name=frontend&query.start_time_min=2026-11-04T09%3A42%3A40.135185%2B00%3A00&query.start_time_max=2026-11-04T10%3A44%3A40.135655%2B00%3A00&query.search_depth=100; observed HTTP 200; evidence /11 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:45266/jaeger/ui/api/v3/traces?query.service_name=frontend&query.start_time_min=2026-11-04T09%3A42%3A40.135185%2B00%3A00&query.start_time_max=2026-11-04T10%3A44%3A40.135655%2B00%3A00&query.search_depth=100; observed HTTP 200; evidence /12 */
        }
        then done;
    }
}
