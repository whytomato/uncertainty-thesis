"""Source diffs, actual image identities and HTTP observations; never collect environment secrets."""
from pathlib import Path
import json,subprocess,os,hashlib,shutil,datetime
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];W=ROOT/'work/services-behavior-2026-11-04'
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True)
def main():
 patches=OUT/'patches';patches.mkdir(exist_ok=True);rows=[]
 repos={p.name:p for p in (W/'repos').iterdir() if (p/'.git').exists()};repos.update({'quarkus':ROOT/'work/repos/heroes','travel':ROOT/'work/week-2026-11-03/travel-fixed'})
 for name,repo in sorted(repos.items()):
  diff=git(repo,'diff','HEAD','--');(patches/(name+'.patch')).write_text(diff)
  untracked=git(repo,'ls-files','--others','--exclude-standard').splitlines();included=[]
  for rel in untracked:
   p=repo/rel
   if p.suffix in ['.py','.yml','.yaml','.json','.md','.txt'] and p.stat().st_size<100000 and not any(k in p.name.lower() for k in ['secret','.env','credential']):
    dest=patches/'added-files'/name/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);included.append(str(dest.relative_to(OUT)))
  rows.append(dict(system=name,source_path=str(repo),commit=git(repo,'rev-parse','HEAD').strip(),branch=git(repo,'branch','--show-current').strip(),changes=git(repo,'diff','HEAD','--stat'),untracked=untracked,included_added_files=included,patch=name+'.patch',diff_sha256=hashlib.sha256(diff.encode()).hexdigest()))
 (patches/'index.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 snapshot=json.loads((OUT/'evidence/runtime-snapshot.json').read_text());images=[]
 for vm in ['travel-atlas','services-lab']:
  ids=sorted({c['image_id'] for c in snapshot['containers'] if c['vm']==vm})
  cmd=[str(ROOT/'work/runtime/lima/bin/limactl'),'shell','--workdir=/tmp',vm,'docker','image','inspect',*ids]
  r=subprocess.run(cmd,capture_output=True,text=True,env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')},timeout=40)
  found=json.loads(r.stdout);found_ids={x['Id'] for x in found};bindings=[];unresolved=[]
  for c in snapshot['containers']:
   if c['vm']!=vm or c['image_id'] in found_ids:continue
   manifest=c.get('image_manifest') or {};platform=manifest.get('platform',{})
   if not manifest.get('digest'):unresolved.append(c['name']);continue
   alternate=cmd[:7]+['--platform',platform.get('os','linux')+'/'+platform.get('architecture','arm64'),c['image']]
   probe=subprocess.run(alternate,capture_output=True,text=True,env=os.environ|{'LIMA_HOME':str(ROOT/'work/lima')},timeout=30)
   candidates=json.loads(probe.stdout) if probe.returncode==0 else []
   exact=[x for x in candidates if x.get('Descriptor',{}).get('digest')==manifest['digest']]
   if not exact:unresolved.append(c['name']);continue
   found.extend(exact);bindings.append(dict(container=c['name'],old_image_index=c['image_id'],live_manifest=manifest['digest'],inspected_reference=c['image'],matched=True))
  (OUT/'evidence'/('image-resolution-'+vm+'.json')).write_text(json.dumps({'exact_manifest_bindings':bindings,'unresolved':unresolved},indent=2))
  if unresolved:print('Unresolved live image bindings:',unresolved)
  for x in found:
   labels=x.get('Config',{}).get('Labels') or {}
   images.append(dict(vm=vm,id=x['Id'],tags=x.get('RepoTags'),digests=x.get('RepoDigests'),architecture=x.get('Architecture'),created=x.get('Created'),source=labels.get('org.opencontainers.image.source'),revision=labels.get('org.opencontainers.image.revision'),version=labels.get('org.opencontainers.image.version')))
 (OUT/'evidence/image-provenance.json').write_text(json.dumps(images,indent=2))
 endpoints={}
 for rel in json.loads((OUT/'evidence/accepted-model-sources.json').read_text())['files']:
  doc=json.loads((OUT/rel).read_text());events=doc.get('events',[]) if isinstance(doc,dict) else doc
  for i,e in enumerate(events):
   if e.get('kind')!='http':continue
   url=e.get('url') or ('http://127.0.0.1:'+str(e['port'])+e['path']);key=(e['method'],url.split('?')[0]);r=endpoints.setdefault(key,dict(method=key[0],url=key[1],statuses=[],evidence=[]))
   if e['status'] not in r['statuses']:r['statuses'].append(e['status'])
   r['evidence'].append(dict(file=rel,pointer=('/events/' if isinstance(doc,dict) else '/')+str(i)))
 (OUT/'evidence/observed-api-inventory.json').write_text(json.dumps(list(endpoints.values()),ensure_ascii=False,indent=2))
 print('Source repositories:',len(rows),'actual images:',len(images),'observed method/URL pairs:',len(endpoints))
if __name__=='__main__':main()
