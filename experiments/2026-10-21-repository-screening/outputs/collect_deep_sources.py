"""Snapshot only the fixed source files used in the top-three analysis."""
import hashlib
import json
import pathlib
import shutil
from deep_analysis import SOURCES

OUT = pathlib.Path(__file__).resolve().parent
ROOT = OUT.parent
repos = {r['id']: r for r in json.loads((OUT/'repositories.json').read_text())}
index = {}
for key, (repo, path, term, label) in SOURCES.items():
    source = ROOT/'work/repos'/repo/path
    data = source.read_bytes()
    lines = data.decode('utf-8-sig').splitlines()
    hits = [i+1 for i, text in enumerate(lines) if term in text]
    assert hits, (key, path, term)
    line = hits[0]
    target = OUT/'evidence/sources'/repo/path
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == data, f'Existing snapshot differs: {target}'
    else:
        shutil.copy2(source, target)
    commit = repos[repo]['commit']
    index[key] = dict(repo=repo, path=path, term=term, line=line, label=label, commit=commit,
                      sha256=hashlib.sha256(data).hexdigest(),
                      url=repos[repo]['remote'].removesuffix('.git')+f'/blob/{commit}/{path}#L{line}')
(OUT/'deep-source-index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2))
print(f'Saved {len(index)} deep source references')
