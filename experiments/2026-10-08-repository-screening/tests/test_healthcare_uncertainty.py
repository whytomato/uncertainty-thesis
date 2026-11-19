"""Characterize the unchanged healthcare tool through a local HTTP boundary.

These are observations of the existing bug, not acceptance tests for a fix.
Run: python3 -m unittest discover -s tests -p 'test_*.py' -v
"""
import importlib.util
import json
import os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import unittest

SOURCE = Path(os.environ.get('HEALTHCARE_SOURCE', '/Users/whytomato/Desktop/healthcare'))
spec = importlib.util.spec_from_file_location('emergency_operations', SOURCE / 'app/tools/emergency_operations.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class Handler(BaseHTTPRequestHandler):
    reply = {}
    code = 200
    calls = 0

    def do_POST(self):
        type(self).calls += 1
        self.rfile.read(int(self.headers['Content-Length']))
        self.send_response(self.code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(self.reply).encode())

    def log_message(self, *args):
        pass


class HealthcareObservation(unittest.TestCase):
    def setUp(self):
        Handler.calls = 0
        Handler.reply = {}
        Handler.code = 200
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.tool = module.ResourceReservationTool(base_url=f'http://127.0.0.1:{self.server.server_port}')

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def invoke(self):
        return self.tool.run('research-synthetic', 'synthetic-patient', 'high', ['portable_monitor'])

    def test_explicit_unavailable_survives_payload_helper(self):
        Handler.reply = {'readinessStatus': 'unavailable', 'reservedResources': []}
        result = self.invoke()
        self.assertEqual(module.readiness_status_from_tool_result(result), 'unavailable')

    def test_empty_http_success_becomes_ready_without_evidence(self):
        result = self.invoke()
        self.assertEqual(result['payload'], {})
        self.assertEqual(module.readiness_status_from_tool_result(result), 'ready')

    def test_http_503_retries_then_fabricates_reserved_resources(self):
        Handler.code = 503
        result = self.invoke()
        self.assertEqual(Handler.calls, 3)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(result['payload']['readinessStatus'], 'fallback_ready')
        self.assertEqual(result['payload']['reservedResources'], ['portable_monitor'])


if __name__ == '__main__':
    unittest.main()
