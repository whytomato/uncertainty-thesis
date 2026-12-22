package DownstreamActionEvidence {
    package Immich_searchReply_itemIds_addToAlbum {
        attribute itemIds;
        action addToAlbum {
            doc /* {"call": "addToAlbum", "change": "count", "field": "itemIds", "gates": [{"call": "addToAlbum", "field": "itemIds", "input_field": "asset", "stage": "searchReply", "system": "Immich", "test": "contains_input", "when": true}], "stage": "searchReply", "system": "Immich", "witnesses": {"discovery": ["discovery.jsonl:1", "discovery.jsonl:3"], "validation": ["validation.jsonl:1", "validation.jsonl:5"]}} */
        }
        dependency from addToAlbum to itemIds;
    }
    package OTel_orderReply_productId_getProduct {
        attribute productId;
        action getProduct {
            doc /* {"call": "getProduct", "change": "arguments", "field": "productId", "gates": [], "stage": "orderReply", "system": "OTel", "witnesses": {"discovery": ["discovery.jsonl:21", "discovery.jsonl:25"], "validation": ["validation.jsonl:29", "validation.jsonl:33"]}} */
        }
        dependency from getProduct to productId;
    }
    package Petclinic_petLookup_present_savePet {
        attribute present;
        action savePet {
            doc /* {"call": "savePet", "change": "count", "field": "present", "gates": [{"call": "savePet", "field": "present", "stage": "petLookup", "system": "Petclinic", "test": "boolean", "when": true}], "stage": "petLookup", "system": "Petclinic", "witnesses": {"discovery": ["discovery.jsonl:9", "discovery.jsonl:10"], "validation": ["validation.jsonl:17", "validation.jsonl:18"]}} */
        }
        dependency from savePet to present;
    }
}
