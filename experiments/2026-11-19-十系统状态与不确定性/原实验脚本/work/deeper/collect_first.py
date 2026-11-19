from collect import reads,raw,sha,evdir,dump
import json,shutil
d=raw/'onyx-first'
assert (raw/'onyx-first.log').read_text().strip().endswith('OK')
rs=reads(d/'probe.jsonl');ps=reads(d/'predictions.jsonl');es=reads(d/'events.jsonl')
assert len(rs)==len(set(r['file'] for r in rs))==4 and len({json.dumps(r['before'],sort_keys=True) for r in rs})==1
selected=[]
for p,r in zip(ps,rs,strict=True):
 assert p=={k:v for k,v in r.items() if k!='result'}
 fid=p['file']
 h,=[e for e in es if e.get('method')=='DELETE' and e['url'].endswith('/file/'+fid)]
 other=[e for e in es if e['event_id']<h['event_id'] and e.get('url','').endswith('/projects/files/'+str(p['other'])) and e.get('method')=='GET'][-1]
 association=any(x['id']==fid for x in other['response'])
 obs=[e for e in es if e['event_id']>h['event_id'] and e.get('query_id')==h['query_id'] and 'FROM user_file WHERE' in e.get('query','') and fid in e['query']][-1]
 remains=bool(json.loads(obs['rows']))
 assert association==p['predict_exists']==h['response']['has_associations']==remains==r['result']['observed']['selected_file_exists']
 selected.append(dict(ids=[other['event_id'],h['event_id'],obs['event_id']],query=h['query_id'],file=fid,lists=association,exists_after=remains))
dump('onyx-first-原始记录摘录.json',selected)
for name in ['predictions','probe']:shutil.copyfile(d/(name+'.jsonl'),evdir/('onyx-first-'+name+'.jsonl'))
dump('追加实验指纹.json',{p.name:sha(p) for p in [d/n for n in ['predictions.jsonl','probe.jsonl','events.jsonl','queries.jsonl','cleanup.json']]})
jar=raw/'quarkus/native/rest-fights/app/rest-fights-1.0.jar'
code=(raw/'fight-bytecode.txt').read_text()
assert code.count('java/util/Random.nextInt:')==2 and code.count('java/util/Random.nextBoolean:')==1
manifest=json.loads((raw/'quarkus/source-manifest.json').read_text())
assert next(x for x in manifest if x['path'].endswith('/app/rest-fights-1.0.jar'))['sha256']==sha(jar)
section=code[code.index('  boolean shouldHeroWin('):code.index('  io.quarkus.sample.superheroes.fight.Fight heroWonFight(') if '  io.quarkus.sample.superheroes.fight.Fight heroWonFight(' in code else code.index('java/util/Random.nextBoolean:')+280]
(evdir/'Quarkus-胜负规则字节码.txt').write_text('rest-fights-1.0.jar SHA-256 '+sha(jar)+'\n'+section)
