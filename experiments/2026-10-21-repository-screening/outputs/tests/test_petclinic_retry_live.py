"""Measure actual model writes after gateway timeout and caller retry."""
import time
import unittest
import test_petclinic_live as petclinic
from live_support import EVIDENCE


class PetclinicRetry(unittest.TestCase):
    lab_name = "petclinic-retry-followup"

    @classmethod
    def setUpClass(cls):
        petclinic.PetclinicLive.setUpClass.__func__(cls)

    def test_02_same_request_after_gateway_timeout(self):
        nonce = "Retry" + str(int(time.time()))
        prompt = (f"Create exactly one new owner now using addOwnerToPetclinic. "
                  f"firstName={nonce}, lastName=Research, address=34 Test Road, "
                  "city=Testville, telephone=1234567890. All fields are supplied. "
                  "Call the tool and then briefly report the returned owner id.")
        attempts = []
        # Retry after the HTTP response, not after assuming that a write occurred.
        for attempt in range(2):
            status, answer = self.lab.request("POST", self.base + "/api/genai/chatclient", prompt)
            attempts.append({"attempt": attempt + 1, "status": status, "answer": answer})
            self.lab.record("retry_request", **attempts[-1])
            self.assertIn(status, [200, 503, 504])
        deadline = time.monotonic() + 240
        matches = []
        while time.monotonic() < deadline:
            status, owners = self.lab.request("GET", self.base + "/api/customer/owners")
            self.assertEqual(status, 200)
            matches = [o for o in owners if o["firstName"] == nonce]
            if len(matches) > 1:
                break
            time.sleep(3)
        self.lab.record("retry_observation", attempts=attempts, observation_window_seconds=240,
                        owner_ids=[o["id"] for o in matches], final_owner_count=len(matches))
        # Acceptance: one logical creation must leave exactly one owner.
        self.assertEqual(len(matches), 1, "Retry did not leave exactly one owner within observation window")
        self.lab.record("assertion_passed", case="two identical requests leave exactly one owner within observation window")

    def test_01_customers_outage_is_not_empty_success(self):
        self.lab.stop("petclinic-customers-service")
        status, body = self.lab.request("GET", self.base + "/api/gateway/owners/6")
        self.lab.record("observation", case="Customers process stopped; gateway owner aggregate response", status=status, body=body)
        self.assertGreaterEqual(status, 400)
        self.lab.java("customers-service", 28081)
        self.lab.ready("http://127.0.0.1:28081/actuator/health", timeout=180)
        self.lab.ready(self.base + "/api/gateway/owners/6", timeout=90)
        status, recovered = self.lab.request("GET", self.base + "/api/gateway/owners/6")
        self.assertEqual(status, 200)
        self.assertEqual(recovered["id"], 6)
        self.lab.record("assertion_passed", case="Customers outage returns error and real restart restores owner", status=status)


if __name__ == "__main__":
    unittest.main(verbosity=2)
