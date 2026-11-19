"""Rebuild all UML views and verify their actual browser rendering from frozen evidence."""
import sys,subprocess,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT.parents[1]
BASE=Path('/Users/whytomato/Documents/Codex/2026-10-28/zai')
def run(*args):subprocess.run([str(a) for a in args],cwd=WORK,check=True)
run(sys.executable,ROOT/'tools/audit_novelty.py')
for item in json.loads((ROOT/'inventory.json').read_text())['systems']:
 if item['system']!='eshop':run(sys.executable,ROOT/'tools/uml.py',item['system'])
run(sys.executable,ROOT/'tools/trace_sequence.py')
run(sys.executable,ROOT/'systems/eshop/extract_interactions.py')
run(sys.executable,ROOT/'systems/quarkus/extract_interactions.py')
run(sys.executable,ROOT.parent/'eshop-uml-behavior/generate.py')
run(sys.executable,ROOT/'tools/activity_views.py')
run(sys.executable,ROOT/'tools/workflow.py')
run('node',ROOT/'tools/render_workflows.mjs')
java=BASE/'work/runtime/jdk-25.0.5+8/Contents/Home/bin/java'
run(java,'-Djava.awt.headless=true','-jar',WORK/'work/uml-tools/plantuml-1.2025.4.jar','-charset','UTF-8','-tsvg',str(ROOT/'systems/**/diagrams/*.puml'),str(ROOT.parent/'eshop-uml-behavior/diagrams/*.puml'))
run(sys.executable,ROOT/'tests/check_diagrams.py')
run(sys.executable,ROOT/'tests/check_workflows.py')
run(sys.executable,ROOT.parent/'eshop-uml-behavior/tests/check_diagrams.py')
run(sys.executable,ROOT/'tools/publish.py')
run(sys.executable,ROOT/'tests/check_index.py')
print('All evidence-derived reports rebuilt and browser-verified')
