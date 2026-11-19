from pathlib import Path
import json,collections
O=Path(__file__).resolve().parents[1]
front={'gitea':['web_src/'],'vikunja':['frontend/'],'memos':['web/'],'linkding':['bookmarks/frontend/','bookmarks/static/'],'miniflux':['internal/ui/static/'],'kanboard':['assets/'],'freshrss':['p/scripts/','p/themes/'],'navidrome':['ui/'],'mealie':['frontend/'],'paperless':['src-ui/']}
rows=[]
for r in json.loads((O/'evidence/repository-scale.json').read_text())['systems']:
 groups=collections.Counter();languages=collections.Counter()
 for f in r['files']:
  if f['category']!='non_test_source':continue
  bucket='frontend_directory' if any(f['path'].startswith(p) for p in front[r['system']]) else 'remaining_service_and_shared_source'
  groups[bucket]+=f['nonblank_physical_lines'];languages[Path(f['path']).suffix]+=f['nonblank_physical_lines']
 rows.append({'system':r['system'],'groups':dict(groups),'by_extension':dict(languages),'frontend_prefixes':front[r['system']],'limit':'Directory grouping of the counted non-test source only, not an exact semantic backend or business-logic LOC measure.'})
(O/'evidence/code-complexity.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));print([(x['system'],x['groups']) for x in rows])
