package ObservedBehavior {
    action def restart_preserves_asset_album {
        doc /* Generated from immutable HTTP observations; external sequence only. */
        first start;
        then action request_1 {
            doc /* GET http://127.0.0.1:47001/api/albums/87392bd2-55b4-482c-9dd0-f77a51307f2a; observed HTTP 200; evidence /62 */
        }
        then done;
    }
}
