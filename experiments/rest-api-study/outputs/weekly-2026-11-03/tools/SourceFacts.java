/* Parse-only source facts. Uses the JDK compiler AST, not regex or an LLM.
 * No symbol resolution, control-flow, data-flow or probabilistic inference.
 * Invocation targets are lexical candidates; unresolved calls remain unresolved.
 */
import com.sun.source.tree.*;
import com.sun.source.util.*;
import javax.tools.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.stream.*;

public class SourceFacts {
    static List<Map<String,Object>> facts=new ArrayList<>();
    static Map<String,Object> m(Object... kv){var r=new LinkedHashMap<String,Object>();for(int i=0;i<kv.length;i+=2)r.put(kv[i].toString(),kv[i+1]);return r;}
    static String json(Object v){
        if(v==null)return "null";
        if(v instanceof String s)return "\""+s.replace("\\","\\\\").replace("\"","\\\"").replace("\n","\\n").replace("\r","\\r").replace("\t","\\t")+"\"";
        if(v instanceof Map<?,?> map)return map.entrySet().stream().map(e->json(e.getKey().toString())+":"+json(e.getValue())).collect(Collectors.joining(",","{","}"));
        if(v instanceof Collection<?> list)return list.stream().map(SourceFacts::json).collect(Collectors.joining(",","[","]"));
        return v.toString();
    }
    static String simple(String name){return name.substring(name.lastIndexOf('.')+1);}
    static List<String> literals(ExpressionTree x){
        if(x instanceof LiteralTree l && l.getValue() instanceof String s)return List.of(s);
        if(x instanceof NewArrayTree a && a.getInitializers()!=null){var r=new ArrayList<String>();for(var e:a.getInitializers()){var v=literals(e);if(v==null)return null;r.addAll(v);}return r;}
        return null;
    }
    static List<String> paths(List<? extends AnnotationTree> anns){
        for(var a:anns){var n=simple(a.getAnnotationType().toString());
            if(n.endsWith("Mapping")||n.endsWith("Exchange")||n.equals("Path")){
                for(var arg:a.getArguments()){
                    if(arg instanceof AssignmentTree as){String k=as.getVariable().toString();if(k.equals("value")||k.equals("path"))return literals(as.getExpression());}
                    else return literals(arg);
                }
                return List.of("");
            }
        }return List.of("");
    }
    static List<String> verbs(AnnotationTree a){
        String n=simple(a.getAnnotationType().toString());
        if(Set.of("GetMapping","PostMapping","PutMapping","DeleteMapping","PatchMapping","GetExchange","PostExchange","PutExchange","DeleteExchange","PatchExchange").contains(n))return List.of(n.replace("Mapping","").replace("Exchange","").toUpperCase());
        if(Set.of("GET","POST","PUT","DELETE","PATCH","HEAD","OPTIONS").contains(n))return List.of(n);
        if(n.equals("RequestMapping")){
            for(var arg:a.getArguments())if(arg instanceof AssignmentTree as && as.getVariable().toString().equals("method")){
                var ex=as.getExpression();var out=new ArrayList<String>();
                if(ex instanceof NewArrayTree ar)for(var item:ar.getInitializers())out.add(simple(item.toString()));else out.add(simple(ex.toString()));
                return out;
            }return List.of("ANY");
        }return List.of();
    }
    static String path(String a,String b){String s=b.isEmpty()?a:a+"/"+b;return ("/"+s).replaceAll("/+","/");}
    public static void main(String[] args)throws Exception{
        Path root=Path.of(args[0]).toAbsolutePath().normalize();
        var extraRoots=Arrays.stream(args).skip(1).map(v->root.resolve(v).normalize()).toList();
        for(var extra:extraRoots)if(!extra.startsWith(root))throw new IllegalArgumentException("Extra source root must be inside repository");
        var files=Files.walk(root).filter(p->p.toString().endsWith(".java") &&
            (p.toString().contains("/src/main/java/") || extraRoots.stream().anyMatch(p::startsWith))).sorted().toList();
        var compiler=ToolProvider.getSystemJavaCompiler();var diagnostics=new DiagnosticCollector<JavaFileObject>();
        var manager=compiler.getStandardFileManager(diagnostics,null,null);
        var task=(JavacTask)compiler.getTask(null,manager,diagnostics,List.of("-proc:none"),null,manager.getJavaFileObjectsFromPaths(files));
        var parsed=task.parse();var trees=Trees.instance(task);var positions=trees.getSourcePositions();
        List<Map<String,Object>> sources=new ArrayList<>();
        for(var unit:parsed){
            Path file=Path.of(unit.getSourceFile().toUri());String rel=root.relativize(file).toString();
            String hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(file)));
            sources.add(m("file",rel,"sha256",hash,"source_kind",rel.contains("/target/generated-sources/")?"generated":"handwritten"));
            new TreePathScanner<Void,Void>(){
                String cls="",method="",role="unclassified";List<String> classPaths=List.of("");Map<String,String> types=new HashMap<>();
                void add(String kind,Tree node,Object... fields){
                    long start=positions.getStartPosition(unit,node),end=positions.getEndPosition(unit,node);
                    var row=m("kind",kind,"file",rel,"sha256",hash,"line",start<0?null:unit.getLineMap().getLineNumber(start),
                        "end_line",end<0?null:unit.getLineMap().getLineNumber(Math.max(start,end-1)),"class",cls,"method",method);
                    row.putAll(m(fields));facts.add(row);
                }
                @Override public Void visitClass(ClassTree n,Void p){
                    var oldCls=cls;var oldPaths=classPaths;var oldTypes=types;var oldRole=role;
                    cls=(unit.getPackageName()==null?"":unit.getPackageName()+".")+n.getSimpleName();
                    classPaths=paths(n.getModifiers().getAnnotations());types=new HashMap<>();
                    var names=n.getModifiers().getAnnotations().stream().map(a->simple(a.getAnnotationType().toString())).toList();
                    role=names.contains("RegisterRestClient")?"client_contract":
                        n.getKind()==Tree.Kind.INTERFACE?"interface_contract":
                        names.stream().anyMatch(a->Set.of("RestController","Controller","Path").contains(a))?"server_declaration":"unclassified";
                    add("type_declaration",n,"type_kind",n.getKind().toString(),"role",role,
                        "implements",n.getImplementsClause().stream().map(Object::toString).toList(),
                        "extends",n.getExtendsClause()==null?null:n.getExtendsClause().toString(),
                        "package",unit.getPackageName()==null?"":unit.getPackageName().toString(),
                        "imports",unit.getImports().stream().filter(i->!i.isStatic()).map(i->i.getQualifiedIdentifier().toString()).toList(),
                        "annotations",names);
                    for(var member:n.getMembers())if(member instanceof VariableTree v)types.put(v.getName().toString(),v.getType().toString());
                    super.visitClass(n,p);cls=oldCls;classPaths=oldPaths;types=oldTypes;role=oldRole;return null;
                }
                @Override public Void visitMethod(MethodTree n,Void p){
                    var oldMethod=method;var oldTypes=types;types=new HashMap<>(types);
                    method=n.getName()+"("+n.getParameters().stream().map(v->v.getType().toString()).collect(Collectors.joining(","))+")";
                    n.getParameters().forEach(v->types.put(v.getName().toString(),v.getType().toString()));
                    add("method",n,"return_type",n.getReturnType()==null?null:n.getReturnType().toString(),
                        "method_name",n.getName().toString(),
                        "parameter_types",n.getParameters().stream().map(v->v.getType().toString()).toList());
                    var anns=n.getModifiers().getAnnotations();var ps=paths(anns);
                    for(var a:anns){
                        var vs=verbs(a);if(!vs.isEmpty()){
                            List<String> joined=null;
                            if(classPaths!=null&&ps!=null){joined=new ArrayList<>();for(var ca:classPaths)for(var mp:ps)joined.add(path(ca,mp));}
                            add("http_mapping",n,"role",role,"verbs",vs,"paths",joined,"path_resolution",joined==null?"unresolved_expression":"literal",
                                "annotation",a.toString());
                        }
                        String an=simple(a.getAnnotationType().toString());
                        if(Set.of("Fallback","Retry","Timeout","CircuitBreaker","Tool","McpTool").contains(an))add("annotation_hint",a,"annotation",a.toString());
                    }
                    super.visitMethod(n,p);method=oldMethod;types=oldTypes;return null;
                }
                @Override public Void visitVariable(VariableTree n,Void p){
                    if(!method.isEmpty()&&n.getType()!=null)types.put(n.getName().toString(),n.getType().toString());
                    return super.visitVariable(n,p);
                }
                @Override public Void visitMethodInvocation(MethodInvocationTree n,Void p){
                    if(method.isEmpty())return super.visitMethodInvocation(n,p);
                    var select=n.getMethodSelect();String name,receiver=null,target=null;
                    if(select instanceof MemberSelectTree s){name=s.getIdentifier().toString();receiver=s.getExpression().toString();target=types.get(receiver.startsWith("this.")?receiver.substring(5):receiver);if(receiver.equals("this"))target=cls;if("var".equals(target))target=null;}
                    else{name=select.toString();target=cls;}
                    add("invocation",n,"name",name,"receiver",receiver,"declared_receiver_type",target,
                        "target_status",target==null?"unresolved":"lexical_candidate_only","expression",n.toString());
                    if(Set.of("onErrorResume","onErrorReturn","timeout","retry","retryWhen","fallback","timeoutDuration").contains(name)
                        ||(name.equals("run")&&n.getArguments().size()>1&&target!=null&&target.contains("CircuitBreaker")))
                        add("resilience_hint",n,"name",name,"receiver_type",target,"expression",n.toString(),"status","requires_semantic_or_runtime_verification");
                    return super.visitMethodInvocation(n,p);
                }
                @Override public Void visitCatch(CatchTree n,Void p){add("catch",n,"exception",n.getParameter().getType().toString(),"body",n.getBlock().toString());return super.visitCatch(n,p);}
            }.scan(unit,null);
        }
        var errors=diagnostics.getDiagnostics().stream().filter(d->d.getKind()==Diagnostic.Kind.ERROR).map(Object::toString).toList();
        System.out.println(json(m("schema_version",2,"parser","JDK compiler parse-only AST","files",sources,"facts",facts,
            "parse_errors",errors,"limits",List.of("No symbol resolution or data flow; lexical candidates are not resolved call edges","Inherited mappings require the separate conservative interface binder; generated source roots must be supplied explicitly","No global execution order inferred","No uncertainty probability assigned","YAML configuration is outside this extractor","Annotation names are matched syntactically; no compiler symbol resolution"))));
        if(!errors.isEmpty())System.exit(2);
    }
}
