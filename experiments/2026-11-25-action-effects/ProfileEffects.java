import java.nio.file.*;
import java.sql.*;
import java.util.*;

class ProfileEffects {
    static void trial(PetRename app, Connection c, int id, int n, boolean visible) throws Exception {
        List<String> events = new ArrayList<>();
        try (var s = c.createStatement()) {
            s.executeUpdate("delete from visits");
            s.executeUpdate("delete from pets");
            s.executeUpdate("insert into pets values("+id+",'Before')");
            for (int i=0; i<n; i++) s.executeUpdate("insert into visits(pet_id) values("+id+")");
            s.executeUpdate("insert into visits(pet_id) values("+(id+1)+")");
        }
        app.petRepository = new PetRename.Repository() {
            @Override Optional<PetRename.Pet> findById(int target) {
                var result = super.findById(target).filter(p -> visible);
                events.add("{\"result\":\"petLookup\",\"fields\":{\"present\":"+result.isPresent()+"}}");
                return result;
            }
            @Override PetRename.Pet save(PetRename.Pet p) {
                events.add("{\"call\":\"savePet\",\"args\":{\"id\":"+p.id()+",\"name\":\""+p.name+"\"}}");
                return super.save(p);
            }
        };
        try {app.processUpdateForm(new PetRename.PetRequest(id,"Edited","2020-01-01",1));}
        catch (PetRename.ResourceNotFoundException expected) { if (visible) throw expected; }
        // Always read the same target's profile, including after a rejected update.
        events.add("{\"call\":\"readProfile\",\"args\":{\"id\":"+id+"}}");
        var pets = new ArrayList<PetRename.Pet>();
        var visits = new ArrayList<PetRename.Visit>();
        try (var observer = DriverManager.getConnection(PetRename.DB); var s=observer.createStatement()) {
            try (var rs = s.executeQuery("select id,name from pets order by id")) {
                while (rs.next()) pets.add(new PetRename.Pet(rs.getInt(1),rs.getString(2)));
            }
            try (var rs = s.executeQuery("select pet_id from visits order by id")) {
                while (rs.next()) visits.add(new PetRename.Visit(rs.getInt(1)));
            }
        }
        var pet = app.readProfile(new PetRename.OwnerDetails(pets),new PetRename.Visits(visits)).pets().get(0);
        var fields = "{\"readVisits\":"+pet.visits().size()+",\"readName\":\""+pet.name+"\"}";
        events.add("{\"result\":\"profile\",\"fields\":"+fields+"}");
        System.out.printf("{\"system\":\"Petclinic\",\"context\":{\"target\":%d},\"controls\":{\"visible\":%b,\"seed\":%d},"
            + "\"interventions\":{\"visible\":\"petLookup\",\"seed\":\"seedDatabase\"},\"input\":{\"seedVisits\":%d,\"target\":%d},"
            + "\"events\":[%s],\"terminal\":%s,\"complete\":true}%n",id,visible,n,n,id,String.join(",",events),fields);
    }
    public static void main(String[] args) throws Exception {
        var app = new PetRename();
        boolean fresh = args[0].equals("validation");
        try (var c=DriverManager.getConnection(PetRename.DB); var s=c.createStatement()) {
            s.execute(Files.readString(Path.of(args[1])));
            s.execute("create table pets(id int primary key,name varchar(64))");
            for (int id: fresh ? List.of(731,849) : List.of(181,263))
                for (int n: fresh ? List.of(2,5,7) : List.of(0,1,3))
                    for (boolean visible: List.of(false,true)) trial(app,c,id,n,visible);
        }
    }
}
