from pathlib import Path
import hashlib,json,re,shutil,subprocess,zipfile
out=Path('outputs');work=Path('work')
follow=json.loads((work/'evidence/petclinic-retry-followup-results.json').read_text())
observation=next(e for e in follow if e['kind']=='retry_observation')
count=observation['final_owner_count'];ids=observation['owner_ids']
log=(work/'evidence/petclinic-retry-followup-test.log').read_text()
assert 'Ran 2 tests' in log
passed=2 if '\nOK' in log else 1
for name in ['aks-recovery','petclinic-retry-followup']:
 for suffix in ['-test.log','-results.json']:
  shutil.copy2(work/f'evidence/{name}{suffix}',out/f'evidence/{name}{suffix}')
for source,dest in [('petclinic-genai-service.log','petclinic-retry-followup-genai.log'),('petclinic-customers-service.log','petclinic-retry-followup-customers.log'),('petclinic-api-gateway.log','petclinic-retry-followup-gateway.log'),('ollama-retry.log','ollama-retry.log')]:
 shutil.copy2(work/'evidence'/source,out/'evidence'/dest)
if count==0:
 result='随后两次相同的新增主人请求均在约 10 秒后得到 503；第二次响应后继续查询 240 秒，未查到新增记录，重试验收失败。这个结果说明观察窗口内没有完成写入，不能证明后台已取消，也不能据此判断是否会重复写入。'
elif count>1:
 result=f'随后两次相同的新增主人请求均返回 503；继续查询后发现 {count} 条主人记录（ID：{ids}），恰好一条记录的验收失败，本次复现了重复写入。'
else:
 result=f'随后两次相同的新增主人请求均返回 503；第二次响应后查询 240 秒，发现 1 条主人记录（ID：{ids}）。窗口内数量断言通过，但尚不能排除迟到写入，不能据此宣称重试具备幂等性。'
text='<p>调整实验顺序后，先单独停止、重启 Customers，网关从 500 恢复到 200，主人 ID 6 可正常读取。'+result+'</p><p><a href="evidence/petclinic-retry-followup-test.log">复测日志</a> · <a href="evidence/petclinic-retry-followup-results.json">两次请求与写入查询</a> · <a href="evidence/petclinic-retry-followup-genai.log">GenAI 日志</a>。首轮两项失败／错误与本次复测分别保留，不合并成独立场景。</p>'
p=out/'build_report.py';s=p.read_text().replace('<!-- PETCLINIC_FOLLOWUP -->',text)
s=s.replace('本轮继续增加数据库、队列和重试实验，结果见下表。',f'本轮新增 5 个场景，最近一次执行为 {3+passed} 项通过、{2-passed} 项未通过；另保留 Petclinic 首轮 2 项失败／错误记录。')
p.write_text(s)
subprocess.run(['python3',str(out/'build_report.py')],check=True)
nav=subprocess.run(['python3',str(out/'tests/test_report_navigation.py')],capture_output=True,text=True,check=True)
(out/'report-navigation-check.log').write_text(nav.stdout+nav.stderr)
links=int(re.search(r'and (\d+) local links',nav.stdout)[1])
v=json.loads((out/'validation.json').read_text())
v.update({'local_navigation_and_evidence_links_checked':links,'fixed_source_references':76,'business_tests':20,'passed':17+passed,'failed':3-passed,'counting_basis':'20 distinct scenarios using latest executions; 2 superseded Petclinic first-attempt executions retained separately','new_scenarios':5,'new_passed':3+passed,'new_failed':2-passed,'retained_first_attempts':{'executions':2,'failures':1,'errors':1,'directory':'evidence/petclinic-retry-first-attempt'},'new_retry_owner_count':count,'new_retry_owner_ids':ids})
v['failures']=['AKS browser Completed disagrees with database Processing=1']+(['Petclinic retry failed to leave exactly one owner in the observation window'] if passed==1 else [])
v.pop('failure',None)
v['prose_revision']={'date':'2026-10-21','pages':10,'skill':'humanizer-chinese','audit':'prose-validation.json','navigation_check':f'10 pages, {links} local links passed','business_tests_rerun':True}
(out/'validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
for name in ['build_report.py','system_details.py','collect_sources.py']:
 shutil.copy2(out/name,work/name)
files=[p for p in out.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name not in ['research-evidence.zip','evidence-sha256.json']]
manifest={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(out/'evidence-sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(out/'research-evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[out/'evidence-sha256.json']:z.write(p,str(p.relative_to(out)))
with zipfile.ZipFile(out/'research-evidence.zip') as z:
 assert z.testzip() is None
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
print(json.dumps({'new_passed':3+passed,'new_failed':2-passed,'owners':count,'local_links':links,'packaged_files':len(files)+1},ensure_ascii=False))
