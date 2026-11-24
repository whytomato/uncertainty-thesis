package ImmichSearchEvidence {
    doc /* Observed workflows. Index commit order relative to search: unknown.
       L = immich-probe.jsonl line; E = immich-原始记录摘录.json event ID. */
    action def Workflow_MissVectorUnlinked_HitVectorLinked {
        first start;
        then action searchMiss_0 {
            doc /* L2/E19, L6/E62, L11/E117, L14/E148 */
        }
        then action readVectorPresent_0 {
            doc /* L2/E22, L6/E65, L11/E120, L14/E151 */
        }
        then action readAlbumUnlinked_0 {
            doc /* L2/E24, L6/E67, L11/E122, L14/E153 */
        }
        then action searchHit_1 {
            doc /* L3/E26, L7/E69, L12/E124, L15/E155 */
        }
        then action readVectorPresent_1 {
            doc /* L3/E29, L7/E72, L12/E127, L15/E158 */
        }
        then action readAlbumLinked_1 {
            doc /* L3/E32, L7/E75, L12/E130, L15/E161 */
        }
        then done;
    }
    action def Workflow_HitVectorLinked {
        first start;
        then action searchHit_0 {
            doc /* L1/E7, L4/E38, L5/E50, L8/E81, L9/E93, L10/E105, L13/E136, L16/E167 */
        }
        then action readVectorPresent_0 {
            doc /* L1/E10, L4/E41, L5/E53, L8/E84, L9/E96, L10/E108, L13/E139, L16/E170 */
        }
        then action readAlbumLinked_0 {
            doc /* L1/E13, L4/E44, L5/E56, L8/E87, L9/E99, L10/E111, L13/E142, L16/E173 */
        }
        then done;
    }
}
