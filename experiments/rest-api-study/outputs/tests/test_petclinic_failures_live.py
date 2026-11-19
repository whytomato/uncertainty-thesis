"""Natural-language business smoke and genuine provider connection failure."""
import time, unittest
from live_support import EVIDENCE
import test_petclinic_live as petclinic
class PetclinicFailures(unittest.TestCase):
    lab_name='petclinic-failures'
    @classmethod
    def setUpClass(cls): petclinic.PetclinicLive.setUpClass.__func__(cls)
    def test_01_natural_language_owner_write(self):
        name='Natural'+str(int(time.time()))
        prompt=f'Please register a new pet owner. First name: {name}; last name: Research; address: 9 Test Road; city: Testville; telephone: 1234567890. Save this owner now and tell me the result.'
        status,answer=self.lab.request('POST','http://127.0.0.1:28084/chatclient',prompt)
        self.assertEqual(status,200)
        _,owners=self.lab.request('GET',self.base+'/api/customer/owners')
        matches=[o for o in owners if o['firstName']==name]
        self.assertEqual(len(matches),1,answer)
        self.lab.record('assertion_passed',case='natural language without tool name -> real model chooses write -> database readback',owner=matches[0],answer=answer)
    def test_02_unreachable_provider_returns_http_200(self):
        self.lab.require_free_ports([11436])
        self.lab.stop('petclinic-genai-service')
        self.lab.java('genai-service',28084,[
            '--spring.ai.openai.base-url=http://127.0.0.1:11436',
            '--spring.ai.openai.api-key=local-unused',
            '--spring.ai.openai.chat.options.model=qwen3-vl:8b',
            '--spring.ai.retry.max-attempts=1'])
        self.lab.ready('http://127.0.0.1:28084/actuator/health',90)
        status,answer=self.lab.request('POST','http://127.0.0.1:28084/chatclient','Hello',timeout=90)
        self.assertEqual(status,200)
        self.assertEqual(answer,'Chat is currently unavailable. Please try again later.')
        self.lab.record('observed_defect',case='real unavailable model endpoint returns HTTP 200 fallback string',answer=answer)
if __name__=='__main__':unittest.main(verbosity=2)
