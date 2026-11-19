"""Original OTel MCP registration over loopback HTTP, plus LangChain tool wrapper.

Synthetic backend, no live model or real commerce infrastructure. The wrapper
operation matches Agent.get_tool_list; the full Agent.run_agent is not executed.
"""
import asyncio
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
from threading import Thread
from http.server import ThreadingHTTPServer
import unittest

sys.dont_write_bytecode=True
os.environ['NO_PROXY']='127.0.0.1,localhost'
os.environ['LANGSMITH_TRACING']='false'
os.environ['LANGCHAIN_TRACING_V2']='false'
from fastmcp import Client
from langchain.tools import tool
from pydantic import ValidationError
import uvicorn
from otel_agent_tools_smoke import Backend

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'work/repos/opentelemetry-demo'
SHA='572e6503869b5d483821b6e38821fc5fc98cdf8d'

class FrameworkSmoke(unittest.IsolatedAsyncioTestCase):
    observations={}
    @classmethod
    def setUpClass(cls):
        assert subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()==SHA
        replay=Path(tempfile.mkdtemp(prefix='otel-framework-',dir=ROOT/'work/replays'))
        dest=replay/'src/mcp_server';dest.mkdir(parents=True)
        cls.hashes={}
        for file in ['src/shared/tools.py','src/mcp/src/mcp_server/astronomy_shop_mcp_server.py']:
            raw=(REPO/file).read_bytes()
            assert raw==subprocess.check_output(['git','-C',str(REPO),'show',f'{SHA}:{file}'])
            shutil.copyfile(REPO/file,dest/Path(file).name)
            cls.hashes[file]=hashlib.sha256(raw).hexdigest()
        sys.path.insert(0,str(replay))
        from src.mcp_server.astronomy_shop_mcp_server import AstronomyShopMcp
        from src.mcp_server import tools
        cls.original_server=AstronomyShopMcp
        cls.original_tools=tools
    @classmethod
    def tearDownClass(cls):
        (ROOT/'work/evidence/otel-framework-results.json').write_text(json.dumps(dict(
            sha=SHA,source_hashes=cls.hashes,
            versions={n:importlib.metadata.version(n) for n in ['fastmcp','mcp','langchain','langchain-core','httpx','uvicorn']},
            scope='Original MCP registration and shared tool source; real loopback Streamable HTTP. LangChain tool() wrapper matches Agent construction, not full Agent loop. Backend is synthetic; no model inference.',
            observations=cls.observations),ensure_ascii=False,indent=2))
    async def asyncSetUp(self):
        self.backend=ThreadingHTTPServer(('127.0.0.1',0),Backend)
        self.backend.mode='checkout_success';self.backend.calls=0;self.backend.synthetic_commits=0
        self.backend_thread=Thread(target=self.backend.serve_forever,daemon=True);self.backend_thread.start()
        self.original_tools.BASE_URL=f'127.0.0.1:{self.backend.server_port}'
        self.mcp_instance=self.original_server()
        app=self.mcp_instance.mcp.http_app()
        self.socket=socket.socket();self.socket.bind(('127.0.0.1',0));self.socket.listen(128)
        self.mcp_port=self.socket.getsockname()[1]
        self.web=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=self.mcp_port,log_level='error',access_log=False))
        self.web_task=asyncio.create_task(self.web.serve(sockets=[self.socket]))
        for _ in range(200):
            if self.web.started:break
            if self.web_task.done():await self.web_task
            await asyncio.sleep(.025)
        self.assertTrue(self.web.started,'MCP HTTP server failed to start')
    async def asyncTearDown(self):
        self.web.should_exit=True
        await asyncio.wait_for(self.web_task,10)
        self.socket.close()
        await asyncio.to_thread(self.backend.shutdown)
        self.backend.server_close();self.backend_thread.join()
    async def compare(self, mode, args):
        self.backend.mode=mode
        wrapped=tool(self.original_tools.checkout)
        try:
            message=await wrapped.ainvoke({'name':'checkout','args':args,'id':'synthetic-tool-call','type':'tool_call'})
            langchain={'message':message.model_dump(mode='json')}
        except ValidationError as error:
            langchain={'exception':type(error).__name__,'errors':[{'type':e['type'],'loc':list(e['loc'])} for e in error.errors()]}
        async with Client(f'http://127.0.0.1:{self.mcp_port}/mcp') as client:
            discovered=await client.list_tools()
            self.assertIn('checkout',[t.name for t in discovered])
            response=await client.call_tool_mcp('checkout',args)
            mcp=response.model_dump(mode='json',by_alias=True)
        record={'langchain':langchain,'mcp':mcp,'backend_requests':self.backend.calls,'synthetic_commits':self.backend.synthetic_commits}
        self.observations[mode]=record
        return record
    async def test_http_500_is_returned_as_success_with_error_text(self):
        r=await self.compare('checkout_500',{'checkout_person':{'userId':'synthetic-user'}})
        self.assertEqual(r['langchain']['message']['status'],'success')
        self.assertIn('HTTP 500',r['langchain']['message']['content'])
        self.assertFalse(r['mcp']['isError'])
        self.assertIn('HTTP 500',r['mcp']['content'][0]['text'])
        self.assertEqual(r['backend_requests'],2)
    async def test_response_loss_remains_nominal_success_and_unknown_business_state(self):
        r=await self.compare('drop_after_accept',{'checkout_person':{'userId':'synthetic-user'}})
        self.assertEqual(r['langchain']['message']['status'],'success')
        self.assertFalse(r['mcp']['isError'])
        self.assertIn('Error while performing checkout',r['mcp']['content'][0]['text'])
        self.assertEqual(r['synthetic_commits'],2) # one independent call per wrapper
    async def test_successful_backend_has_success_status_and_order_content(self):
        r=await self.compare('checkout_success',{'checkout_person':{'userId':'synthetic-user'}})
        self.assertEqual(r['langchain']['message']['status'],'success')
        self.assertFalse(r['mcp']['isError'])
        self.assertIn('synthetic-order-1',r['mcp']['content'][0]['text'])
    async def test_missing_arguments_are_detected_before_backend_call(self):
        r=await self.compare('missing_arguments',{})
        self.assertEqual(r['langchain']['exception'],'ValidationError')
        self.assertTrue(r['mcp']['isError'])
        self.assertEqual(r['backend_requests'],0)

if __name__=='__main__':unittest.main(verbosity=2)
