"""Compile isolated source patches against real baseline boot JARs.
This is a local class-replacement experiment, NOT a full Maven release build.
Never modifies baseline JARs or the global dependency cache.
"""
import argparse,hashlib,io,json,pathlib,shutil,subprocess,tempfile,zipfile
p=argparse.ArgumentParser();p.add_argument('baseline');p.add_argument('fixed');p.add_argument('mcp_source');p.add_argument('jdk');p.add_argument('output');a=p.parse_args()
baseline,fixed,mcp,jdk,out=map(lambda x:pathlib.Path(x).resolve(),[a.baseline,a.fixed,a.mcp_source,a.jdk,a.output]);out.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rewrite(raw,replacements):
 dst=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(raw)) as src,zipfile.ZipFile(dst,'w') as z:
  for entry in src.infolist():z.writestr(entry,replacements.pop(entry.filename,src.read(entry)))
  for name,data in replacements.items():z.writestr(name,data)
 return dst.getvalue()
records=[]
for domain in ['cars','hotels','flights']:
 for kind in ['microservice','mcp-server']:
  module=pathlib.Path(domain)/f'{domain}-{kind}';jars=list((baseline/module/'target').glob('*.jar'));assert len(jars)==1
  original=jars[0];dest=fixed/module/'target'/original.name;dest.parent.mkdir(parents=True,exist_ok=True)
  with tempfile.TemporaryDirectory() as tmp:
   tmp=pathlib.Path(tmp)
   with zipfile.ZipFile(original) as z:z.extractall(tmp)
   libs=tmp/'BOOT-INF/lib';classes=tmp/'BOOT-INF/classes';compiled=tmp/'compiled';compiled.mkdir()
   if kind=='mcp-server':
    sources=[mcp/'mcp-annotations/src/main/java/org/springaicommunity/mcp/method/tool'/n for n in ['AbstractSyncMcpToolMethodCallback.java','AbstractAsyncMcpToolMethodCallback.java']]
   elif domain in ['cars','hotels']:
    sources=[fixed/module/'src/main/java/com/dominikcebula/spring/ai'/domain/s for s in ['bookings/BookingsService.java',('cars/CarsRepository.java' if domain=='cars' else 'rooms/HotelsRepository.java')]]
   else:sources=[]
   replacements={}
   if sources:
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-parameters','-cp',str(classes)+':'+str(libs/'*'),'-d',str(compiled),*map(str,sources)],check=True)
    code={str(x.relative_to(compiled)):x.read_bytes() for x in compiled.rglob('*.class')}
    if kind=='mcp-server':
     dep=libs/'mcp-annotations-0.8.0.jar';patched=rewrite(dep.read_bytes(),code)
     replacements['BOOT-INF/lib/'+dep.name]=patched
     if domain=='flights':
      shutil.copytree(libs,out/'test-libs',dirs_exist_ok=True);(out/'test-libs'/dep.name).write_bytes(patched)
    else:replacements={'BOOT-INF/classes/'+k:v for k,v in code.items()}
   dest.write_bytes(rewrite(original.read_bytes(),replacements))
   records.append(dict(module=str(module),baseline_sha256=sha(original),fixed_sha256=sha(dest),source_files=[str(s) for s in sources],source_sha256={str(s):sha(s) for s in sources}))
(out/'artifact-provenance.json').write_text(json.dumps({'build_method':'javac class replacement against baseline dependencies; not a Maven release','artifacts':records},indent=2))
print('Prepared six isolated executable JARs')
