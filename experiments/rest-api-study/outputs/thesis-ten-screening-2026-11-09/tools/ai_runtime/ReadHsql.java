import java.sql.*;
public class ReadHsql {
 public static void main(String[] a) throws Exception {
  try(Connection c=DriverManager.getConnection(a[0],"sa","");Statement s=c.createStatement()) {
   c.setReadOnly(true);
   try(ResultSet r=s.executeQuery(a[1])) {
    int n=r.getMetaData().getColumnCount();
    for(int i=1;i<=n;i++)System.out.print((i>1?"\t":"")+r.getMetaData().getColumnLabel(i));System.out.println();
    while(r.next()){for(int i=1;i<=n;i++)System.out.print((i>1?"\t":"")+String.valueOf(r.getObject(i)).replace("\t"," ").replace("\n"," "));System.out.println();}
   }
  }
 }
}
