package ObservedBehavior {
    action def original_file_integrity {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:47001/api/assets/0aad5211-8084-4db6-9add-dab384e3f4d1/original; observed HTTP 200; evidence /31 */
        }
        then done;
    }
}
