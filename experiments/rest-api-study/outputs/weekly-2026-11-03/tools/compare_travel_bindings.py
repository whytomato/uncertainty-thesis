"""Compare inherited contract candidates with real Actuator handler registrations."""
import argparse,json,pathlib
def compare(bindings,runtime):
 source={(x['class'],x['implementation_method'].split('(')[0],v,p) for x in bindings['bindings'] for v in x['verbs'] for p in x['paths']}
 actual=set()
 for domain,data in runtime.items():
  for ctx in data['contexts'].values():
   for entries in ctx['mappings']['dispatcherServlets'].values():
    for row in entries:
     details=row.get('details',{});handler=details.get('handlerMethod',{});cls=handler.get('className','')
     if not cls.startswith('com.dominikcebula.spring.ai.'+domain+'.'):continue
     conditions=details['requestMappingConditions']
     for verb in conditions['methods']:
      for path in conditions['patterns']:actual.add((cls,handler['name'],verb,path))
 return dict(passed=source==actual,source_count=len(source),runtime_count=len(actual),matched_count=len(source&actual),missing_in_source=sorted(actual-source),missing_in_runtime=sorted(source-actual),matched=sorted(source&actual),scope='Three Travel REST services; exact class/method/HTTP verb/path, excludes central Agent')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('bindings');p.add_argument('runtime');p.add_argument('output');a=p.parse_args();r=compare(json.loads(pathlib.Path(a.bindings).read_text()),json.loads(pathlib.Path(a.runtime).read_text()));pathlib.Path(a.output).write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='matched'}));raise SystemExit(0 if r['passed'] else 1)
