"""Verify report traceability and executable evidence, not its prose style."""
import hashlib,json,pathlib,re,unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
O=pathlib.Path(__file__).resolve().parents[1]
class Index(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a':self.links.append(a.get('href',''))
class ReportChecks(unittest.TestCase):
    def test_navigation_and_evidence_links(self):
        p=Index();p.feed((O/'restapi-uncertainty-research-2026-10-28.html').read_text())
        self.assertEqual(len(p.ids),len(set(p.ids)))
        for link in p.links:
            u=urlsplit(link)
            if u.scheme or u.netloc:continue
            if u.path:self.assertTrue((O/unquote(u.path)).is_file(),link)
            elif u.fragment:self.assertIn(u.fragment,p.ids)
    def test_frozen_source_hashes(self):
        rows=json.loads((O/'source-index.json').read_text());self.assertGreaterEqual(len(rows),40)
        for r in rows:self.assertEqual(hashlib.sha256((O/r['local']).read_bytes()).hexdigest(),r['sha256'],r['path'])
    def test_reported_smoke_counts(self):
        counts={'petclinic':3,'petclinic-extended':2,'petclinic-dates':1,'petclinic-versions':1,'petclinic-failures':2,'travel':6}
        for name,count in counts.items():
            text=(O/'evidence'/f'{name}-test.log').read_text()
            self.assertRegex(text,rf'Ran {count} tests? in ')
            self.assertTrue(text.rstrip().endswith('OK'),name)
        self.assertEqual(sum(counts.values()),15)
        rows=json.loads((O/'evidence/travel-upstream-tests.json').read_text())
        self.assertEqual(sum(int(r['tests']) for r in rows),118)
        self.assertTrue(all(int(r['failures'])==int(r['errors'])==int(r['skipped'])==0 for r in rows))
    def test_model_and_version_boundaries(self):
        q=json.loads((O/'evidence/quarkus-review.json').read_text())
        self.assertFalse(q['runtime']['tests_executed']);self.assertFalse(q['runtime']['real_model_called'])
        versions=json.loads((O/'evidence/petclinic-versions-results.json').read_text())
        self.assertEqual(len({x['sha'] for x in versions if x['kind']=='version_observation'}),2)
        travel=json.loads((O/'evidence/travel-results.json').read_text())
        self.assertTrue(any(x['kind']=='mcp' and x['request']['method']=='tools/call' for x in travel))
    def test_continued_real_runtime_evidence(self):
        # The earlier quarkus-review.json remains a historical, read-only snapshot.
        q=json.loads((O/'evidence/quarkus-continuation/summary.json').read_text())
        self.assertTrue(q['narration_live']['real_model_calls']>=2)
        self.assertEqual(q['status'],'complete')
        self.assertEqual(q['fight_adjusted_timeout']['registered_avro_kafka_event'],'pass')
        self.assertEqual(q['fight_adjusted_timeout']['real_mongo_roundtrip'],'pass')
        self.assertEqual(q['fallback_disabled_negative']['direct_http_status'],500)
        self.assertEqual(q['fallback_disabled_negative']['fight_http_status'],500)
        self.assertTrue(q['fight_default_timeout']['fixed_fallback_returned'])
        for group in ['surefire','failsafe']:
            self.assertEqual(q['narration_upstream_tests'][group]['failures'],0)
            self.assertEqual(q['narration_upstream_tests'][group]['errors'],0)
        t=json.loads((O/'evidence/travel-agent-continuation/summary.json').read_text())
        self.assertTrue(t['central_booking_and_cancellation_passed'])
        self.assertTrue(t['chat_history_restart_passed'])
        self.assertTrue(t['memory_missing_before_fix'])
        self.assertTrue(t['memory_present_after_fix'])
        before=(O/'evidence/travel-agent-continuation/baseline/central-baseline-tests.log').read_text()
        self.assertIn('FAILED (failures=1)',before)
        self.assertIn('retrieved memory is absent',before)
        after=(O/'evidence/travel-agent-continuation/fixed/central-fixed-tests.log').read_text()
        self.assertTrue(after.rstrip().endswith('OK'))
        events=json.loads((O/'evidence/travel-agent-continuation/fixed/travel-agent-results.json').read_text())
        observations=[x for x in events if x['kind']=='memory_prompt_observation']
        self.assertTrue(observations)
        self.assertTrue(any('----- MEMORY -----' in m and x['query'] in m for x in observations for m in x['system_messages']))
    def test_delivered_content_has_no_draft_placeholders(self):
        text=(O/'restapi-uncertainty-research-2026-10-28.html').read_text()
        for placeholder in ['TRAVEL_BOOKING_RESULT','TRAVEL_HISTORY_RESULT','TRAVEL_MEMORY_RESULT','QUARKUS_DATA_RESULT','CONTINUATION_COUNTS']:
            self.assertNotIn(placeholder,text)
        for old_claim in ['中央 Agent、AWS Bedrock、MongoDB Atlas 向量记忆和浏览器聊天未运行','未启动应用、未运行 Quarkus 测试','Quarkus：保留为机制对照，不计入运行成功']:
            self.assertNotIn(old_claim,text)
    def test_evidence_manifest(self):
        for r in json.loads((O/'evidence-sha256.json').read_text()):
            p=O/r['path'];self.assertTrue(p.is_file(),r['path'])
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),r['sha256'],r['path'])
if __name__=='__main__':unittest.main(verbosity=2)
