"""Verify the source inventory, both model editions and independent object readbacks."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "experiments/2026-12-04-project-behavior"


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, RUN / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


models = module("project_behavior_models", "build_models.py")
with patch.dict(sys.modules, {"build_models": models}):
    inventory = module("project_behavior_inventory", "coverage.py")


def record(name):
    return json.loads((RUN / name).read_text(encoding="utf-8"))


class ProjectBehavior(unittest.TestCase):
    def test_checked_in_models_and_source_coverage_are_reproducible(self):
        expected = record("entry-coverage.json")
        for system in ("petclinic", "aks-store"):
            model, guide = models.render(system)
            self.assertEqual((RUN / (system + ".sysml")).read_text(encoding="utf-8"), model)
            self.assertEqual((RUN / (system + ".md")).read_text(encoding="utf-8"), guide)
            self.assertEqual(inventory.build(system), expected[system])
        extra = ("HTTP", "Orders", "GET /new-business", "synthetic.js", 1)
        with patch.object(inventory, "registrations", return_value=[*inventory.registrations("aks-store"), extra]):
            with self.assertRaisesRegex(ValueError, "new-business"):
                inventory.build("aks-store")

    def test_historical_observations_match_artifact_digests(self):
        validation = record("validation.json")
        names = {name + ".sysml": digest for name, digest in validation["models"].items()}
        for name, digest in (names | validation["records"]).items():
            data = (RUN / name).read_text(encoding="utf-8").encode()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, name)

    def test_clinic_ownership_and_degraded_join(self):
        witness = record("petclinic-http.json")
        groups = witness["owner_pet_visits"]
        self.assertEqual(len(groups), 2)
        visits = [values for pets in groups.values() for values in pets.values()]
        self.assertCountEqual(visits, [["First check", "Second check"], ["Other check"], []])
        degraded = witness["visits_service_stopped"]
        self.assertEqual(len(groups[str(degraded["owner"])]), degraded["empty_visit_lists"])
        self.assertEqual(record("clinic-browser.json")["readbacks"]["visit"], "Browser check")
        self.assertEqual(record("petclinic-ai.json")["pet_names"], ["ToolPet"])

    def test_shop_submission_persistence_and_browser_state_are_distinct(self):
        orders = record("aks-orders.json")
        self.assertEqual(orders["stored_while_consumer_stopped"], [])
        self.assertEqual(orders["submission_status"], [201, 201])
        self.assertCountEqual(orders["readback_database_status"].values(), [0, 1])
        self.assertEqual(record("aks-retry.json")["data_after_recovery"]["rows_at_read"], 1)
        ui = record("aks-browser.json")["readbacks"]
        self.assertEqual(ui["items"], [{"productId": ui["product_id"], "quantity": 2, "price": ui["edited_price"]}])
        self.assertEqual(ui["zero_price"], {"ui_sent": 0, "direct_http": 200})
        self.assertEqual(ui["injected_update_503"], {"ui": "Completed", "backend_status": 0})
        self.assertEqual(ui["status"], 1)
        self.assertEqual(record("aks-ai.json")["invalid_image_status"], 422)
