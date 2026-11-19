package ObservedBehavior {
    action def otel_strict_same_trace_readback {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:45266/jaeger/ui/api/v3/traces?query.service_name=frontend&query.start_time_min=2026-11-04T06%3A44%3A11.967288%2B00%3A00&query.start_time_max=2026-11-04T10%3A44%3A11.967572%2B00%3A00&query.search_depth=200; observed HTTP 200; evidence /0 */
        }
        then done;
    }
}
