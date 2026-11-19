from common import *
import difflib
d=Deployment('eshop',attach=True);p=ROOT/'work/services-behavior-2026-11-04/repos/eshop/src/Catalog.API/Infrastructure/CatalogContextSeed.cs';old=p.read_text();needle='            await context.SaveChangesAsync();\n        }';replacement='''            await context.SaveChangesAsync();
            // Explicit fixture IDs do not advance PostgreSQL identity sequences.
            await context.Database.ExecuteSqlRawAsync("""
                SELECT setval(pg_get_serial_sequence('"Catalog"', 'Id'),
                    (SELECT MAX("Id") FROM "Catalog"));
                """);
        }'''
if needle in old:
 new=old.replace(needle,replacement);p.write_text(new);(d.dest/'catalog-seed-sequence.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/CatalogContextSeed.cs',tofile='b/CatalogContextSeed.cs')))
q='BEGIN; LOCK TABLE "Catalog" IN SHARE ROW EXCLUSIVE MODE; SELECT last_value FROM "Catalog_Id_seq"; SELECT max("Id"),count(*) FROM "Catalog"; SELECT setval(pg_get_serial_sequence(\'"Catalog"\', \'Id\'),GREATEST((SELECT max("Id") FROM "Catalog"),(SELECT last_value FROM "Catalog_Id_seq"))); COMMIT;'
x=d.role('postgres').exec_run(['sh','-c','export PGPASSWORD="$POSTGRES_PASSWORD"; exec psql -v ON_ERROR_STOP=1 -U postgres -d catalogdb -Atc "$1"','--',q]);assert x.exit_code==0;xout=x.output.decode();d.record('database_sequence_repair',sql=q,result=xout,rows_deleted=0,source_patch_scope='Fix future seed initialization; current database repaired with recorded transaction. Existing API process need not restart for sequence repair.');print(xout)
