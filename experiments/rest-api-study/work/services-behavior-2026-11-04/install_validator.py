import json,pathlib,urllib.request,hashlib,tarfile
root=pathlib.Path(__file__).resolve().parent
d=json.loads((root/'opensysml-release.json').read_text())
names=['sysml-darwin-arm64.tar.gz','SHA256SUMS.txt']
for name in names:
 asset=next(a for a in d['assets'] if a['name']==name)
 with urllib.request.urlopen(asset['browser_download_url'],timeout=60) as response:(root/name).write_bytes(response.read())
lines=(root/'SHA256SUMS.txt').read_text().splitlines()
expected=next(s.split()[0] for s in lines if s.split()[-1].lstrip('*')==names[0]);actual=hashlib.sha256((root/names[0]).read_bytes()).hexdigest()
assert actual==expected
with tarfile.open(root/names[0]) as tf:
 print(tf.getnames()[:15]);tf.extractall(root/'validator',filter='data')
(root/'validator-provenance.json').write_text(json.dumps(dict(repository='https://github.com/Open-MBEE/OpenSysML',version=d['tag_name'],archive=names[0],sha256=actual,verification='matched official release SHA256SUMS.txt'),indent=2))
print('Verified and extracted',d['tag_name'])
