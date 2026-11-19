"""Original OTel shared Agent/MCP tools against real synthetic loopback HTTP.

Only the Python HTTP tool layer runs. No Agent model, production backend,
payment, Kafka, LangChain or MCP transport is executed.
"""
import asyncio
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import unittest

sys.dont_write_bytecode = True
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT/'work/repos/opentelemetry-demo'
SHA = '572e6503869b5d483821b6e38821fc5fc98cdf8d'
FILE = 'src/shared/tools.py'

class Backend(BaseHTTPRequestHandler):
    def reply(self, code, body):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        if body is not None:
            self.wfile.write(json.dumps(body).encode())
    def do_GET(self):
        self.server.calls += 1
        if self.server.mode == 'cart_unavailable':
            self.reply(503, {'reason': 'synthetic-inventory-dependency-down'})
        else:
            self.reply(200, {'items': []})
    def do_POST(self):
        self.server.calls += 1
        json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.server.mode in {'drop_before_accept', 'drop_after_accept'}:
            if self.server.mode == 'drop_after_accept':
                self.server.synthetic_commits += 1
            self.connection.shutdown(socket.SHUT_RDWR)
            self.connection.close()
            self.close_connection = True
        elif self.server.mode == 'checkout_500':
            self.reply(500, {'reason': 'synthetic-shipping-timeout-after-payment'})
        else:
            self.reply(200, {'order': {'orderId': 'synthetic-order-1'}})
    def do_DELETE(self):
        self.server.calls += 1
        self.rfile.read(int(self.headers['Content-Length']))
        self.reply(204, None)
    def log_message(self, *args):
        pass

class ToolBoundarySmoke(unittest.TestCase):
    observations = {}
    @classmethod
    def setUpClass(cls):
        assert subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()==SHA
        raw=(REPO/FILE).read_bytes()
        assert raw==subprocess.check_output(['git','-C',str(REPO),'show',f'{SHA}:{FILE}'])
        cls.source_hash=hashlib.sha256(raw).hexdigest()
    @classmethod
    def tearDownClass(cls):
        import httpx
        (ROOT/'work/evidence/otel-agent-tool-results.json').write_text(json.dumps(dict(
            repository_sha=SHA,source_file=FILE,source_sha256=cls.source_hash,httpx_version=httpx.__version__,
            scope='Original tool functions, real loopback HTTP, synthetic backend behavior. No actual checkout business service, model, LangChain or MCP transport.',
            observations=cls.observations),ensure_ascii=False,indent=2))
    def invoke(self, mode, method, *args):
        server=ThreadingHTTPServer(('127.0.0.1',0),Backend)
        server.mode,server.calls,server.synthetic_commits=mode,0,0
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        os.environ['APPLICATION_ENDPOINT']=f'127.0.0.1:{server.server_port}'
        spec=importlib.util.spec_from_file_location('original_otel_shared_tools',REPO/FILE)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        try:
            result=asyncio.run(getattr(module,method)(*args))
            record=dict(tool=method,mode=mode,result=result,result_type=type(result).__name__,
                        server_requests=server.calls,synthetic_commits=server.synthetic_commits)
            self.observations[mode]=record
            return record
        finally:
            server.shutdown();server.server_close();thread.join()
    def test_empty_cart_and_unavailable_are_distinguishable(self):
        empty=self.invoke('empty_cart','get_cart','synthetic-user')
        failed=self.invoke('cart_unavailable','get_cart','synthetic-user')
        self.assertEqual(empty['result'],{'items':[]})
        self.assertIsInstance(failed['result'],str)
        self.assertIn('503',failed['result'])
        self.assertNotIn('synthetic-inventory-dependency-down',failed['result'])
    def test_checkout_preserves_http_failure_body_but_appends_generic_advice(self):
        record=self.invoke('checkout_500','checkout',{'userId':'synthetic-user'})
        self.assertIn('HTTP 500',record['result'])
        self.assertIn('synthetic-shipping-timeout-after-payment',record['result'])
        self.assertIn('call add_to_cart first',record['result'])
        self.assertEqual(record['server_requests'],1)
    def test_lost_response_cannot_identify_remote_commit(self):
        before=self.invoke('drop_before_accept','checkout',{'userId':'synthetic-user'})
        after=self.invoke('drop_after_accept','checkout',{'userId':'synthetic-user'})
        self.assertEqual(before['synthetic_commits'],0)
        self.assertEqual(after['synthetic_commits'],1)
        self.assertEqual(before['result'],after['result'])
        self.assertTrue(after['result'].startswith('Error while performing checkout:'))
        self.assertEqual(before['server_requests'],1)
        self.assertEqual(after['server_requests'],1)
    def test_checkout_success_returns_original_json(self):
        record=self.invoke('checkout_success','checkout',{'userId':'synthetic-user'})
        self.assertEqual(record['result'],{'order':{'orderId':'synthetic-order-1'}})
    def test_delete_204_is_preserved_as_success(self):
        record=self.invoke('delete_204','empty_cart','synthetic-user')
        self.assertEqual(record['result']['status'],'success')
        self.assertEqual(record['server_requests'],1)

if __name__=='__main__':
    unittest.main(verbosity=2)
