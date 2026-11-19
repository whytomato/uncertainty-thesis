"""Run with the archived ten-system venv and TEN_SYSTEM_ROOT set to its delivery."""
import json
import os
from pathlib import Path
import sys
import time
import unittest

@unittest.skipUnless(os.environ.get('RUN_IMMICH_OUTCOME') == '1', 'requires Immich lab')
class ImmichOutcome(unittest.TestCase):
    def test_search_and_link(self):
        sys.path.insert(0, str(Path(os.environ['TEN_SYSTEM_ROOT']) / 'systems/immich'))
        from run import Stack, SUL
        dest = Path(os.environ['OUTCOME_EVIDENCE'])
        dest.mkdir(parents=True, exist_ok=False)
        rt = Stack(dest)
        self.addCleanup(rt.close)
        rt.start()
        s = SUL(dest, rt)
        self.addCleanup(s.close)
        s.phase = 'outcome-control'
        for repeat in range(3):
            s.pre()
            user = s.http
            def pause(flag):
                s.http = s.admin
                try:
                    result = s.call('PUT', '/queues/smartSearch', {'isPaused': flag})
                    self.assertEqual(result['isPaused'], flag)
                finally:
                    s.http = user
            pause(True)
            uploaded = s.call('POST', '/assets', data=s.meta, files={'assetData': ('square.png', s.pic, 'image/png')})
            s.aid = uploaded['id']
            self.assertEqual(uploaded['status'], 'created')
            control_album = s.call('POST', '/albums', {'albumName': 'direct control'})['id']
            def search_and_select():
                result = s.call('POST','/search/smart',{'query':'red square','page':1,'size':20})
                selected = [x['id'] for x in result['assets']['items'] if x['id']==s.aid]
                if selected:
                    s.call('PUT', '/albums/'+s.album+'/assets', {'ids':selected})
                return bool(selected)
            before = s.snapshot()
            early = search_and_select()
            early_state = s.snapshot()
            s.call('PUT', '/albums/'+control_album+'/assets', {'ids':[s.aid]})
            direct = s.sql(f'''SELECT "assetId" FROM album_asset WHERE "albumId"='{control_album}' ''', 'immich')
            direct_member = any(x['assetId']==s.aid for x in direct)
            pause(False)
            deadline = time.monotonic()+300
            while not s.snapshot()['embedding_persisted']:
                if time.monotonic() > deadline:
                    self.fail('embedding did not become observable')
                time.sleep(1)
            late = search_and_select()
            after = s.snapshot()
            with (dest/'outcomes.jsonl').open('a') as f:
                f.write(json.dumps(dict(repeat=repeat,asset=s.aid,before=before,early=early,early_state=early_state,direct_member=direct_member,late=late,after=after))+'\n')
            self.assertTrue(before['selected_asset_exists'])
            self.assertFalse(before['embedding_persisted'])
            self.assertFalse(early)
            self.assertFalse(early_state['album_linked'])
            self.assertTrue(direct_member)
            self.assertTrue(late)
            self.assertTrue(after['album_linked'])
            s.post()
if __name__=='__main__':
    unittest.main()
