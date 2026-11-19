"""Download isolated development runtimes; no system installation or services."""
from pathlib import Path
import hashlib, io, json, tarfile, urllib.request, zipfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
dest=ROOT/'work/runtime'; records=[]
def fetch(url):
    print('Download',url,flush=True)
    return urllib.request.urlopen(url,timeout=120).read()
def archive(url, target, expected=None, algorithm='sha256', nested=False):
    data=fetch(url)
    if expected: assert hashlib.new(algorithm,data).hexdigest()==expected
    records.append(dict(url=url,sha256=hashlib.sha256(data).hexdigest(),verified_checksum=expected,checksum_algorithm=algorithm if expected else None))
    if nested:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            name=next(n for n in z.namelist() if n.endswith('.txz'))
            data=z.read(name)
    target.mkdir(parents=True,exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as t:t.extractall(target,filter='data')
node=next(x['version'] for x in json.loads(fetch('https://nodejs.org/dist/index.json')) if x['version'].startswith('v24.'))
name=f'node-{node}-darwin-arm64.tar.gz';base=f'https://nodejs.org/dist/{node}/'
sha=next(l.split()[0] for l in fetch(base+'SHASUMS256.txt').decode().splitlines() if l.endswith('  '+name))
archive(base+name,dest,sha)
versions=[e.text for e in ET.parse(ROOT/'work/pg-metadata.xml').findall('.//version') if e.text.startswith('16.')]
pg=sorted(versions,key=lambda x:tuple(map(int,x.split('.'))))[-1]
base=f'https://repo.maven.apache.org/maven2/io/zonky/test/postgres/embedded-postgres-binaries-darwin-arm64v8/{pg}/embedded-postgres-binaries-darwin-arm64v8-{pg}.jar'
archive(base,dest/f'postgres-{pg}',fetch(base+'.sha1').decode().strip(),'sha1',True)
archive('https://codeload.github.com/redis/redis/tar.gz/refs/tags/7.4.2',dest)
(ROOT/'work/evidence/medplum-runtime-downloads.json').write_text(json.dumps(dict(node=node,postgres=pg,redis='7.4.2',downloads=records),indent=2))
print('Runtimes downloaded',node,pg,flush=True)
