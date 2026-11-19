import java.lang.reflect.Method;
import org.springaicommunity.mcp.method.tool.*;
import io.modelcontextprotocol.spec.McpSchema.*;
import reactor.core.publisher.Mono;
/** Exercises actual library error conversion, including null/blank deepest causes. */
public class McpErrorRegression {
 public void tool() {}
 public static void main(String[] args) throws Exception {
  var callback = new SyncMcpToolMethodCallback(ReturnMode.TEXT, McpErrorRegression.class.getMethod("tool"), new McpErrorRegression());
  Exception[] errors={new IllegalStateException(), new IllegalStateException(""), new IllegalStateException("original detail"), new RuntimeException("wrapper",new java.net.ConnectException())};
  String[] expected={"java.lang.IllegalStateException","java.lang.IllegalStateException","original detail","java.net.ConnectException"};
  int passed=0;
  for(String method:new String[]{"createSyncErrorResult","createAsyncErrorResult"}) {
   Class<?> owner=method.contains("Sync")?AbstractSyncMcpToolMethodCallback.class:AbstractAsyncMcpToolMethodCallback.class;
   Method m=owner.getDeclaredMethod(method,Exception.class);m.setAccessible(true);
   for(int i=0;i<errors.length;i++) {
    Object value=m.invoke(callback,errors[i]);
    CallToolResult result=value instanceof Mono<?> mono?(CallToolResult)mono.block():(CallToolResult)value;
    if(!Boolean.TRUE.equals(result.isError()) || !((TextContent)result.content().get(0)).text().equals(expected[i]))throw new AssertionError(result);
    passed++;
   }
  }
  System.out.println("PASS "+passed+" error conversion cases (4 sync + 4 async)");
 }
}
