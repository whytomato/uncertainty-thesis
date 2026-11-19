"""Replay actual HTTP/Mongo/Kafka/WebSocket observations, not simulated services."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class QuarkusChain(unittest.TestCase):
 def test_fights_correlate_across_persistence_message_and_consumed_totals(self):
  base=ROOT/'systems/quarkus';d=base/(base/'LATEST').read_text().strip()
  events=[json.loads(x) for x in (d/'events.jsonl').read_text().splitlines()]
  messages=[e for e in events if e['kind']=='message_read'];self.assertGreater(len(messages),10)
  self.assertEqual(len(messages),len({e['event']['id'] for e in messages}))
  totals={'heroWins':0,'villainWins':0};consumer=(d/'event-statistics.log').read_text()
  for message in messages:
   fight=message['event'];fid=fight['id'];qid=message['query_id']
   with self.subTest(fight_id=fid):
    api=[e for e in events if e['kind']=='http' and e['method']=='POST' and e['url'].endswith('/api/fights') and e['response']['id']==fid]
    self.assertEqual(len(api),1);self.assertEqual(api[0]['response']['winnerName'],fight['winnerName'])
    persisted=[r for e in events if e['kind']=='database_read' and e['query_id']==qid and e.get('database')=='MongoDB' for r in e['rows'] if r['_id']==fid]
    self.assertTrue(persisted);self.assertTrue(all(r['winnerName']==fight['winnerName'] and r['loserName']==fight['loserName'] for r in persisted))
    self.assertIn(fight['winnerTeam'],['heroes','villains']);totals['heroWins' if fight['winnerTeam']=='heroes' else 'villainWins']+=1
    stats=[e for e in events if e['kind']=='websocket_read' and e['url'].endswith('/stats/team') and e['correlated_fight_id']==fid]
    self.assertEqual(len(stats),1);self.assertEqual({k:stats[0]['response'][k] for k in totals},totals)
    self.assertEqual(stats[0]['response']['numberOfFights'],sum(totals.values()))
    self.assertTrue(any('[computeTeamStats] - Got message:' in line and fid in line for line in consumer.splitlines()))
 def test_real_narrations_name_persisted_fighters(self):
  base=ROOT/'systems/quarkus';d=base/(base/'LATEST').read_text().strip()
  events=[json.loads(x) for x in (d/'events.jsonl').read_text().splitlines()]
  narrations=[e for e in events if e['kind']=='http' and e['url'].endswith('/api/fights/narrate')]
  self.assertTrue(narrations)
  for e in narrations:
   self.assertEqual(e['status'],200);self.assertIn(e['request']['winnerName'],e['response']);self.assertIn(e['request']['loserName'],e['response'])
   self.assertLessEqual(len([p for p in e['response'].split('\n\n') if p.strip()]),4)
if __name__=='__main__':unittest.main()
