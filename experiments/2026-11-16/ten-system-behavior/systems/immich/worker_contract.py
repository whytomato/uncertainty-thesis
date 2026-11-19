"""Actual worker readiness is distinct from API-process readiness."""
def ml_worker_ready(logs):
 return any('Microservices:MachineLearningRepository' in line and 'became healthy' in line for line in logs.splitlines())
def selected_smart_search_failure(logs,asset_id):
 return next((line for line in logs.splitlines() if asset_id in line and 'Unable to run job handler (SmartSearch)' in line),None)
