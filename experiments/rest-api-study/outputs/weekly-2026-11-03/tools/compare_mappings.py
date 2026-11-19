"""Compare literal server annotation mappings with actual Actuator handler mappings.
This deliberately excludes functional routes, proxy YAML routes and dependencies.
"""
import argparse,json,pathlib

def compare(source,runtime):
    modules=set(runtime)
    expected=set();observed=set();functional=[]
    for row in source['facts']:
        module=row['file'].split('/')[0].removeprefix('spring-petclinic-')
        if row['kind']=='http_mapping' and module in modules and row['role']=='server_declaration' and row['paths'] is not None:
            for method in row['verbs']:
                for path in row['paths']:expected.add((module,row['class'],method,path))
    def walk(module,obj):
        if isinstance(obj,dict):
            details=obj.get('details',{});handler=details.get('handlerMethod',{})
            if handler.get('className','').startswith('org.springframework.samples.petclinic.'):
                c=details['requestMappingConditions']
                for method in c['methods'] or ['ANY']:
                    for path in c['patterns']:observed.add((module,handler['className'],method,path))
            elif 'handlerFunction' in details and str(obj.get('handler','')).startswith('org.springframework.samples.petclinic.'):
                functional.append(dict(module=module,predicate=obj.get('predicate')))
            for value in obj.values():walk(module,value)
        elif isinstance(obj,list):
            for value in obj:walk(module,value)
    for module,obj in runtime.items():walk(module,obj)
    return dict(scope='literal server annotation mappings in three live modules',
                expected_count=len(expected),observed_count=len(observed),matched_count=len(expected&observed),
                missing_at_runtime=sorted(expected-observed),missing_in_source=sorted(observed-expected),
                excluded_functional_routes=functional,passed=expected==observed and bool(expected))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('runtime');p.add_argument('output');a=p.parse_args()
    result=compare(json.loads(pathlib.Path(a.source).read_text()),json.loads(pathlib.Path(a.runtime).read_text()))
    pathlib.Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
    raise SystemExit(0 if result['passed'] else 1)
