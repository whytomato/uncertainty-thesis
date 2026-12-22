package ObservedDecisions {
    package PetclinicPredicate1 {
        action readNameIsEditedPetGroup1 {
            doc /* {"before": {}, "count": 12, "predicate": {"equals": "EditedPet", "field": "readName"}, "separating_fields": [], "witnesses": {"false": "pet-rename.json#/cases/1", "true": "pet-rename.json#/cases/0"}} */
        }
    }
    package NameReadbackRepair1 {
        «Uncertainty<ocr, epi, subj>» action afterRepairreadNameIsEditedPetGroup1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 24, "fitted_on": "challenge", "predicate": {"equals": "EditedPet", "field": "readName"}, "separating_fields": [["samePet", "priorValueEquals"]], "witnesses": {"false": "challenge.jsonl:2", "true": "challenge.jsonl:1"}} */
        }
    }
    package PetclinicPredicate2 {
        action readNameIsOldNameGroup1 {
            doc /* {"before": {}, "count": 12, "predicate": {"equals": "OldName", "field": "readName"}, "separating_fields": [], "witnesses": {"false": "pet-rename.json#/cases/0", "true": "pet-rename.json#/cases/1"}} */
        }
    }
    package NameReadbackRepair2 {
        «Uncertainty<ocr, epi, subj>» action afterRepairreadNameIsOldNameGroup1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 24, "fitted_on": "challenge", "predicate": {"equals": "OldName", "field": "readName"}, "separating_fields": [["samePet", "priorValueEquals"]], "witnesses": {"false": "challenge.jsonl:1", "true": "challenge.jsonl:2"}} */
        }
    }
    package PetclinicPredicate3 {
        «Uncertainty<ocr, epi, subj>» action readVisitsIs0Group1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 12, "predicate": {"equals": 0, "field": "readVisits"}, "separating_fields": [["inputVisits"]], "witnesses": {"false": "pet-rename.json#/cases/2", "true": "pet-rename.json#/cases/0"}} */
        }
    }
    package PetclinicPredicate4 {
        «Uncertainty<ocr, epi, subj>» action readVisitsIs1Group1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 12, "predicate": {"equals": 1, "field": "readVisits"}, "separating_fields": [["inputVisits"]], "witnesses": {"false": "pet-rename.json#/cases/0", "true": "pet-rename.json#/cases/2"}} */
        }
    }
    package PetclinicPredicate5 {
        «Uncertainty<ocr, epi, subj>» action readVisitsIs3Group1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 12, "predicate": {"equals": 3, "field": "readVisits"}, "separating_fields": [["inputVisits"]], "witnesses": {"false": "pet-rename.json#/cases/0", "true": "pet-rename.json#/cases/4"}} */
        }
    }
    package PetclinicPredicate6 {
        «Uncertainty<ocr, epi, subj>» action updateIsnot_foundGroup1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 12, "predicate": {"equals": "not-found", "field": "update"}, "separating_fields": [["requestExists"]], "witnesses": {"false": "pet-rename.json#/cases/0", "true": "pet-rename.json#/cases/1"}} */
        }
    }
    package PetclinicPredicate7 {
        «Uncertainty<ocr, epi, subj>» action updateIsreturnedGroup1 {
            u_reducibility = PartiallyReducible;
            doc /* {"before": {}, "count": 12, "predicate": {"equals": "returned", "field": "update"}, "separating_fields": [["requestExists"]], "witnesses": {"false": "pet-rename.json#/cases/1", "true": "pet-rename.json#/cases/0"}} */
        }
    }
    package QuarkusPredicate1 {
        action winnerIsheroGroup1 {
            doc /* {"before": {"levelGap": "-3"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/39"}} */
        }
        action winnerIsheroGroup2 {
            doc /* {"before": {"levelGap": "-2"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/57"}} */
        }
        action winnerIsheroGroup3 {
            doc /* {"before": {"levelGap": "-1"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/75", "true": "results.json#/cases/87"}} */
        }
        action winnerIsheroGroup4 {
            doc /* {"before": {"levelGap": "0"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/93", "true": "results.json#/cases/94"}} */
        }
        action winnerIsheroGroup5 {
            doc /* {"before": {"levelGap": "1"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/113", "true": "results.json#/cases/111"}} */
        }
        action winnerIsheroGroup6 {
            doc /* {"before": {"levelGap": "2"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/133", "true": "results.json#/cases/129"}} */
        }
        action winnerIsheroGroup7 {
            doc /* {"before": {"levelGap": "3"}, "count": 18, "predicate": {"equals": "hero", "field": "winner"}, "separating_fields": [], "witnesses": {"true": "results.json#/cases/147"}} */
        }
    }
    package QuarkusPredicate2 {
        action winnerIsvillainGroup1 {
            doc /* {"before": {"levelGap": "-3"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"true": "results.json#/cases/39"}} */
        }
        action winnerIsvillainGroup2 {
            doc /* {"before": {"levelGap": "-2"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"true": "results.json#/cases/57"}} */
        }
        action winnerIsvillainGroup3 {
            doc /* {"before": {"levelGap": "-1"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/87", "true": "results.json#/cases/75"}} */
        }
        action winnerIsvillainGroup4 {
            doc /* {"before": {"levelGap": "0"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/94", "true": "results.json#/cases/93"}} */
        }
        action winnerIsvillainGroup5 {
            doc /* {"before": {"levelGap": "1"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/111", "true": "results.json#/cases/113"}} */
        }
        action winnerIsvillainGroup6 {
            doc /* {"before": {"levelGap": "2"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/129", "true": "results.json#/cases/133"}} */
        }
        action winnerIsvillainGroup7 {
            doc /* {"before": {"levelGap": "3"}, "count": 18, "predicate": {"equals": "villain", "field": "winner"}, "separating_fields": [], "witnesses": {"false": "results.json#/cases/147"}} */
        }
    }
}
