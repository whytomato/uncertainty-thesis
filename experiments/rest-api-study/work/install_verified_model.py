import pathlib,json,time,hashlib,shutil,os,subprocess
root=pathlib.Path(__file__).resolve().parent.parent;e=root/'work/evidence/travel-agent-continuation';deadline=time.monotonic()+900
for name in ['model-download-verification.json','projector-download-verification.json']:
 while not (e/name).exists():
  if time.monotonic()>deadline:raise TimeoutError(name)
  time.sleep(3)
 info=json.loads((e/name).read_text());src=pathlib.Path(info['file']);digest=info['sha256']
 assert info['official_digest_verified'] and hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==digest
 target=pathlib.Path.home()/'.ollama/models/blobs'/('sha256-'+digest)
 if target.exists():assert hashlib.file_digest(target.open('rb'),'sha256').hexdigest()==digest
 else:
  temp=target.with_name(target.name+'.research-import.tmp');shutil.copyfile(src,temp);os.replace(temp,target)
 print('Installed verified official blob',digest,flush=True)
subprocess.run(['/opt/homebrew/bin/ollama','pull','qwen3-vl:8b-instruct'],env=os.environ|{'OLLAMA_HOST':'127.0.0.1:11435'},check=True)
print('Official model manifest loaded',flush=True)
