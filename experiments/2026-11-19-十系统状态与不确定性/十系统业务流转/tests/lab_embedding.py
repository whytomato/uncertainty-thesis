import os
import subprocess
import json
import time
import urllib.request

def start_embedding(test, dest):
    log=(dest/'embedding.log').open('w')
    test.addCleanup(log.close)
    env=os.environ|{'OLLAMA_HOST':'127.0.0.1:47191','OLLAMA_MODELS':os.environ['LAB_MODEL_DIR']}
    server=subprocess.Popen(['/opt/homebrew/bin/ollama','serve'],env=env,stdout=log,stderr=log)
    def stop():
        if server.poll() is None:
            server.terminate()
            server.wait(timeout=25)
    test.addCleanup(stop)
    for i in range(50):
        if server.poll() is not None:
            test.fail('embedding process exited')
        try:
            with urllib.request.urlopen('http://127.0.0.1:47191/api/tags',timeout=1) as r:
                if any(m['name'].startswith('nomic-embed-text') for m in json.load(r)['models']):break
        except OSError:
            pass
        time.sleep(.2)
    else: test.fail('embedding model unavailable')
