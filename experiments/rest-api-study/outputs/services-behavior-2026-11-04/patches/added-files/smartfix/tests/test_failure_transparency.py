"""Regression tests: dependency failures cannot become diagnoses or safety approvals."""
import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx
from fastapi import HTTPException
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from services.safety.guardrails import SmartFixGuardrailsEngine
from services.orchestrator.main import call_service_endpoint, extract_equipment_id
from services.llm.main import resolve_model, generate_response, LLMGenerateRequest

class FailureTransparencyTests(unittest.TestCase):
 def test_safety_verdict_must_be_exact(self):
  engine=SmartFixGuardrailsEngine()
  self.assertTrue(engine._parse_llama_guard_output('safe','test').passed)
  for text in ['', 'not safe', 'cannot determine safety']:
   with self.assertRaises(HTTPException) as caught:engine._parse_llama_guard_output(text,'test')
   self.assertEqual(502,caught.exception.status_code)
 def test_dependency_http_failure_propagates(self):
  async def check():
   transport=httpx.MockTransport(lambda request:httpx.Response(503,json={'detail':'unavailable'}))
   async with httpx.AsyncClient(transport=transport) as client:
    with self.assertRaises(HTTPException) as caught:
     await call_service_endpoint(client,'POST','http://dependency/safety','Safety',{})
    self.assertEqual(503,caught.exception.status_code)
    self.assertEqual(503,caught.exception.detail['trace']['http_code'])
  asyncio.run(check())
 def test_connection_failure_propagates(self):
  async def check():
   def fail(request):raise httpx.ConnectError('connection refused',request=request)
   async with httpx.AsyncClient(transport=httpx.MockTransport(fail)) as client:
    with self.assertRaises(HTTPException) as caught:
     await call_service_endpoint(client,'POST','http://dependency/safety','Safety',{})
    self.assertEqual(503,caught.exception.status_code)
  asyncio.run(check())

 def test_unknown_equipment_is_not_assigned_to_a_microwave(self):
  with self.assertRaises(HTTPException) as caught:extract_equipment_id('unidentified device')
  self.assertEqual(400,caught.exception.status_code)
 def test_selected_model_is_not_substituted(self):
  self.assertEqual('qwen:1.8b',resolve_model('qwen:1.8b'))
  with self.assertRaises(HTTPException):resolve_model('qwen-not-installed-or-supported')
 def test_truncated_provider_output_is_not_a_success(self):
  async def check():
   calls=[]
   def respond(request):
    calls.append(request)
    return httpx.Response(200,json={'response':'unfinished diagnosis', 'done_reason':'length','eval_count':250})
   client=httpx.AsyncClient(transport=httpx.MockTransport(respond))
   with patch('services.llm.main.httpx.AsyncClient',return_value=client):
    with self.assertRaises(HTTPException) as caught:
     await generate_response(LLMGenerateRequest(question='unit fixture',model='qwen2.5-coder:1.5b'))
    self.assertEqual(502,caught.exception.status_code)
    self.assertEqual(1,len(calls))
  asyncio.run(check())

if __name__=='__main__':unittest.main()

