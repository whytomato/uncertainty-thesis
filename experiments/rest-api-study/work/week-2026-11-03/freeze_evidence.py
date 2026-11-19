from pathlib import Path
import collections,hashlib,json,shutil,subprocess,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[2];W=ROOT/'work/week-2026-11-03';O=ROOT/'outputs/weekly-2026-11-03';E=O/'evidence'
for name in ['live-baseline-final','live-fixed-release','live-fixed','attempt-first-baseline']:
 shutil.copytree(W/name,E/name,dirs_exist_ok=True)
for name in ['live-baseline-final-test.log','live-fixed-release-test.log','live-fixed-test.log','attempt-first-baseline-test.log','source-facts-test.log','gateway-final-tests-build.log','build-baseline.log','mapping-comparison.json']:
 shutil.copyfile(W/name,E/name)
repos={'petclinic':ROOT/'work/repos/petclinic-current','travel':W/'travel-baseline','heroes':W/'heroes-current'}
counts={}
for name,repo in repos.items():
 data=json.loads((W/f'{name}-source-facts.json').read_text());shutil.copyfile(W/f'{name}-source-facts.json',E/f'{name}-source-facts.json')
 counts[name]={'java_files':len(data['files']),'facts':dict(collections.Counter(r['kind'] for r in data['facts'])),
   'mapping_roles':dict(collections.Counter(r['role'] for r in data['facts'] if r['kind']=='http_mapping')),'commit':data['repository_commit'],'parse_errors':data['parse_errors']}
 for row in data['files']:
  dst=E/'sources'/name/row['file'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(repo/row['file'],dst)
 extra=['LICENSE','pom.xml']
 if name=='petclinic':extra+=['spring-petclinic-api-gateway/src/main/resources/application.yml']
 if name=='heroes':extra+=['rest-fights/pom.xml','rest-fights/src/main/resources/openapi/openapi.yml','rest-fights/src/main/resources/application.properties','rest-narration/src/main/resources/application.properties']
 for rel in extra:
  src=repo/rel
  if src.is_file():
   dst=E/'sources'/name/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
unit=[]
for p in (W/'petclinic/spring-petclinic-api-gateway/target/surefire-reports').glob('TEST-*.xml'):
 r=ET.parse(p).getroot();unit.append({k:r.get(k) for k in ['name','tests','errors','failures','skipped','time']})
 dst=E/'gateway-surefire'/p.name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(p,dst)
observations={}
for label,folder in [('baseline','live-baseline-final'),('fixed','live-fixed-release')]:
 events=json.loads((E/folder/'events.json').read_text());observations[label]=[e for e in events if e['kind']=='verified']
summary={'report_date':'2026-11-03','live_baseline_commit':counts['petclinic']['commit'],
 'live_scope':'real Config, Customers, Visits and Gateway; real HSQLDB; static SimpleDiscoveryClient; transport proxy deliberately loses one successful POST response; no LLM this week',
 'live_cases_per_variant':4,'baseline_log':'live-baseline-final-test.log','fixed_log':'live-fixed-release-test.log',
 'observations':observations,'source_extraction':counts,'gateway_unit_tests':unit,'extractor_regression_tests':6,
 'mapping_comparison':json.loads((E/'mapping-comparison.json').read_text()),
 'probability_estimated':False,'sysml_model_generated':False}
(E/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
notes={
 'restler':'RESTler 从接口规范推断请求之间的生产者—消费者依赖，并利用执行反馈安排请求序列。本次借鉴的是依赖与运行证据结合的思路，没有运行 RESTler，也没有复现论文实验。',
 'schemathesis':'官方列出了状态码、内容类型、响应模式及跨请求资源可达性等检查。业务是否重复写入仍需具体业务状态断言。本次没有运行 Schemathesis。',
 'retry':'Gateway 可按方法、状态码或异常配置重试；重试会再次执行后续过滤器。文档页面为5.0系列当前补丁版5.0.4，本次jar为5.0.0，实际行为以本次HTTP及数据库记录为准。',
 'otel':'采样决定trace或span是否被处理和导出。因此，缺少某段追踪不能单独证明调用未发生；这是依据采样定义作出的推论。本周未部署OpenTelemetry Collector。',
 'javac':'JavacTask.parse返回语法树，analyze执行语义分析。本次只调用parse，输出语法事实和词法候选，不宣称解析了真实调用目标或传播关系。'}
for key,note in notes.items():
 p=E/f'research-{key}.json';d=json.loads(p.read_text());md=d.get('markdown','');meta=d.get('metadata',{})
 p.write_text(json.dumps({'read_date':'2026-11-03','url':meta.get('sourceURL'),'title':meta.get('title'),'fetched_status':meta.get('statusCode'),
  'cache_state':meta.get('cacheState'),'cached_at':meta.get('cachedAt'),'content_sha256':hashlib.sha256(md.encode()).hexdigest(),'research_note':note},ensure_ascii=False,indent=2))
print(json.dumps({'counts':counts,'unit_total':sum(int(x['tests']) for x in unit)},ensure_ascii=False))
