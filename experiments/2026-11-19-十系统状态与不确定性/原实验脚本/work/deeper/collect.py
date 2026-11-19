"""Verify observations against primary events. Export only business evidence."""
from pathlib import Path
import json, hashlib, collections, shutil
from makegraphs import M, raw, out, old, reads, base

evdir=out/'证据';evdir.mkdir(exist_ok=True)
def dump(name,obj):
    (evdir/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1))
def canonical(o):return json.dumps(o,sort_keys=True,ensure_ascii=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def output(s):
    a=s.get('output')
    if a is None:return {k:s[k] for k in ['status','events','exception']}
    return json.loads(a) if isinstance(a,str) else a
def row_source(e):
    return {k:e[k] for k in ['event_id','query_id','kind'] if k in e}
def collect():
 stats={}; manifest={};modelrecords={}
 for k,m in M.items():
    folder=raw/k
    assert (raw/(k+'.log')).read_text().strip().endswith('OK')
    rows=reads(folder/'probe.jsonl')
    raw_sources={w['source'] for e in m['edges'] for w in e['witnesses'].values()}
    slices={}; old_words=set(); counts={}
    for name in sorted(raw_sources):
        p=Path(name);seqs=reads(p);used={w['line'] for edge in m['edges'] for w in edge['witnesses'].values() if w['source']==name}
        old_words.update(tuple(s['input'] for s in q['steps']) for q in seqs)
        foldername=p.parent.name
        slices[foldername]={str(i):dict(phase=seqs[i-1]['phase'],steps=[{'input':s['input'],'output':output(s)} for s in seqs[i-1]['steps']]) for i in sorted(used)}
    modelrecords[k]=slices
    events=reads(folder/'events.jsonl') if (folder/'events.jsonl').exists() else []
    selected=[]
    if k in ['banking','eshop','petclinic']:
        queries=reads(folder/'queries.jsonl'); offset=0;words=[]; keys={(e['from'],e['input']):e for e in m['edges']}
        for j,q in enumerate(queries,1):
            state=next(s['id'] for s in m['states'] if not s['prefix'])
            word=[]
            for s in q['steps']:
                a=s['input'];v=output(s);edge=keys[state,a];r=rows[offset]
                assert (r['start'],r['action'],r['end'],r['actual'],r['match'])==(state,a,edge['to'],v,True)
                assert v==edge['output']
                word.append(a);state=edge['to'];offset+=1
            words.append(tuple(word))
            selected.append({'query_line':j,'word':word,'last_probe_line':offset})
        assert offset==len(rows) and len(words)==len(set(words))
        counts=dict(sequences=len(words),steps=offset,new_full_words=len(set(words)-old_words))
    elif k=='quarkus':
        http=[e for e in events if e.get('url','').endswith('/api/fights') and e.get('method')=='POST']
        assert len({canonical(e['request']) for e in http})==1 and len(set(r['fight'] for r in rows))==len(rows)
        scores=dict(heroWins=0,villainWins=0)
        for h,r in zip(http,rows,strict=True):
            fid=r['fight']; team=r['team']
            assert (h['response']['id'],h['response']['winnerTeam'])==(fid,team)
            msg,=[e for e in events if e['kind']=='message_read' and e['event']['id']==fid]
            mongo=next(e for e in events[events.index(h)+1:] if isinstance(e.get('rows'),list) and any(v.get('_id')==fid for v in e['rows']))
            entry,=[v for v in mongo['rows'] if v.get('_id')==fid]
            ws,=[e for e in events if e.get('correlated_fight_id')==fid and e.get('url','').endswith('/stats/team')]
            scores['heroWins' if team=='heroes' else 'villainWins']+=1
            assert msg['event']['winnerTeam']==entry['winnerTeam']==team
            assert scores==r['scores']=={key:ws['response'][key] for key in scores}
            selected.append(dict(ids=[e['event_id'] for e in [h,msg,mongo,ws]],fight=fid,team=team,scores=dict(scores)))
        dump('quarkus-request.json',http[0]['request']);counts=scores
    elif k=='immich':
        http=[e for e in events if e.get('url','').endswith('/search/smart')]
        for r,h in zip(rows,http,strict=True):
            i=events.index(h);fid=r['asset']; hit=any(a['id']==fid for a in h['response']['assets']['items'])
            db=events[i+3];assert 'FROM smart_search' in db['query'] and fid in db['query']
            assert hit==r['hit'] and bool(json.loads(db['rows']))==r['after_search']['embedding_persisted']
            album=events[i+(6 if hit else 5)]
            assert 'FROM album_asset' in album['query'] and any(a['assetId']==fid for a in json.loads(album['rows']))==r['album']
            selected.append(dict(ids=[h['event_id'],db['event_id'],album['event_id']],target=fid,hit=hit,post_search_embedding=r['after_search']['embedding_persisted'],album=r['album']))
        assert len({r['asset'] for r in rows})==12
    elif k=='weknora':
        hs=[e for e in events if e.get('url','').endswith('/knowledge-search')]
        for h,r in zip(hs,rows,strict=True):
            i=events.index(h); left,right=events[i-1],events[i+1]
            assert all(json.loads(x['rows'])[0]['id']==r['doc'] for x in [left,right])
            assert [json.loads(x['rows'])[0]['parse_status'] for x in [left,right]]==[r['before'],r['after']]
            chunks=[x for x in h['response']['data'] if x['knowledge_id']==r['doc'] and 'VAULT-' in x['content']]
            assert bool(chunks)==r['hit']
            selected.append(dict(ids=[left['event_id'],h['event_id'],right['event_id']],doc=r['doc'],matched_chunks=[x['content'] for x in chunks],before=r['before'],after=r['after']))
    elif k=='onyx':
        for r in rows:
            h=[e for e in events if e.get('method')=='DELETE' and e['url'].endswith('/file/'+r['file'])]
            assert [e['response']['has_associations'] for e in h]==[True,False]
            assert r['before']==r['mid'] and r['blocked']['observed']['selected_file_exists'] and not r['deleted']['observed']['selected_file_exists']
            selected.append(dict(ids=[e['event_id'] for e in h],file=r['file'],responses=[e['response'] for e in h]))
    elif k=='wrenai':
        from decimal import Decimal
        preview=[e for e in events if isinstance(e.get('response'),dict) and (e['response'].get('data') or {}).get('previewSql')]
        for h,r in zip(preview,rows,strict=True):
            v=h['response']['data']['previewSql']['data'][0][0];assert Decimal(v)==Decimal(r['value'])
            before=[e for e in events[:events.index(h)] if 'SELECT sum(amount) AS v FROM orders' in e.get('query','')][-1]
            assert Decimal(str(json.loads(before['rows'])[0]['v']))==Decimal(r['oracle'])
            assert r['sql'] in str(h['request']['variables']['d']['sql']) and (Decimal(v)==Decimal(r['oracle']))==r['match']
            selected.append(dict(ids=[before['event_id'],h['event_id']],stage=r['stage'],reported=v,oracle=r['oracle']))
        assert [r['match'] for r in rows]==[True,True,True,False,True,False]
    elif k=='aks-store':
        hs=[e for e in events if e.get('url','').endswith('/order/fetch')]
        assert len(hs)==2*len(rows)
        for j,r in enumerate(rows):
            a,b=hs[2*j:2*j+2]; assert a['response']==r['alone']==None and b['response']==r['together']
            assert [v['orderId'] for v in b['response']]==[r['other']] and r['other']!=r['target']
            selected.append(dict(ids=[a['event_id'],b['event_id']],target=r['target'],other=r['other'],listed=[v['orderId'] for v in b['response']]))
    elif k=='otel':
        for r in rows:
            fid=r['order'];invoice,=[e for e in events if 'sum(quantity)' in e.get('query','') and fid in e['query']]
            resp,=[e for e in events if e.get('url','').split('?')[0].endswith('/checkout') and e['response'].get('orderId')==fid]
            n=int(invoice['rows']);assert n==(1 if r['clear_and_add'] else r['n'])
            assert r['end']['observed']['completed_orders']=='1' and r['end']['observed']['cart_quantity']=='0' and r['before']['cart_quantity']=='2+'
            selected.append(dict(ids=[resp['event_id'],invoice['event_id']],order=fid,quantity=n))
    else:raise KeyError(k)
    stats[k]=dict(records=len(rows),**counts)
    dump(k+'-原始记录摘录.json',selected)
    shutil.copyfile(folder/'probe.jsonl',evdir/(k+'-probe.jsonl'))
    manifest[k]={p.name:sha(p) for p in [folder/f for f in ['probe.jsonl','queries.jsonl','events.jsonl','raw.jsonl','http.jsonl','cleanup.json','runtime.json','source-manifest.json','doc-source.json']] if p.exists()}
    manifest[k]['旧模型来源']={name:sha(Path(name)) for name in raw_sources}
 dump('模型转移见证.json',modelrecords);dump('实测计数.json',stats);dump('源文件指纹.json',manifest)
 dump('上轮业务对照.json',{k:old[k]['records'] for k in ['petclinic','eshop','banking','immich','wrenai']})
if __name__=='__main__':collect()
