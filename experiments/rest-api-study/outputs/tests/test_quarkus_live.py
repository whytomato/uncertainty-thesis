"""Run real packaged Quarkus HTTP service against a real local OpenAI-compatible model.

Build rest-narration first. Set RESEARCH_JAVA25_HOME and optionally
QUARKUS_MODEL_BASE_URL (default http://127.0.0.1:11435/v1/),
QUARKUS_MODEL_NAME (default qwen3-vl:8b). No model replies are synthesized.
Known fallback semantic defect is explicitly marked expectedFailure.
"""
import json
import os
import pathlib
import re
import socket
import subprocess
import time
import unittest
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPO = ROOT / 'work/repos/heroes/rest-narration'
EVIDENCE = ROOT / 'work/evidence/quarkus-continuation'
JAVA = pathlib.Path(os.environ.get('RESEARCH_JAVA25_HOME', str(ROOT / 'work/runtime/jdk-25.0.5+8/Contents/Home'))) / 'bin/java'
PORT = 38487
BASE = f'http://127.0.0.1:{PORT}'
MODEL_URL = os.environ.get('QUARKUS_MODEL_BASE_URL', 'http://127.0.0.1:11435/v1/')
MODEL = os.environ.get('QUARKUS_MODEL_NAME', 'qwen3-vl:8b')
EVENTS = []
FIGHT = {'winnerName':'Doctor Moonpickle', 'winnerLevel':100,'winnerPowers':'Clever wordplay and harmless confetti','winnerTeam':'villains','loserName':'Captain Sunwaffle','loserLevel':10,'loserPowers':'Flying and making waffles','loserTeam':'heroes','location':{'name':'Maple Park','description':'A cheerful park hosting a friendly, nonviolent puzzle contest.'}}
SOURCE = (REPO / 'src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java').read_text()
FALLBACK = re.search(r'FALLBACK_NARRATION = """\n(.*?)""";', SOURCE, re.S).group(1)
FALLBACK = '\n'.join(line[4:] if line.startswith('    ') else line for line in FALLBACK.splitlines())


def record(kind, **data):
    EVENTS.append({'time':time.time(),'kind':kind, **data})
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / 'live-results.json').write_text(json.dumps(EVENTS, ensure_ascii=False, indent=2))


def request(method, path, body=None, timeout=300):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(BASE+path, data=data, method=method, headers={'Content-Type':'application/json'})
    start=time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            status,text=r.status,r.read().decode()
    except urllib.error.HTTPError as e:
        with e:status,text=e.code,e.read().decode()
    record('http', method=method,path=path,request=body,status=status,response=text,seconds=round(time.monotonic()-start,3))
    return status,text


class Application:
    def __init__(self, name, config):
        self.name,self.config=name,config
    def __enter__(self):
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            s.bind(('127.0.0.1',PORT))
        config={'quarkus.http.host':'127.0.0.1','quarkus.http.port':str(PORT),'quarkus.otel.enabled':'false','quarkus.langchain4j.openai.api-key':'local-only-unused','quarkus.langchain4j.openai.base-url':MODEL_URL,'quarkus.langchain4j.openai.chat-model.model-name':MODEL,'quarkus.langchain4j.openai.timeout':'240s','quarkus.langchain4j.openai.max-retries':'1','quarkus.langchain4j.openai.log-requests':'true','quarkus.langchain4j.openai.log-responses':'true',**self.config}
        cmd=[str(JAVA),'-Xms64m','-Xmx512m',*[f'-D{k}={v}' for k,v in config.items()],'-jar',str(REPO/'target/quarkus-app/quarkus-run.jar')]
        with (EVIDENCE/f'{self.name}.log').open('w') as out:
            self.p=subprocess.Popen(cmd,cwd=REPO,stdout=out,stderr=subprocess.STDOUT)
        record('process_start',name=self.name,pid=self.p.pid,command=cmd)
        try:
            end=time.monotonic()+120
            while time.monotonic()<end:
                if self.p.poll() is not None:
                    raise RuntimeError(f'{self.name} exited {self.p.returncode}; see log')
                try:
                    with urllib.request.urlopen(BASE+'/api/narration/hello',timeout=2) as r:
                        if r.status==200:
                            return self
                except OSError:
                    time.sleep(.5)
            raise RuntimeError(f'{self.name} did not become ready')
        except BaseException:
            self.__exit__(None,None,None)
            raise
    def __exit__(self,*unused):
        self.p.terminate()
        try:
            self.p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.p.kill();self.p.wait()
        record('process_stop',name=self.name,code=self.p.returncode)


class QuarkusLiveTests(unittest.TestCase):
    def test_01_real_model_http_narration(self):
        with Application('real-model', {'quarkus.langchain4j.openai.enable-integration':'true'}):
            status,hello=request('GET','/api/narration/hello')
            self.assertEqual((status,hello),(200,'Hello Narration Resource'))
            for index in range(2):
                status,narration=request('POST','/api/narration', FIGHT)
                self.assertEqual(status,200)
                self.assertNotEqual(narration.strip(),FALLBACK.strip(),'Model failed but HTTP endpoint returned its fixed fallback')
                self.assertIn(FIGHT['winnerName'],narration)
                self.assertIn(FIGHT['loserName'],narration)
                record('real_model_transport_checked',iteration=index,model=MODEL,base_url=MODEL_URL,note='Input names and non-fallback output verified. Winner meaning requires reading saved narration.')
            log=(EVIDENCE/'real-model.log').read_text()
            self.assertIn('/chat/completions',log)
            self.assertIn(MODEL,log)

    def test_02_real_provider_unavailable_fallback(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));closed_port=s.getsockname()[1]
        with Application('provider-unavailable',{'quarkus.langchain4j.openai.enable-integration':'true','quarkus.langchain4j.openai.base-url':f'http://127.0.0.1:{closed_port}/v1/','quarkus.langchain4j.openai.timeout':'2s'}):
            status,text=request('POST','/api/narration',FIGHT)
            self.assertEqual(status,200)
            self.assertEqual(text.strip(),FALLBACK.strip())
            record('known_defect_reproduced',defect='Provider connection failure becomes HTTP 200 fixed heroic victory even for villain winner',model_called_successfully=False)

    def test_03_default_disabled_integration(self):
        with Application('integration-disabled',{'quarkus.langchain4j.openai.enable-integration':'false'}):
            status,text=request('POST','/api/narration',FIGHT)
            self.assertEqual(status,200)
            self.assertEqual(text.strip(),FALLBACK.strip())
            record('disabled_profile_result',model_called=False)

class QuarkusFallbackContractTests(unittest.TestCase):
    def setUp(self):
        self.app=Application('known-semantic-defect',{'quarkus.langchain4j.openai.enable-integration':'false'})
        self.app.__enter__()
        self.addCleanup(self.app.__exit__,None,None,None)
        status,self.text=request('POST','/api/narration',FIGHT)
        self.assertEqual(status,200)
        self.assertEqual(self.text.strip(),FALLBACK.strip())

    @unittest.expectedFailure
    def test_fallback_does_not_fabricate_hero_victory(self):
        # Only this semantic assertion is an expected failure. Setup/startup errors
        # remain real errors, so environmental faults cannot masquerade as the bug.
        self.assertNotIn('clear victory for the forces of good',self.text.lower(),
                         'Known upstream fallback fabricates heroic victory for an explicitly villain-winning input')


if __name__=='__main__':
    unittest.main(verbosity=2)
