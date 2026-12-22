package ObservedDecisions {
    package CurrentProject {
        «Uncertainty<ocr, epi, subj>» action reportAssociations1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {"selected_file_exists": true, "selected_file_status": "COMPLETED", "selected_linked": false}, "count": 16, "separating_fields": [["projects", "assistants"]], "witnesses": {"false": "guard-probe.json#/cases/0", "true": "guard-probe.json#/cases/1"}} */
        }
    }
    package AllReferences {
        action reportAssociations1 {
            doc /* {"before": {"assistants": false, "projects": false, "selected_file_exists": true, "selected_file_status": "COMPLETED", "selected_linked": false}, "count": 1, "separating_fields": [], "witnesses": {"false": "guard-probe.json#/cases/0"}} */
        }
        action reportAssociations2 {
            doc /* {"before": {"assistants": true, "projects": false, "selected_file_exists": true, "selected_file_status": "COMPLETED", "selected_linked": false}, "count": 3, "separating_fields": [], "witnesses": {"true": "guard-probe.json#/cases/1"}} */
        }
        action reportAssociations3 {
            doc /* {"before": {"assistants": false, "projects": true, "selected_file_exists": true, "selected_file_status": "COMPLETED", "selected_linked": false}, "count": 3, "separating_fields": [], "witnesses": {"true": "guard-probe.json#/cases/4"}} */
        }
        action reportAssociations4 {
            doc /* {"before": {"assistants": true, "projects": true, "selected_file_exists": true, "selected_file_status": "COMPLETED", "selected_linked": false}, "count": 9, "separating_fields": [], "witnesses": {"true": "guard-probe.json#/cases/5"}} */
        }
    }
    package OrderStatusKnown {
        action emitShippedEvent1 {
            doc /* {"before": {"status": "Submitted"}, "count": 1, "separating_fields": [], "witnesses": {"false": "results.json#/replays/22"}} */
        }
        action emitShippedEvent2 {
            doc /* {"before": {"status": "AwaitingValidation"}, "count": 1, "separating_fields": [], "witnesses": {"false": "results.json#/replays/27"}} */
        }
        action emitShippedEvent3 {
            doc /* {"before": {"status": "StockConfirmed"}, "count": 1, "separating_fields": [], "witnesses": {"false": "results.json#/replays/32"}} */
        }
        action emitShippedEvent4 {
            doc /* {"before": {"status": "Paid"}, "count": 1, "separating_fields": [], "witnesses": {"true": "results.json#/replays/37"}} */
        }
        action emitShippedEvent5 {
            doc /* {"before": {"status": "Shipped"}, "count": 1, "separating_fields": [], "witnesses": {"false": "results.json#/replays/42"}} */
        }
    }
    package OrderStatusHidden {
        «Uncertainty<ocr, epi, subj>» action emitShippedEvent1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 5, "separating_fields": [["status"]], "witnesses": {"false": "results.json#/replays/22", "true": "results.json#/replays/37"}} */
        }
    }
}
