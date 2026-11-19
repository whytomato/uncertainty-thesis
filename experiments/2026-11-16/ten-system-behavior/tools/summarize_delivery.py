"""Summarize current evidence; distinguish new business validation and read supplements."""
import json,re,time
from pathlib import Path
from paged_report import counts
ROOT=Path(__file__).resolve().parents[1]
def main():
 inv=json.loads((ROOT/'inventory.json').read_text());assert len(inv['systems'])==10 and all(s['complete'] for s in inv['systems']);smoke=json.loads((ROOT/'evidence/smoke-results.json').read_text());assert smoke['passed'];c=counts(inv['systems'])
 tests=sum(int(re.search(r'Ran (\d+) tests?',Path(s['log']).read_text()).group(1)) for s in smoke['suites']);systems=[]
 for s in inv['systems']:
  r=s['current_validation'];item={'system':s['system'],'states':r['states'],'transitions':r['transitions'],'prior_validation_sequences':r['validation_sequences'],'prior_validation_steps':r['validation_steps'],'covered_transitions':s['verified_coverage'],'model_sha256':r['model_sha256'],'business_novel_sequences':s['business_novel_validation']['business_novel_sequences'] if 'business_novel_validation' in s else r['validation_sequences']}
  if 'supplemental_conformance' in s:item['supplemental_conformance']=s['supplemental_conformance']
  systems.append(item)
 out={'completed_at':time.time(),'complete_scopes':10,'scope_limit':'Published business scopes only; known-edge coverage is not complete-system equivalence','systems':systems,'totals':c,'default_regression_checks':tests,'all_default_checks_passed':True,'page_count':json.loads((ROOT/'evidence/report-pages.json').read_text())['page_count'],'svg_diagrams':len(list(ROOT.glob('systems/*/diagrams/*.svg')))+len(list((ROOT.parent/'eshop-uml-behavior/diagrams').glob('*.svg'))),'additional_eshop_full_stack_chains':4,'manually_added_states_or_edges':False,'immich_uncovered_edges':[],'reports_entry':'report.html','continuous_print':'report-print.html','environment_cleanup':'evidence/final-environment-cleanup.json','evidence_integrity_baseline':'content/editorial-baseline.json'}
 semantic=json.loads((ROOT/'evidence/behavior-semantic-audit.json').read_text())
 assert semantic['all_transitions_have_training_and_validation_witnesses'] and semantic['total_transitions']==sum(s['transitions'] for s in systems)
 out.update({'activity_scope':'Single-operation external precondition/action/result; full internal workflow not recovered','semantic_audit':'evidence/behavior-semantic-audit.json','transitions_with_training_and_validation_witnesses':semantic['total_transitions']})
 workflows=json.loads((ROOT/'evidence/workflow-audit.json').read_text())
 out.update({'activity_scope':'Whole reactive business activity from read-only projection of frozen behavior; per-operation diagrams are subordinate details; missing internal phases remain explicit','whole_activity_count':len(workflows['systems']),'whole_activity_audit':'evidence/workflow-audit.json','new_live_runs_this_report_revision':0,'all_internal_workflows_complete':False,'whole_activity_svg_count':len(list(ROOT.glob('systems/*/workflow/*.svg'))),'business_projection_states':sum(s['business_view_states'] for s in workflows['systems']),'business_projection_transitions':sum(s['business_view_transitions'] for s in workflows['systems'])})
 (ROOT/'delivery-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('Delivery:',c,'default checks',tests)
if __name__=='__main__':main()
