import os,pathlib,subprocess,json,sys
ROOT=pathlib.Path(__file__).resolve().parents[3];OUT=pathlib.Path(__file__).resolve().parent
REPO=ROOT/'work/repos/heroes'
JAVA=ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home'
MVN='/Users/whytomato/Documents/Codex/2026-10-08/restapi-ai-agent/work/runtime/maven-home/wrapper/dists/apache-maven-3.9.8-bin/337e6d14/apache-maven-3.9.8/bin/mvn'
CACHE='/Users/whytomato/Documents/Codex/2026-10-08/restapi-ai-agent/work/runtime/maven-repository'
for module in sys.argv[1:] or ['rest-heroes','rest-villains','grpc-locations','event-statistics','ui-super-heroes']:
 cmd=[MVN,'-U','-s',str(OUT/'maven-settings.xml'),'-B','-f',str(REPO/module/'pom.xml'),f'-Dmaven.repo.local={CACHE}','-Daether.syncContext.named.time=300','-Dquarkus.otel.enabled='+('true' if module=='event-statistics' else 'false'),'-Dquarkus.devservices.enabled=false','-DskipTests','package']
 with (OUT/(module+'-build.log')).open('w') as log:
  code=subprocess.run(cmd,env=os.environ|{'npm_config_audit':'false','npm_config_prefer_offline':'true','npm_config_fetch_timeout':'600000','npm_config_maxsockets':'4','JAVA_HOME':str(JAVA),'JAVA_TOOL_OPTIONS':f'-Djdk.net.hosts.file={OUT}/maven-hosts'},stdout=log,stderr=subprocess.STDOUT).returncode
 print(module,code,flush=True)
 if code:sys.exit(code)
