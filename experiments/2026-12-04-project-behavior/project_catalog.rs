mod helpers;
use helpers::*;
use serde_json::{json, Value};

#[actix_web::test]
async fn partial_import_and_tuning_dataset_readback() {
    let base = spawn_app();
    let http = client();
    let initial: Vec<Value> = get_products(&base).await.json().await.unwrap();
    let good = json!({"id":0,"name":"Thesis Tea","description":"herbal","price":3.25,"image":"/tea"});
    let mut bad = good.clone();
    bad["name"] = json!("");
    let response = http.post(format!("{base}/import")).json(&json!([good,bad])).send().await.unwrap();
    assert_eq!(response.status().as_u16(),400);
    let after: Vec<Value> = get_products(&base).await.json().await.unwrap();
    assert_eq!(after.len(),initial.len()+1);
    let last=after.last().unwrap();
    assert_eq!(last["name"],"Thesis Tea");
    let dataset: Value = http.get(format!("{base}/ai/tuning/dataset")).send().await.unwrap().json().await.unwrap();
    assert!(dataset.as_array().unwrap().iter().any(|entry| entry["messages"].to_string().contains("Thesis Tea")));
    let deleted=http.delete(format!("{base}/{}",last["id"])).send().await.unwrap();
    assert_eq!(deleted.status().as_u16(),200);
    let fresh:Vec<Value>=get_products(&base).await.json().await.unwrap();
    assert_eq!(fresh,initial);
}
