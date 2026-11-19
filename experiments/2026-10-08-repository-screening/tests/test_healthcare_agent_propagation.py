"""Run original healthcare agents across synthetic loopback service boundaries.

The consultation tool and LLM response are test fixtures: no model inference or
clinical correctness is measured. Requests built by the real LlmClient are captured.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode = True
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get('HEALTHCARE_SOURCE', '/Users/whytomato/Desktop/healthcare'))
EXPECTED = '2f3a21e42641ed4e2a63f536cc0493cfa2ac1a83'
sys.path.insert(0, str(SOURCE))
from app.agents.context import HospitalContext, HospitalAgentResult
from app.agents.emergency import EmergencyPhysicianAgent
from app.agents.gp import GeneralPractitionerAgent
from app.agents.handoff_contracts import handoff_contract_payloads
from app.llm_client import LlmClient, LlmConfig
from app.tools.emergency_operations import EmergencyEncounterTool, PractitionerAssignmentTool, ResourceReservationTool, ExamSchedulingTool
from app.workflows.hospital import _HandoffTimeline

RESOURCE = '/api/resources/emergency-reservations'
UPDATE = '/api/emergency/encounters/readiness'
LLM = '/v1/chat/completions'

class LocalServices(BaseHTTPRequestHandler):
    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.requests.append({'path': self.path, 'body': request})
        code = 200
        if self.path == RESOURCE:
            mode = self.server.resource_mode
            if mode == '503':
                code, body = 503, {'message': 'synthetic resource service unavailable'}
            elif mode == 'empty':
                body = {}
            elif mode == 'unavailable':
                body = {'readinessStatus': 'unavailable', 'reservedResources': [],
                        'unavailableResources': request['requiredResources'],
                        'criticalUnavailableResources': request['requiredResources']}
            else:
                body = {'readinessStatus': 'ready', 'reservedResources': request['requiredResources']}
        elif self.path == '/api/emergency/encounters':
            body = {'emergencyEncounterId': 'synthetic-encounter', 'status': 'opened'}
        elif self.path == UPDATE:
            body = {**request, 'status': 'readiness_updated'}
        elif self.path == '/api/practitioners/emergency-assignments':
            body = {'assignmentStatus': 'ready', 'assignedPractitioners': []}
        elif self.path == '/api/schedules/emergency-exams':
            body = {'scheduleStatus': 'ready', 'scheduledExams': request.get('requestedExams', [])}
        elif self.path == LLM:
            body = {'choices': [{'message': {'content': '{"summary":"Synthetic capture response; no inference performed"}'}}]}
        else:
            code, body = 404, {'error': 'Unexpected test endpoint'}
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())
    def log_message(self, *args):
        pass

class IsolatedConsultation:
    """Unrelated GP consultation boundary, deliberately not a live model call."""
    def run(self, **kwargs):
        return {'status': 'not_exercised', 'scope': 'fixture for unrelated consultation tool'}

class HealthcareAgentPropagation(unittest.TestCase):
    observations = {}
    @classmethod
    def setUpClass(cls):
        assert subprocess.check_output(['git', '-C', str(SOURCE), 'rev-parse', 'HEAD'], text=True).strip() == EXPECTED
        cls.hashes = {}
        for file in ['app/agents/emergency.py', 'app/agents/base.py', 'app/agents/gp.py',
                     'app/agents/handoff_contracts.py', 'app/workflows/hospital.py',
                     'app/tools/emergency_operations.py', 'app/llm_client.py']:
            raw = (SOURCE/file).read_bytes()
            assert raw == subprocess.check_output(['git', '-C', str(SOURCE), 'show', f'{EXPECTED}:{file}'])
            cls.hashes[file] = hashlib.sha256(raw).hexdigest()
    @classmethod
    def tearDownClass(cls):
        (ROOT/'work/evidence/healthcare-agent-propagation.json').write_text(json.dumps({
            'source': str(SOURCE), 'sha': EXPECTED, 'original_files_sha256': cls.hashes,
            'scope': 'Original EmergencyPhysicianAgent.run and GeneralPractitionerAgent.run, original LlmClient over loopback HTTP, original timeline builder; synthetic service replies, fixed LLM response, isolated GP consultation. No real model, Kotlin backend, Kafka or whole hospital workflow.',
            'observations': cls.observations}, ensure_ascii=False, indent=2))
    def observe(self, mode):
        server = ThreadingHTTPServer(('127.0.0.1', 0), LocalServices)
        server.resource_mode, server.requests = mode, []
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        tools = SimpleNamespace(
            emergency_encounter=EmergencyEncounterTool(base_url=base),
            practitioner_assignment=PractitionerAssignmentTool(base_url=base),
            resource_reservation=ResourceReservationTool(base_url=base),
            exam_scheduling=ExamSchedulingTool(base_url=base))
        context = HospitalContext(case_text='Synthetic workflow test', patient_id='synthetic-patient', metadata={'taskId': 'synthetic-task'})
        triage = HospitalAgentResult(agent='triage_nurse_agent', role='triage_nurse', status='ready', summary='Synthetic high urgency', decisions={'red_flags': [], 'urgency_level': 'high'})
        try:
            emergency = EmergencyPhysicianAgent(llm_client=None, tools=tools).run(context, [triage])
            timeline = _HandoffTimeline()
            timeline.record_agent_result(emergency, 0)
            local_llm = LlmClient(LlmConfig(api_key='synthetic-local-only', base_url=base+'/v1', model='fixture-no-model'))
            gp = GeneralPractitionerAgent(llm_client=local_llm, consultation_tool=IsolatedConsultation()).run(context, [triage, emergency])
            resource = next(x for x in emergency.data['tool_results'] if x['tool'] == 'resource_reservation')
            record = dict(resource_tool_result=resource,
                resource_http_attempts=sum(r['path']==RESOURCE for r in server.requests),
                readiness_update_request=next(r['body'] for r in server.requests if r['path']==UPDATE),
                agent_status=emergency.status, agent_confidence=emergency.confidence,
                agent_decisions=emergency.decisions,
                handoff_contracts=handoff_contract_payloads(emergency),
                timeline=timeline.events,
                gp_http_request=next(r['body'] for r in server.requests if r['path']==LLM),
                gp_llm_status=gp.data['llm_status'])
            self.observations[mode] = record
            return record
        finally:
            server.shutdown(); server.server_close(); thread.join()
    def assert_claimed_confirmation(self, record):
        self.assertEqual(record['agent_decisions']['emergency_resource_readiness'], 'confirmed')
        self.assertTrue(all('emergency_resource_readiness_confirmed' in c['reason'] for c in record['handoff_contracts']))
        decisions = [e for e in record['timeline'] if e['event_type']=='decision_made']
        self.assertEqual(decisions[0]['payload']['readiness'], 'confirmed')
    def test_explicit_unavailable_and_ready_are_indistinguishable_to_gp_prompt(self):
        ready, unavailable = self.observe('ready'), self.observe('unavailable')
        self.assertEqual(unavailable['readiness_update_request']['resourceReadinessStatus'], 'unavailable')
        self.assertEqual(unavailable['readiness_update_request']['reservedResources'], [])
        self.assert_claimed_confirmation(unavailable)
        self.assertNotEqual(ready['resource_tool_result'], unavailable['resource_tool_result'])
        self.assertEqual(ready['gp_http_request'], unavailable['gp_http_request'])
    def test_empty_response_promotes_missing_evidence_to_ready(self):
        record = self.observe('empty')
        self.assertEqual(record['resource_tool_result']['payload'], {})
        self.assertEqual(record['readiness_update_request']['resourceReadinessStatus'], 'ready')
        self.assertEqual(record['readiness_update_request']['reservedResources'], [])
        self.assert_claimed_confirmation(record)
    def test_503_preserved_in_tool_trace_but_omitted_from_gp_prompt(self):
        record = self.observe('503')
        self.assertEqual(record['resource_http_attempts'], 3)
        self.assertEqual(record['resource_tool_result']['status'], 'unavailable')
        self.assertEqual(record['readiness_update_request']['resourceReadinessStatus'], 'fallback_ready')
        self.assertTrue(record['readiness_update_request']['reservedResources'])
        self.assert_claimed_confirmation(record)
        trace = next(e for e in record['timeline'] if e.get('decision')=='resource_reservation')
        self.assertEqual(trace['payload']['status'], 'unavailable')
        prompt = json.dumps(record['gp_http_request'])
        self.assertIn('confirmed', prompt)
        self.assertNotIn('unavailable', prompt)
        self.assertNotIn('fallback_ready', prompt)
        self.assertNotIn('tool_results', prompt)

if __name__ == '__main__':
    unittest.main(verbosity=2)
