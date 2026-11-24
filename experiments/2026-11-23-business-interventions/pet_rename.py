"""Run the archived customer update methods and gateway aggregation against isolated H2 rows."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

from run import ARCHIVE, HERE, ROOT, command, method


def main(h2):
    source = ARCHIVE / "petclinic"
    update, = source.rglob("PetResource.java")
    gateway, = source.rglob("ApiGatewayController.java")
    ddl, = source.rglob("schema.sql")
    methods = [method(update, sig) for sig in ("public void processUpdateForm(", "private Pet save(", "private Pet findPetById(")]
    methods.append(method(gateway,"private Function<Visits, OwnerDetails> addVisitsToOwner("))
    template = (HERE / "PetRename.java.in").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "PetRename.java"
        path.write_text(template.replace("/* ORIGINAL_METHODS */","\n".join(methods)),encoding="utf-8")
        command("javac","--release","17","-encoding","UTF-8","-d",tmp,path)
        rows = [json.loads(line) for line in command("java","-cp",os.pathsep.join([tmp,str(h2)]),
                                                    "PetRename",ddl).splitlines()]
    assert len(rows)==12
    result = {"component":"PetResource update and gateway merge, H2 fixture; HTTP layer not run",
              "sources":{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in [update,gateway,ddl]},
              "cases":rows}
    (HERE / "pet-rename.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("12 cases passed")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--h2",type=Path,default=Path.home()/".m2/repository/com/h2database/h2/2.2.224/h2-2.2.224.jar")
    main(cli.parse_args().h2)

