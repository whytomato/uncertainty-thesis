"""Install the verified official Darwin ARM64 Buildx in this workspace only."""
from pathlib import Path
import json,hashlib,os,requests,shlex
root=Path(__file__).resolve().parents[3];w=root/'work/services-behavior-2026-11-04'
release=json.loads((w/'buildx-release.json').read_text())
a=next(x for x in release['assets'] if x['name'].endswith('darwin-arm64'))
plugins=w/'docker/cli-plugins';plugins.mkdir(exist_ok=True)
dest=plugins/'docker-buildx'
if not dest.exists():
 r=requests.get(a['browser_download_url'],timeout=120);r.raise_for_status()
 assert 'sha256:'+hashlib.sha256(r.content).hexdigest()==a['digest'],'Official asset digest mismatch'
 dest.write_bytes(r.content);dest.chmod(0o755)
assert 'sha256:'+hashlib.sha256(dest.read_bytes()).hexdigest()==a['digest']
cfg=w/'docker-config';cfg.mkdir(exist_ok=True)
(cfg/'config.json').write_text(json.dumps({'cliPluginsExtraDirs':[str(plugins)]},indent=2))
cli=w/'docker/docker';binary=w/'docker/docker-bin'
if not binary.exists():cli.rename(binary)
cli.write_text('#!/bin/sh\nexport DOCKER_CONFIG='+shlex.quote(str(cfg))+'\nexec '+shlex.quote(str(binary))+' "$@"\n');cli.chmod(0o755)
(root/'outputs/services-behavior-2026-11-04/evidence/eshop/buildx-provenance.json').write_text(json.dumps({'release':release['tag_name'],'url':a['browser_download_url'],'sha256':a['digest'].split(':')[1],'scope':'workspace Docker wrapper and isolated config; no user Docker settings changed'},indent=2))
print('Verified workspace Buildx installed:',release['tag_name'])
