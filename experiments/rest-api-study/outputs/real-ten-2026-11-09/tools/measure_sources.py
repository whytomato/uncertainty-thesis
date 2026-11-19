from pathlib import Path
import sys,json,subprocess,hashlib,time,collections,re
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'outputs/services-behavior-2026-11-04/tools'))
import audit_repository_scale as audit
product={
'gitea':('Git 托管与协作','repository / issue / comment / label / pull request','models/issues/issue.go'),
'vikunja':('任务与项目管理','project / task / subtask relation / label / team','pkg/models/tasks.go'),
'memos':('多人笔记与附件管理','user / space / memo / attachment / reaction','store/memo.go'),
'linkding':('书签与网页归档','user / bookmark / tag / shared bookmark / asset','bookmarks/models.py'),
'miniflux':('RSS 订阅阅读','user / category / feed / entry / enclosure','internal/storage/entry.go'),
'kanboard':('看板项目管理','project / column / swimlane / task / subtask / comment','app/Model/TaskCreationModel.php'),
'freshrss':('多用户 RSS 聚合阅读','user / category / feed / entry / reading state','app/Models/Entry.php'),
'navidrome':('音乐库与流媒体','user / library / media file / album / playlist / annotation','model/mediafile.go'),
'mealie':('食谱与家庭餐食管理','user / household / recipe / ingredient / meal plan / shopping list','mealie/db/models/recipe/recipe.py'),
'paperless':('文档管理与异步识别','document / tag / correspondent / document type / workflow / task','src/documents/models.py')}
manifest=json.loads((OUT/'evidence/source-manifest.json').read_text())
g=ROOT/'work/coverage-2026-11-09/repos/gitea'
manifest.insert(0,dict(system='gitea',repo='go-gitea/gitea',release='v1.25.5',source_path=str(g),commit=subprocess.check_output(['git','-C',str(g),'rev-parse','HEAD'],text=True).strip(),release_url='https://github.com/go-gitea/gitea/releases/tag/v1.25.5'))
result=[]
for r in manifest:
 root=Path(r['source_path']);counts=collections.Counter();files=[];filecounts=collections.Counter()
 for rel in filter(None,subprocess.check_output(['git','-C',str(root),'ls-files','-z']).decode().split('\0')):
  p=root/rel
  if not p.is_file():continue
  raw=p.read_bytes()
  try:t=raw.decode()
  except UnicodeError:continue
  if '\0' in t[:8000]:continue
  category=audit.classify(rel,t)
  if any(x in p.parts for x in ['testutil','fixtures','__snapshots__']) or any(x.startswith('tests_') for x in p.parts):category='test' if category!='other' else 'test_fixture'
  if rel.startswith(('app/Locale/','app/i18n/')):category='localization_resources'
  if r['system']=='kanboard' and rel.startswith('libs/'):category='excluded_dependency_or_generated'
  if rel.endswith('_pb.ts') or re.search(r'(?i)(@generated|code generated|automatically generated)',t[:500]):category='excluded_generated_or_minified'
  if rel.endswith('scalar.standalone.js'):category='excluded_dependency_or_generated'
  if r['system']=='freshrss' and any(rel.startswith('lib/'+x+'/') for x in ['simplepie','phpmailer','phpgt','marienfressinaud']):category='excluded_dependency_or_generated'
  if r['system']=='freshrss' and rel.startswith('p/scripts/') and category=='tools':category='non_test_source'
  if category=='non_test_source' and rel.startswith(('docs/','documentation/')):category='documentation_site_code'
  if category=='other' and p.suffix=='.tmpl':category='contract_template' if 'swagger' in p.parts else 'view_template'
  if p.suffix=='.proto':category='interface_contract'
  if category=='other':continue
  n=sum(bool(s.strip()) for s in t.splitlines());counts[category]+=n;filecounts[category]+=1
  files.append(dict(path=rel,category=category,nonblank_physical_lines=n,sha256=hashlib.sha256(raw).hexdigest()))
 name=r['system'];domain,entities,example=product[name]
 readmes=[p for p in [root/'README.md',root/'README.rst'] if p.exists()]
 r|={'measured_at':time.time(),'domain':domain,'business_entities':entities,'representative_source':example,'representative_source_exists':(root/example).exists(),'counts':dict(counts),'file_counts':dict(filecounts),'files':files,'readme':str(readmes[0]) if readmes else None,'eligibility':'candidate_product_not_runtime_accepted','reason':'独立发布的真实业务应用；代码量辅助描述复杂度，不以固定行数门槛替代业务与运行验收'}
 result.append(r);print(name,dict(counts),flush=True)
(OUT/'evidence/repository-scale.json').write_text(json.dumps({'method':'git tracked; nonblank physical lines include comments; tests/styles/views/tools/dependencies/generated/contracts separate; not logical SLOC','systems':result},ensure_ascii=False,indent=2))
