"""Prepare a separate fixed-commit baseline or patched lab, without replacing user changes."""
import argparse,os,pathlib,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
HERE=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--variant',choices=['baseline','fixed'],required=True);a=p.parse_args()
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def checkout(path,url,commit):
 if not path.exists():
  path.parent.mkdir(parents=True,exist_ok=True)
  subprocess.run(['git','init',str(path)],check=True)
  subprocess.run(['git','-C',str(path),'fetch','--depth=1',url,commit],check=True)
  subprocess.run(['git','-C',str(path),'checkout','--detach','FETCH_HEAD'],check=True)
 if git(path,'rev-parse','HEAD')!=commit:raise RuntimeError(f'Wrong version: {path}')
 return path
repo=checkout(ROOT/f'work/week-2026-11-03/petclinic-{a.variant}',
 'https://github.com/spring-petclinic/spring-petclinic-microservices.git','e8b747ab522721076cacb5cf688eb8a54ba8c5c9')
config=checkout(ROOT/'work/repos/petclinic-config',
 'https://github.com/spring-petclinic/spring-petclinic-microservices-config.git','323993ce2519c6d02df63e08bf4458d123d3b611')
if git(config,'status','--porcelain'):raise RuntimeError('Config checkout is modified; inspect it before continuing')
patch=HERE/'patches/petclinic-failure-transparency.patch'
if git(repo,'status','--porcelain'):
 if a.variant!='fixed' or git(repo,'diff')!=patch.read_text().strip() or git(repo,'ls-files','--others','--exclude-standard'):
  raise RuntimeError(f'Refuse to overwrite local changes: {repo}')
elif a.variant=='fixed':subprocess.run(['git','-C',str(repo),'apply',str(patch)],check=True)
mvn=os.environ.get('RESEARCH_MAVEN_BIN') or shutil.which('mvn')
if not mvn:raise RuntimeError('Set RESEARCH_MAVEN_BIN')
env=os.environ | {'JAVA_HOME':os.environ['RESEARCH_JAVA_HOME']}
cmd=[mvn,'-B','-f',str(repo/'pom.xml'),'-pl','spring-petclinic-config-server,spring-petclinic-customers-service,spring-petclinic-visits-service,spring-petclinic-api-gateway','-am','-DskipTests','package']
if os.environ.get('RESEARCH_MAVEN_CACHE'):cmd.insert(2,'-Dmaven.repo.local='+os.environ['RESEARCH_MAVEN_CACHE'])
subprocess.run(cmd,env=env,check=True)
print('WEEK_REPO='+str(repo));print('WEEK_MODE='+a.variant)
