package ObservedBehavior {
    action def docreader_outage_is_visible {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* POST http://127.0.0.1:47201/api/v1/auth/login; observed HTTP 200; evidence /1 */
        }
        then action request_2 {
            doc /* POST http://127.0.0.1:47201/api/v1/knowledge-bases/80c82224-e912-4a6c-bcf3-9da59d60830a/knowledge/file; observed HTTP 200; evidence /4 */
        }
        then action request_3 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /5 */
        }
        then action request_4 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /6 */
        }
        then action request_5 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /7 */
        }
        then action request_6 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /8 */
        }
        then action request_7 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /9 */
        }
        then action request_8 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /10 */
        }
        then action request_9 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /11 */
        }
        then action request_10 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /12 */
        }
        then action request_11 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /13 */
        }
        then action request_12 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /14 */
        }
        then action request_13 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /15 */
        }
        then action request_14 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /16 */
        }
        then action request_15 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /17 */
        }
        then action request_16 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /18 */
        }
        then action request_17 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /19 */
        }
        then action request_18 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /20 */
        }
        then action request_19 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /21 */
        }
        then action request_20 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /22 */
        }
        then action request_21 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /23 */
        }
        then action request_22 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /24 */
        }
        then action request_23 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /25 */
        }
        then action request_24 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /26 */
        }
        then action request_25 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /27 */
        }
        then action request_26 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /28 */
        }
        then action request_27 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /29 */
        }
        then action request_28 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /30 */
        }
        then action request_29 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /31 */
        }
        then action request_30 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /32 */
        }
        then action request_31 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /33 */
        }
        then action request_32 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /34 */
        }
        then action request_33 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /35 */
        }
        then action request_34 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /36 */
        }
        then action request_35 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /37 */
        }
        then action request_36 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /38 */
        }
        then action request_37 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /39 */
        }
        then action request_38 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /40 */
        }
        then action request_39 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /41 */
        }
        then action request_40 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /42 */
        }
        then action request_41 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /43 */
        }
        then action request_42 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /44 */
        }
        then action request_43 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /45 */
        }
        then action request_44 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /46 */
        }
        then action request_45 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /47 */
        }
        then action request_46 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /48 */
        }
        then action request_47 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /49 */
        }
        then action request_48 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /50 */
        }
        then action request_49 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /51 */
        }
        then action request_50 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /52 */
        }
        then action request_51 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /53 */
        }
        then action request_52 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /54 */
        }
        then action request_53 {
            doc /* GET http://127.0.0.1:47201/api/v1/knowledge/ecc3886e-5ee5-42db-9535-184e9b871d5c; observed HTTP 200; evidence /55 */
        }
        then done;
    }
}
