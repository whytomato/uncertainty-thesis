"""First-delete prediction on four independent new files; never use the delete response as input."""
import json
import os
from pathlib import Path
import sys
import unittest


@unittest.skipUnless(os.environ.get('RUN_ONYX_FIRST_DELETE') == '1', 'requires the Onyx lab')
class FirstDelete(unittest.TestCase):
    def test_reference_predicts_first_delete(self):
        root = Path(os.environ['TEN_SYSTEM_ROOT']) / 'systems' / 'onyx'
        sys.path.insert(0, str(root))
        from run import Stack, SUL
        dest = Path(os.environ['OUTCOME_EVIDENCE'])
        dest.mkdir(exist_ok=False)
        rt = Stack(dest)
        self.addCleanup(rt.close)
        rt.start()
        s = SUL(dest, rt)
        self.addCleanup(s.close)
        s.phase = 'held-out-first-delete'
        for keep in [False, True, True, False]:
            s.pre()
            s.step('upload')
            other = s.call('POST', '/user/projects/create?name=Other-' + s.tag)['id']
            route = f'/user/projects/{other}/files/{s.fid}'
            s.call('POST', route)
            s.step('unlink')
            if not keep:
                s.call('DELETE', route)
            before = s.snapshot()
            members = s.call('GET', f'/user/projects/files/{other}')
            retained = any(file['id'] == s.fid for file in members)
            self.assertEqual(retained, keep)
            self.assertEqual(before, dict(selected_file_exists=True, selected_file_status='COMPLETED', selected_linked=False))
            # Save prediction before submitting this file's first physical deletion.
            row = dict(file=s.fid, other=other, primary=s.pid, before=before, other_lists_file=retained, predict_exists=retained)
            with (dest/'predictions.jsonl').open('a') as f:
                f.write(json.dumps(row)+'\n')
            answer = json.loads(s.step('delete_file'))
            with (dest/'probe.jsonl').open('a') as f:
                f.write(json.dumps(dict(**row, result=answer))+'\n')
            self.assertEqual(answer['observed']['selected_file_exists'], retained)
            self.assertEqual(answer['has_associations'], retained)
            s.post()


if __name__ == '__main__':
    unittest.main()
