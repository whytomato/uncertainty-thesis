"""Run: python3 outputs/tests/test_aks_live.py

Runs upstream Rust product-service and Python ai-service, using real local LLM.
Tests a complete product-authoring slice, not order fulfillment or image generation.
"""
import unittest
from live_support import Lab, REPOS, RUNTIME


class AKSLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = Lab("aks")
        cls.addClassCleanup(cls.lab.close)
        cls.lab.require_free_ports([3002, 15001])
        cls.base = "http://127.0.0.1:3002"
        cls.start_ai()
        cls.lab.start("aks-product", [
            REPOS / "aks-store/src/product-service/target/debug/product-service"
        ], cwd=REPOS / "aks-store/src/product-service",
            env={"AI_SERVICE_URL": "http://127.0.0.1:15001"})
        cls.lab.ready(cls.base + "/health")
        cls.lab.ready("http://127.0.0.1:15001/health")

    @classmethod
    def start_ai(cls):
        cls.lab.start("aks-ai", [
            RUNTIME / "ai-venv/bin/python", "-m", "uvicorn", "main:app",
            "--host", "127.0.0.1", "--port", "15001",
        ], cwd=REPOS / "aks-store/src/ai-service", env={
            "USE_LOCAL_LLM": "True", "LOCAL_LLM_ENDPOINT": "http://127.0.0.1:11435/v1",
            "LOCAL_LLM_MODEL": "qwen3-vl:8b", "TEMPERATURE": "0.7"})

    def test_01_generate_save_read(self):
        responses = []
        for i in range(3):
            status, result = self.lab.request("POST", self.base + "/ai/generate/description",
                                              {"name": "Smoke Rope", "tags": ["cotton", "dog toy"]})
            self.assertEqual(status, 200)
            self.assertIsInstance(result["description"], str)
            self.assertGreater(len(result["description"]), 20)
            responses.append(result["description"])
        status, created = self.lab.request("POST", self.base + "/", {
            "id": 0, "name": "Smoke Rope", "price": 12.5,
            "description": responses[0], "image": "local-test.png"})
        self.assertEqual(status, 200)
        status, read = self.lab.request("GET", self.base + f"/{created['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(read["description"], responses[0])
        self.lab.record("assertion_passed", case="real model generation -> product save -> read",
                        repeats=3, distinct_outputs=len(set(responses)))

    def test_02_schema_failure_propagates(self):
        status, result = self.lab.request("POST", self.base + "/ai/generate/description",
                                          {"name": "Missing tags"})
        self.assertEqual(status, 422)
        self.assertIn("detail", result)
        self.lab.record("assertion_passed", case="AI validation 422 preserved by product service")

    def test_03_real_ai_outage(self):
        self.lab.stop("aks-ai")
        status, result = self.lab.request("POST", self.base + "/ai/generate/description",
                                          {"name": "Outage", "tags": ["dog"]})
        self.assertEqual(status, 500)
        self.lab.record("assertion_passed", case="real AI process outage produces HTTP 500")
        self.start_ai()
        self.lab.ready("http://127.0.0.1:15001/health")
        status, _ = self.lab.request("GET", self.base + "/ai/health")
        self.assertEqual(status, 200)

    def test_04_partial_import_is_observable(self):
        _, before = self.lab.request("GET", self.base + "/")
        status, result = self.lab.request("POST", self.base + "/import", [
            {"id": 0, "name": "Valid Import", "price": 1.5, "description": "First row", "image": "local-test.png"},
            {"id": 0, "name": "", "price": 1.5, "description": "Invalid second row", "image": "local-test.png"},
        ])
        self.assertEqual(status, 400)
        _, after = self.lab.request("GET", self.base + "/")
        self.assertEqual(len(after), len(before) + 1)
        self.lab.record("observed_defect", case="import returns HTTP 400 after saving first item",
                        added_items=len(after) - len(before))


if __name__ == "__main__":
    unittest.main(verbosity=2)
