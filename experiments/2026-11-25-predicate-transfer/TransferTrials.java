import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

class TransferTrials {
    static void pet(Connection db, PetRename app, int target, int request, int visits, String initial) throws Exception {
        try (var s = db.createStatement()) {
            s.executeUpdate("delete from visits");
            s.executeUpdate("delete from pets");
        }
        try (var p = db.prepareStatement("insert into pets values(?,?)");
             var v = db.prepareStatement("insert into visits(pet_id) values(?)")) {
            p.setInt(1, target); p.setString(2, initial); p.executeUpdate();
            p.setInt(1, target + 1); p.setString(2, "OtherPet"); p.executeUpdate();
            for (int i = 0; i < visits; i++) {
                v.setInt(1, target); v.executeUpdate();
            }
            v.setInt(1, target + 1); v.executeUpdate();
        }
        boolean exists = app.petRepository.findById(request).isPresent();
        String update = "returned";
        try {
            app.processUpdateForm(new PetRename.PetRequest(request, "EditedPet", "2020-01-01", 1));
        } catch (PetRename.ResourceNotFoundException expected) {
            update = "not-found";
        }
        var pets = new ArrayList<PetRename.Pet>();
        var visitRows = new ArrayList<PetRename.Visit>();
        try (var observer = DriverManager.getConnection(PetRename.DB); var s = observer.createStatement()) {
            try (var rows = s.executeQuery("select id,name from pets order by id")) {
                while (rows.next()) pets.add(new PetRename.Pet(rows.getInt(1), rows.getString(2)));
            }
            try (var rows = s.executeQuery("select pet_id from visits order by id")) {
                while (rows.next()) visitRows.add(new PetRename.Visit(rows.getInt(1)));
            }
        }
        var profile = app.readProfile(new PetRename.OwnerDetails(pets), new PetRename.Visits(visitRows));
        var read = profile.pets().stream().filter(p -> p.id() == target).findFirst().orElseThrow();
        var other = profile.pets().stream().filter(p -> p.id() == target + 1).findFirst().orElseThrow();
        System.out.printf("{\"system\":\"Petclinic\",\"target\":%d,\"request\":%d,\"initial\":\"%s\","
                + "\"otherNameAfter\":\"%s\",\"before\":{\"requestExists\":%b,\"samePet\":%b,\"inputVisits\":\"%d\"},"
                + "\"output\":{\"readName\":\"%s\",\"readVisits\":%d,\"update\":\"%s\"}}%n",
                target, request, initial, other.name, exists, target == request, visits,
                read.name, read.visits().size(), update);
    }

    public static void main(String[] args) throws Exception {
        boolean second = args[0].equals("test");
        int target = second ? 1800 : 800;
        var app = new PetRename();
        try (var db = DriverManager.getConnection(PetRename.DB); var s = db.createStatement()) {
            s.execute(Files.readString(Path.of(args[1])));
            s.execute("create table pets(id int primary key, name varchar(64))");
            for (String initial : List.of(second ? "LegacyName" : "OldName", "EditedPet")) {
                for (int visits : List.of(0, 1, 3, second ? 7 : 5)) {
                    for (int offset : List.of(0, 1, 2)) {
                        pet(db, app, target, target + offset, visits, initial);
                        target += 10;
                    }
                }
            }
        }
        var service = new NativeChecks();
        var random = new Random(second ? 111925L : 112325L);
        for (int gap = -4; gap <= 4; gap++) {
            for (int i = 0; i < 18; i++) {
                int heroDraw = random.nextInt(3);
                int villainDraw = random.nextInt(3);
                boolean coin = random.nextBoolean();
                int villain = (second ? 80 : 30) + i;
                service.random = new NativeChecks.Draws();
                service.random.offsets.add(heroDraw);
                service.random.offsets.add(villainDraw);
                service.random.coin = coin;
                var request = new NativeChecks.FightRequest(new NativeChecks.Side(villain + gap),
                                                            new NativeChecks.Side(villain));
                var fight = service.determineWinner(request).value;
                System.out.printf("{\"system\":\"Quarkus\",\"heroLevel\":%d,\"villainLevel\":%d,"
                        + "\"draws\":[%d,%d,%b],\"usedCoin\":%b,\"before\":{\"levelGap\":\"%d\"},"
                        + "\"output\":{\"winner\":\"%s\"}}%n", villain + gap, villain, heroDraw,
                        villainDraw, coin, service.random.usedCoin, gap, fight.team);
            }
        }
    }
}
