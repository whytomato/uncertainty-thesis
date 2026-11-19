"""Run: python3 outputs/tests/test_petclinic_live.py

Starts upstream Config/Eureka/Gateway/Customers/Visits/Vets/GenAI processes.
Requires built upstream jars and real Ollama on 127.0.0.1:11435.
Creates only disposable local data and stops all processes it starts.
"""
import time
import unittest
from live_support import Lab, REPOS, EVIDENCE


class PetclinicLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = Lab(getattr(cls, "lab_name", "petclinic"))
        cls.addClassCleanup(cls.lab.close)
        cls.lab.require_free_ports([18888, 18761, 28080, 28081, 28082, 28083, 28084])
        cls.base = "http://127.0.0.1:28080"
        cls.lab.java("config-server", 18888, [
            "--spring.profiles.active=native",
            "--spring.cloud.config.server.native.search-locations=file:" + str(REPOS / "petclinic-config") + "/",
        ])
        cls.lab.ready("http://127.0.0.1:18888/customers-service/default")
        cls.lab.java("discovery-server", 18761)
        cls.lab.ready("http://127.0.0.1:18761/actuator/health")
        for name, port in [("customers-service", 28081), ("visits-service", 28082),
                           ("vets-service", 28083), ("api-gateway", 28080)]:
            cls.lab.java(name, port)
        cls.lab.java("genai-service", 28084, [
            "--spring.ai.openai.base-url=http://127.0.0.1:11435",
            "--spring.ai.openai.api-key=local-unused",
            "--spring.ai.openai.chat.options.model=qwen3-vl:8b",
            "--spring.ai.openai.chat.options.temperature=0.7",
        ])
        for port in [28081, 28082, 28083, 28080, 28084]:
            cls.lab.ready(f"http://127.0.0.1:{port}/actuator/health", 180)
        cls.lab.ready(cls.base + "/api/customer/owners", 90)
        time.sleep(3)

    def test_01_write_and_aggregate(self):
        l, b = self.lab, self.base
        status, owner = l.request("POST", b + "/api/customer/owners", {
            "firstName": "Smoke", "lastName": "Research", "address": "12 Test Road",
            "city": "Testville", "telephone": "1234567890"})
        self.assertEqual(status, 201)
        status, pet = l.request("POST", b + f"/api/customer/owners/{owner['id']}/pets",
                                {"id": 0, "name": "Probe", "birthDate": "2024-01-01", "typeId": 2})
        self.assertEqual(status, 201)
        status, visit = l.request("POST", b + f"/api/visit/owners/{owner['id']}/pets/{pet['id']}/visits",
                                  {"date": "2026-10-20", "description": "live smoke check"})
        self.assertEqual(status, 201)
        status, actual = l.request("GET", b + f"/api/gateway/owners/{owner['id']}")
        self.assertEqual(status, 200)
        self.assertTrue(any(v["description"] == "live smoke check"
                            for p in actual["pets"] for v in p["visits"]))
        l.record("assertion_passed", case="REST create owner/pet/visit and cross-service aggregate")

    def test_02_real_model_tool_write(self):
        # Check actual system-of-record data, not just the model's success wording.
        nonce = "Agent" + str(int(time.time()))
        prompt = (f"Create exactly one new owner now using addOwnerToPetclinic. "
                  f"firstName={nonce}, lastName=Research, address=34 Test Road, "
                  f"city=Testville, telephone=1234567890. All fields are supplied. "
                  "Call the tool and then briefly report the returned owner id.")
        status, answer = self.lab.request("POST", "http://127.0.0.1:28084/chatclient", prompt)
        self.assertEqual(status, 200)
        self.assertNotIn("currently unavailable", answer)
        status, owners = self.lab.request("GET", self.base + "/api/customer/owners")
        matches = [o for o in owners if o["firstName"] == nonce]
        self.assertEqual(len(matches), 1, f"Model answer did not prove exactly one write: {answer}")
        log = (EVIDENCE / "petclinic-genai-service.log").read_text()
        self.assertIn("addOwnerToPetclinic()", log)
        self.lab.record("assertion_passed", case="real model -> tool -> Customers REST -> database",
                        owner_id=matches[0]["id"])

    def test_03_visits_outage_is_hidden(self):
        # Reproduce upstream behavior; this passing check is NOT approval of the fallback.
        l, url = self.lab, self.base + "/api/gateway/owners/6"
        status, before = l.request("GET", url)
        self.assertEqual(status, 200)
        count = sum(len(p["visits"]) for p in before["pets"])
        self.assertGreater(count, 0)
        l.stop("petclinic-visits-service")
        status, after = l.request("GET", url)
        self.assertEqual(status, 200)
        self.assertEqual(sum(len(p["visits"]) for p in after["pets"]), 0)
        l.record("observed_defect", case="Visits outage converted to HTTP 200 and empty visits",
                 original_visit_count=count)
        l.java("visits-service", 28082)
        l.ready("http://127.0.0.1:28082/actuator/health")
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            status, recovered = l.request("GET", url)
            if status == 200 and sum(len(p["visits"]) for p in recovered["pets"]) == count:
                l.record("assertion_passed", case="real downstream restart and aggregate recovery")
                return
            time.sleep(3)
        self.fail("Visits did not recover")


if __name__ == "__main__":
    unittest.main(verbosity=2)
