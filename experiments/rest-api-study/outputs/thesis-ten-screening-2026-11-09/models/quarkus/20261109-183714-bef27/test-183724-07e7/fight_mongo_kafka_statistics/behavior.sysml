package ObservedBehavior {
    action def fight_mongo_kafka_statistics {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:42002/api/fights/randomfighters; observed HTTP 200; evidence /2 */
        }
        then action request_2 {
            doc /* GET http://127.0.0.1:42002/api/fights/randomlocation; observed HTTP 200; evidence /3 */
        }
        then action request_3 {
            doc /* POST http://127.0.0.1:42003/api/heroes; observed HTTP 201; evidence /5 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:42003/api/heroes/5001; observed HTTP 200; evidence /7 */
        }
        then action request_5 {
            doc /* POST http://127.0.0.1:42004/api/villains; observed HTTP 201; evidence /9 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:42004/api/villains/5001; observed HTTP 200; evidence /11 */
        }
        then action request_7 {
            doc /* POST http://127.0.0.1:42002/api/fights; observed HTTP 200; evidence /13 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:42002/api/fights/6af1a273ab4d275ffbe0ed27; observed HTTP 200; evidence /15 */
        }
        then done;
    }
}
