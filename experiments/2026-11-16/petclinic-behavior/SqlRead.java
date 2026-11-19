import java.sql.*;
// Read-only independent state evidence, never used to fabricate learner outputs.
public class SqlRead {
  public static void main(String[] args) throws Exception {
    try (Connection c=DriverManager.getConnection(args[0],"sa",""); Statement s=c.createStatement()) {
      c.setReadOnly(true);
      try (ResultSet r=s.executeQuery(args[1])) {
        int n=r.getMetaData().getColumnCount();
        for(int i=1;i<=n;i++) System.out.print((i==1?"":"\t")+r.getMetaData().getColumnLabel(i));
        System.out.println();
        while(r.next()) {
          for(int i=1;i<=n;i++) System.out.print((i==1?"":"\t")+String.valueOf(r.getObject(i)).replace("\t"," ").replace("\n"," "));
          System.out.println();
        }
      }
    }
  }
}
