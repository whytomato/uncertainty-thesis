import hashlib
import json
import os
from pathlib import Path
import sys
import unittest
from decimal import Decimal

@unittest.skipUnless(os.environ.get('RUN_WRENAI_OUTCOME')=='1','requires Wren lab')
class WrenOutcome(unittest.TestCase):
    def test_save_correct_and_incorrect_supplied_sql(self):
        from lab_embedding import start_embedding
        root=Path(os.environ['TEN_SYSTEM_ROOT'])/'systems/wrenai'
        sys.path.insert(0,str(root))
        from run import Stack, SUL
        dest=Path(os.environ['OUTCOME_EVIDENCE'])
        dest.mkdir(exist_ok=False)
        start_embedding(self,dest)
        class SnapshotStack(Stack):
            def run(self,role,image,**kwargs):
                if role=='api':
                    files=kwargs['files']
                    snapshot=(root/'external-doc-index-response.txt').read_bytes()
                    metadata=json.loads((root/'external-doc-index-metadata.json').read_text())
                    if hashlib.sha256(snapshot).hexdigest()!=metadata['sha256']:
                        raise ValueError('documentation snapshot digest mismatch')
                    utils=files['/src/utils.py'].decode()
                    start=utils.index("    response = requests.get(base + '/llms.md'")
                    end=utils.index('\n',utils.index('    return parse_index(response.text, base)',start))
                    replacement=f"    if base + '/llms.md' != {metadata['url']!r}: raise ValueError('Unexpected doc URL')\n    with open('/app/doc-index.md') as document: return parse_index(document.read(), base)"
                    files['/src/utils.py']=(utils[:start]+replacement+utils[end:]).encode()
                    files['/app/doc-index.md']=snapshot
                    (dest/'doc-source.json').write_text(json.dumps(metadata))
                return super().run(role,image,**kwargs)
        rt=SnapshotStack(dest)
        self.addCleanup(rt.close)
        rt.start()
        s=SUL(dest,rt)
        self.addCleanup(s.close)
        s.phase='outcome-control'
        s.pre()
        question='What is the total amount of paid orders? Exclude cancelled orders.'
        source=root/(root/'LATEST').read_text().strip()/'events.jsonl'
        candidates=[]
        for e in map(json.loads,source.read_text().splitlines()):
            resp=e.get('response')
            if isinstance(resp,dict):
                task=(resp.get('data') or {}).get('askingTask')
                if task and task.get('candidates'):
                    candidates=task['candidates']
                    break
        good=candidates[0]['sql']
        self.assertIn('WHERE',good.upper())
        # Intervene on the filter only. Both SQLs use the explicit supplied-SQL entry.
        bad=good[:good.upper().index('WHERE')].rstrip()
        truth=Decimal(str(s.sql("SELECT sum(amount) AS v FROM orders WHERE status='paid'",'research')[0]['v']))
        for sql,should_match in [(good,True),(bad,False)]:
            result=s.gql('mutation($d:PreviewSQLDataInput){previewSql(data:$d)}',{'d':{'sql':sql,'limit':10,'dryRun':False}})['previewSql']
            value=Decimal(str(result['data'][0][0]))
            thread=s.gql('mutation($d:CreateThreadInput!){createThread(data:$d){id}}',{'d':{'question':question,'sql':sql}})['createThread']['id']
            rows=s.sqlite('SELECT sql FROM thread_response WHERE thread_id='+str(thread))
            with (dest/'outcomes.jsonl').open('a') as f:
                f.write(json.dumps(dict(match=value==truth,total=str(value),truth=str(truth),thread=thread,persisted=rows==[{'sql':sql}],sql=sql))+'\n')
            self.assertEqual(rows,[{'sql':sql}])
            self.assertEqual(value==truth,should_match)
if __name__=='__main__':unittest.main()
