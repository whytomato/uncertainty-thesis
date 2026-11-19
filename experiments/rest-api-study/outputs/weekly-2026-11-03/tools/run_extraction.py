"""Run the JDK AST extractor on an arbitrary repository. Requires JDK 25.
Usage: python3 tools/run_extraction.py /path/to/repo /path/to/facts.json
"""
import argparse,json,os,pathlib,subprocess,tempfile
p=argparse.ArgumentParser();p.add_argument('repository');p.add_argument('output');p.add_argument('--extra-source',action='append',default=[]);a=p.parse_args()
java=pathlib.Path(os.environ['RESEARCH_JAVA25_HOME'])/'bin'
source=pathlib.Path(__file__).with_name('SourceFacts.java')
with tempfile.TemporaryDirectory() as d:
 subprocess.run([str(java/'javac'),'-d',d,str(source)],check=True)
 result=subprocess.run([str(java/'java'),'-cp',d,'SourceFacts',a.repository,*a.extra_source],text=True,capture_output=True)
 if not result.stdout:raise RuntimeError(result.stderr)
 data=json.loads(result.stdout)
 data['repository_commit']=subprocess.check_output(['git','-C',a.repository,'rev-parse','HEAD'],text=True).strip()
 data['tracked_changes']=subprocess.check_output(['git','-C',a.repository,'status','--short','--untracked-files=no'],text=True).strip()
 pathlib.Path(a.output).write_text(json.dumps(data,ensure_ascii=False,indent=2))
 if result.returncode:raise SystemExit(result.returncode)
 print(f"Parsed {len(data['files'])} files; emitted {len(data['facts'])} syntax facts; no semantic model claimed.")
