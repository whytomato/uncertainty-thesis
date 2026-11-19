import json
import os
from pathlib import Path
import sys
import time
import unittest
import subprocess
import urllib.request

@unittest.skipUnless(os.environ.get('RUN_WEKNORA_OUTCOME')=='1','requires WeKnora lab')
class WeKnoraOutcome(unittest.TestCase):
    def test_document_availability(self):
        sys.path.insert(0,str(Path(os.environ['TEN_SYSTEM_ROOT'])/'systems/weknora'))
        from run import Stack, SUL
        dest=Path(os.environ['OUTCOME_EVIDENCE'])
        dest.mkdir(parents=True,exist_ok=False)
        from lab_embedding import start_embedding
        start_embedding(self,dest)
        rt=Stack(dest)
        self.addCleanup(rt.close)
        rt.start()
        s=SUL(dest,rt)
        self.addCleanup(s.close)
        s.phase='outcome-control'
        for i in range(2):
            s.pre()
            s.step('upload')
            body={'query':'What is the retrieval code for case '+s.case+'?','knowledge_base_ids':[s.kid],'disable_keywords_match':True,'match_count':5}
            def lookup():
                response=s.api('POST','/knowledge-search',body)
                return s.fact in json.dumps(response)
            before=lookup()
            s.step('delete_document')
            after=lookup()
            with (dest/'outcomes.jsonl').open('a') as f:
                f.write(json.dumps(dict(document=s.fid,before=before,after=after,final=s.snapshot()))+'\n')
            self.assertTrue(before)
            self.assertFalse(after)
            s.post()
if __name__=='__main__': unittest.main()
