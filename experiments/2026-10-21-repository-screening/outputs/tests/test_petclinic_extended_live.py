"""Additional real gateway and AI-state checks. Starts the upstream seven services."""
import time
import unittest
import test_petclinic_live as petclinic


class PetclinicExtended(unittest.TestCase):
    lab_name = "petclinic-extended"

    @classmethod
    def setUpClass(cls):
        petclinic.PetclinicLive.setUpClass.__func__(cls)

    def test_gateway_chat_and_eventual_state(self):
        nonce = "Gateway" + str(int(time.time()))
        prompt = (f"Use addOwnerToPetclinic exactly once now. firstName={nonce}, "
                  "lastName=Research, address=45 Test Road, city=Testville, "
                  "telephone=1234567890. All fields are given. Then report owner id.")
        status, answer = self.lab.request("POST", self.base + "/api/genai/chatclient", prompt)
        self.assertIn(status, (200, 503, 504))
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            _, owners = self.lab.request("GET", self.base + "/api/customer/owners")
            matches = [o for o in owners if o["firstName"] == nonce]
            if matches:
                self.assertEqual(len(matches), 1)
                self.lab.record("assertion_passed", case="gateway chat request -> real LLM -> eventual owner write",
                                gateway_status=status, gateway_answer=answer, owner=matches[0])
                return
            time.sleep(3)
        self.fail("No owner was written after the gateway response")

    def test_model_add_pet_and_validation(self):
        l, b = self.lab, self.base
        status, owner = l.request("POST", b + "/api/customer/owners", {
            "firstName": "PetAgent", "lastName": "Research", "address": "1 Real Road",
            "city": "Testville", "telephone": "1234567890"})
        self.assertEqual(status, 201)
        name = "AgentPet" + str(int(time.time()))
        prompt = (f"Use addPetToOwner once to add pet {name} to ownerId={owner['id']}. "
                  "pet fields: id=0, name=" + name +
                  ", birthDate=2024-01-01, typeId=2. All values given; execute the tool now.")
        status, answer = l.request("POST", "http://127.0.0.1:28084/chatclient", prompt)
        self.assertEqual(status, 200)
        _, actual = l.request("GET", b + f"/api/gateway/owners/{owner['id']}")
        matches = [p for p in actual["pets"] if p["name"] == name]
        self.assertEqual(len(matches), 1, answer)
        l.record("assertion_passed", case="real model adds pet to specified owner; aggregate confirms association",
                 owner_id=owner["id"], pet=matches[0])
        status, _ = l.request("POST", b + "/api/customer/owners", {
            "firstName": "", "lastName": "", "address": "", "city": "", "telephone": "bad"})
        self.assertEqual(status, 400)
        status, vets = l.request("GET", b + "/api/vet/vets")
        self.assertEqual(status, 200)
        self.assertGreater(len(vets), 0)
        l.record("assertion_passed", case="gateway preserves invalid owner 400; real vets REST returns data")


if __name__ == "__main__":
    suite = unittest.TestSuite(PetclinicExtended(name) for name in [
        "test_gateway_chat_and_eventual_state", "test_model_add_pet_and_validation"])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
