"""Apply the delivered opt-in local Agent patch and build at its fixed base.
Run prepare_lab.py first for the six business/MCP services. This script never
resets a checkout. Requires RESEARCH_JAVA25_HOME, RESEARCH_MAVEN_BIN and optional
RESEARCH_MAVEN_CACHE. Start real Atlas Local and Ollama per README before tests.
"""
import pathlib,subprocess,os,shutil
ROOT=pathlib.Path(__file__).resolve().parents[1];repo=ROOT/'work/repos/travel'
base='cd0e920d9cf7e842bf54cde6d8ed30bdc14fb3b8'
assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==base
patch=ROOT/'outputs/patches/travel-local-agent.patch'
def git(*args,**kwargs):return subprocess.run(['git','-C',str(repo),*args],**kwargs)
if git('apply','--reverse','--check',str(patch),capture_output=True).returncode!=0:
 git('apply','--check',str(patch),check=True);git('apply',str(patch),check=True)
mvn=os.environ.get('RESEARCH_MAVEN_BIN') or shutil.which('mvn')
if not mvn:raise RuntimeError('Set RESEARCH_MAVEN_BIN')
cache=os.environ.get('RESEARCH_MAVEN_CACHE',str(ROOT/'work/runtime/maven-repository'))
command=[mvn,'-B','-f',str(repo/'pom.xml'),f'-Dmaven.repo.local={cache}','-P','local-research','-pl','agent','-am','-Dspring-boot.build-image.skip=true','package']
subprocess.run(command,check=True,env=os.environ|{'JAVA_HOME':os.environ['RESEARCH_JAVA25_HOME']})
