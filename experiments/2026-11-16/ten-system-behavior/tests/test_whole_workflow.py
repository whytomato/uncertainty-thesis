"""Verify whole-business activity semantics independently of the renderer."""
import copy,json,sys,unittest,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from workflow import replay,UML,XMI
from activity_views import load,rows
from business_projection import project
class WholeWorkflow(unittest.TestCase):
 def test_all_model_transitions_are_preserved_with_exact_routing_and_outputs(self):
  for base in (ROOT/'systems').iterdir():
   file=base/'workflow/activity-observed.json'
   if not file.exists():continue
   activity=json.loads(file.read_text());_,_,source,model,_=load(base.name)
   self.assertEqual(activity['source_sha256'],hashlib.sha256(source.read_bytes()).hexdigest())
   calls=[n for n in activity['nodes'] if n['type']=='CallBehaviorAction'];edges={(e['from'],e['input']):e for e in model['transitions']}
   self.assertEqual(len(calls),len(edges));self.assertEqual({(c['state'],c['action']) for c in calls},set(edges));self.assertFalse(any(n['type'].endswith('FinalNode') for n in activity['nodes']))
   for call in calls:
    edge=edges[call['state'],call['action']];self.assertEqual(call['output'],edge['output']);self.assertEqual(call['successor'],edge['to']);self.assertEqual(set(call['witnesses']),{'training','validation'})
    links=[f for f in activity['flows'] if f['source']==call['id']];self.assertEqual([f['target'] for f in links],['merge_'+edge['to']])
   self.assertEqual(len(activity['flows']),2*len(model['states'])+1+2*len(edges))
 def test_replay_all_real_sequences_through_activity_control_nodes(self):
  for item in json.loads((ROOT/'inventory.json').read_text())['systems']:
   name=item['system'];activity=json.loads((ROOT/'systems'/name/'workflow/activity-observed.json').read_text());business=json.loads((ROOT/'systems'/name/'workflow/activity.json').read_text());_,_,_,m,files=load(name);edges={(e['from'],e['input']):e for e in m['transitions']}
   for file in files:
    for query in rows(file):
     outputs,state=replay(activity,[s['input'] for s in query['steps']]);current=m['initial'];expected=[]
     for step in query['steps']:
      expected.append({k:step[k] for k in ['status','exception','events']} if name=='eshop' else json.loads(step['output']) if isinstance(step['output'],str) else step['output']);current=edges[current,step['input']]['to']
     self.assertEqual(outputs,expected);self.assertEqual(state,current)
     selected=[i for i,s in enumerate(query['steps']) if s['input'] not in business['projection']['hidden_reads']]
     got,_=replay(business,[query['steps'][i]['input'] for i in selected]);self.assertEqual(got,[expected[i] for i in selected])
 def test_unknown_requests_and_corrupted_routes_are_not_completed(self):
  a=json.loads((ROOT/'systems/immich/workflow/activity.json').read_text())
  with self.assertRaises(ValueError):replay(a,['invented_action'])
  broken=copy.deepcopy(a)
  for edge in broken['flows']:
   if edge['source']=='initial':edge['target']='choose_'+a['initial_model_state']
  with self.assertRaises(ValueError):replay(broken,['upload'])
 def test_read_projection_rejects_state_changes_and_ambiguous_business_results(self):
  m={'initial':'s0','states':[{'id':'s0','observation':{'exists':False}},{'id':'s1','observation':{'exists':True}}]}
  edge={'from':'s0','input':'observe','to':'s1','output':{},'witnesses':{}}
  with self.assertRaises(ValueError):project('example',m,[edge])
  m['states'][1]['observation']={'exists':False}
  a={'from':'s0','input':'act','to':'s0','output':{'ok':True},'witnesses':{}}
  b={'from':'s1','input':'act','to':'s1','output':{'ok':False},'witnesses':{}}
  with self.assertRaises(ValueError):project('example',m,[edge,a,b])
 def test_projection_preserves_all_reachable_business_choices_and_outputs(self):
  # Explore the finite product of original read-closure contexts and the derived
  # activity, including choices absent from recorded test words.
  for item in json.loads((ROOT/'inventory.json').read_text())['systems']:
   name=item['system'];_,_,_,raw,_=load(name);derived=json.loads((ROOT/'systems'/name/'workflow/business-model.json').read_text());reads=set(derived['projection']['hidden_reads']);actions={e['input'] for e in raw['transitions']}-reads
   def close(seed):
    result=set(seed)
    while True:
     enlarged=result|{e['to'] for e in raw['transitions'] if e['from'] in result and e['input'] in reads}
     if enlarged==result:return frozenset(result)
     result=enlarged
   pending=[(close([raw['initial']]),derived['initial'])];seen=set();lookup={(e['from'],e['input']):e for e in derived['transitions']}
   while pending:
    context,target=pending.pop()
    if (context,target) in seen:continue
    seen.add((context,target))
    for action in actions:
     candidates=[e for e in raw['transitions'] if e['from'] in context and e['input']==action];edge=lookup.get((target,action))
     self.assertEqual(bool(candidates),edge is not None,(name,context,action))
     if edge:
      self.assertEqual({json.dumps(e['output'],sort_keys=True) for e in candidates},{json.dumps(edge['output'],sort_keys=True)})
      pending.append((close([e['to'] for e in candidates]),edge['to']))
 def test_xmi_is_connected_and_matches_every_json_node_and_edge(self):
  for folder in (ROOT/'systems').glob('*/workflow'):
   a=json.loads((folder/'activity.json').read_text());root=ET.parse(folder/'activity.uml').getroot();ids=[e.attrib['{'+XMI+'}id'] for e in root.iter() if '{'+XMI+'}id' in e.attrib]
   self.assertEqual(len(ids),len(set(ids)));xmlnodes={n.attrib['{'+XMI+'}id']:n for n in root.iter('node')};self.assertEqual(set(xmlnodes),{n['id'] for n in a['nodes']})
   for e in root.iter('edge'):self.assertIn(e.attrib['source'],xmlnodes);self.assertIn(e.attrib['target'],xmlnodes)
   self.assertEqual(len(list(root.iter('edge'))),len(a['flows']))
   for n in a['nodes']:self.assertEqual(xmlnodes[n['id']].attrib['{'+XMI+'}type'],'uml:'+n['type'])
 def test_flow_gaps_and_report_explanations_are_persisted_and_not_called_complete(self):
  audit=json.loads((ROOT/'evidence/workflow-audit.json').read_text());self.assertEqual(len(audit['systems']),10);self.assertFalse(audit['all_internal_workflows_complete']);g=json.loads((ROOT/'content/workflow-guides.json').read_text())
  for item in audit['systems']:
   self.assertFalse(item['live_retest_this_revision']);self.assertFalse(item['internal_workflow_complete']);pair=item['business_pair_coverage'];self.assertEqual(len(pair['not_seen_in_validation']),pair['possible_in_model']-pair['validation'])
   for r in item['sources']:self.assertEqual(hashlib.sha256(Path(r['path']).read_bytes()).hexdigest(),r['sha256'])
   self.assertTrue(all(g[item['system']][key] for key in ['functions','precondition','walkthrough','reused','missing','uncertainty','plan']))
if __name__=='__main__':unittest.main()
