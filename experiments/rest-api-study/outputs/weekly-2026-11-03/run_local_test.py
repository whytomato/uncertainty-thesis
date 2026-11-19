"""Run the local research tests with checked paths and a fresh output directory."""
import argparse
import datetime
import os
from pathlib import Path
import subprocess
import sys
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHOICES = ['travel-baseline', 'travel-fixed', 'petclinic-baseline', 'petclinic-fixed', 'extractor', 'report']

def main():
    parser = argparse.ArgumentParser(description='本地测试入口；真实服务测试结束后会自动停止所启动的服务。')
    parser.add_argument('test', choices=CHOICES)
    parser.add_argument('--check', action='store_true', help='只检查路径和编译产物，不启动服务')
    args = parser.parse_args()
    env = os.environ.copy()
    jdk25 = Path(env.get('RESEARCH_JAVA25_HOME', str(ROOT/'work/runtime/jdk-25.0.5+8/Contents/Home')))
    jdk21 = Path(env.get('RESEARCH_JAVA_HOME', '/Users/whytomato/Documents/Codex/2026-10-08/restapi-ai-agent/work/runtime/jdk-21.0.12.1+1/Contents/Home'))
    required = []
    scripts = []
    output = None
    if args.test in ['extractor', 'report']:
        scripts = ['test_source_facts.py', 'test_contract_bindings.py'] if args.test == 'extractor' else ['test_week_report.py']
        if args.test == 'extractor':
            required.append(jdk25/'bin/javac')
            env['RESEARCH_JAVA25_HOME'] = str(jdk25)
    else:
        project, variant = args.test.split('-')
        repo = ROOT/('work/repos/travel' if args.test == 'travel-baseline' else 'work/week-2026-11-03/'+args.test)
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]
        run_name = 'manual-'+args.test+'-'+stamp
        output = ROOT/'work/week-2026-11-03'/run_name
        if project == 'travel':
            scripts = ['test_travel_extension_live.py']
            env.update(TRAVEL_REPO=str(repo), TRAVEL_MODE=variant, TRAVEL_RUN=run_name, RESEARCH_JAVA25_HOME=str(jdk25))
            required.append(jdk25/'bin/java')
            modules = [repo/domain/(domain+'-'+kind) for domain in ['cars','hotels','flights'] for kind in ['microservice','mcp-server']]
        else:
            scripts = ['test_petclinic_week_live.py']
            env.update(WEEK_REPO=str(repo), WEEK_MODE=variant, WEEK_RUN=run_name, RESEARCH_JAVA_HOME=str(jdk21))
            env.pop('WEEK_GATEWAY_JAR', None)
            required.append(jdk21/'bin/java')
            modules = [repo/('spring-petclinic-'+name) for name in ['config-server','customers-service','visits-service','api-gateway']]
        for module in modules:
            jars = list((module/'target').glob('*.jar'))
            if len(jars) != 1:
                parser.error(f'{module}/target 需要恰好一个已构建的 JAR，目前找到 {len(jars)} 个。请按复现说明准备。')
        print('仓库：', repo, flush=True)
        print('本次日志：', output, flush=True)
    required.extend(HERE/'tests'/s for s in scripts)
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        parser.error('缺少文件：'+', '.join(missing))
    if args.check:
        print('路径检查通过，未启动服务。')
        return 0
    if output:
        output.mkdir(parents=True, exist_ok=False)
    for script in scripts:
        cmd = [sys.executable, str(HERE/'tests'/script)]
        if output:
            with (output/'console.log').open('a') as log:
                with subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as child:
                    for line in child.stdout:
                        print(line, end='', flush=True)
                        log.write(line)
                        log.flush()
                    code = child.wait()
        else:
            code = subprocess.run(cmd, cwd=ROOT, env=env).returncode
        if code:
            print('测试未通过，请查看上面的错误和本次日志。', file=sys.stderr)
            return code
    if output:
        print('测试完成，日志保存在：', output)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
