"""Execute pinned eShop handler characterization with a workspace-local SDK."""
from pathlib import Path
import os
import subprocess

root = Path(__file__).resolve().parents[1]
sha = subprocess.check_output(['git', '-C', str(root / 'work/repos/eshop'), 'rev-parse', 'HEAD'], text=True).strip()
if sha != 'dc7ea499cd356924fb6689b3702964a5869dbae9':
    raise SystemExit(f'Wrong upstream SHA: {sha}')
env = os.environ.copy()
env.update(DOTNET_CLI_HOME=str(root / 'work/runtime/dotnet-home'),
           DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_GENERATE_ASPNET_CERTIFICATE='false',
           NUGET_PACKAGES=str(root / 'work/runtime/nuget-packages'))
command = [str(root / 'work/runtime/dotnet/dotnet'), 'run', '--disable-build-servers',
           '--project', 'tests/eshop/ResearchSmoke.csproj', '-p:OpenApiGenerateDocuments=false',
           '-p:UseSharedCompilation=false']
with (root / 'work/evidence/eshop-smoke.log').open('w') as log:
    result = subprocess.run(command, cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT)
print(f'eShop component test exit={result.returncode}')
raise SystemExit(result.returncode)
