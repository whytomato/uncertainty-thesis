"""Measure actual model writes after gateway timeout and caller retry."""
import time
import unittest
import test_petclinic_live as petclinic
from live_support import EVIDENCE


class PetclinicRetry(unittest.TestCase):
    lab_name = "petclinic-retry"

    @classmethod
    def setUpClass(cls):
        petclinic.PetclinicLive.setUpClass.__func__(cls)

    def test_01_same_request_after_gateway_timeout(self):
        nonce = "Retry" + str(time.time_ns())
        prompt = (f"Use addOwnerToPetclinic exactly once now. firstName={nonce}, "
                  "lastName=Research, address=45 Test Road, city=Testville, "
                  "telephone=1234567890. All fields are given. Then report owner id.")
        attempts = []
        log_path = EVIDENCE / "petclinic-genai-service.log"
        for attempt in range(2):
            before = len(log_path.read_text())
            status, answer = self.lab.request("POST", self.base + "/api/genai/chatclient", prompt)
            self.assertIn(status, [200, 503, 504])
            deadline = time.monotonic() + 180
            # Observe the tool invocation and state, without assuming duplication.
            matches = []
            while time.monotonic() < deadline:
                _, owners = self.lab.request("GET", self.base + "/api/customer/owners")
                matches = [o for o in owners if o["firstName"] == nonce]
                if "addOwnerToPetclinic()" in log_path.read_text()[before:] and len(matches) >= attempt + 1:
                    break
                time.sleep(3)
            attempts.append({"attempt": attempt+1, "status": status, "answer": answer,
                             "owner_ids": [o["id"] for o in matches]})
            self.lab.record("retry_observation", **attempts[-1])
            if attempt == 0:
                self.assertGreaterEqual(len(matches), 1, "First request never created an owner")
        self.assertGreaterEqual(len(matches), 1)
        self.lab.record("assertion_passed", case="same prompt submitted twice; actual response and write count recorded",
                        attempts=attempts, final_owner_count=len(matches), duplicate_write=len(matches)>1)

    def test_02_customers_outage_is_not_empty_success(self):
        self.lab.stop("petclinic-customers-service")
        status, body = self.lab.request("GET", self.base + "/api/gateway/owners/6")
        self.lab.record("observation", case="Customers process stopped; gateway owner aggregate response", status=status, body=body)
        self.assertGreaterEqual(status, 400)
        self.lab.java("customers-service", 28081)
        self.lab.ready(self.base + "/api/gateway/owners/6", timeout=90)
        status, recovered = self.lab.request("GET", self.base + "/api/gateway/owners/6")
        self.assertEqual(status, 200)
        self.assertEqual(recovered["id"], 6)
        self.lab.record("assertion_passed", case="Customers outage returns error and real restart restores owner", status=status)


if __name__ == "__main__":
    unittest.main(verbosity=2)
