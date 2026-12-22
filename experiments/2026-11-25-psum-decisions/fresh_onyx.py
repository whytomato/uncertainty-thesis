"""Predict in an independent DB session before calling the original delete handler."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "2026-11-23-business-interventions"))
from src.observation_model import predict
from python_components import onyx


def main():
    model_bytes = (HERE / "decisions.json").read_bytes()
    views = json.loads(model_bytes)

    def before_delete(file):
        local = dict(selected_file_exists=True, selected_file_status=file.status,
                     selected_linked=any(p.name == "primary" for p in file.projects))
        narrow = predict(views["CurrentProject"]["groups"], local)
        complete = dict(local, projects=bool(file.projects), assistants=bool(file.assistants))
        return dict(current=narrow, extended=predict(views["AllReferences"]["groups"], complete))

    inputs = [(0, 0), (0, 7), (5, 0), (4, 6), (5, 0, True), (4, 6, True)]
    rows = onyx(ROOT / "data/repositories/2026-11-23-components", inputs, before_delete)
    counts = {}
    for view in ("current", "extended"):
        counts[view] = {}
        for row in rows:
            options = row["predictionBeforeDelete"][view]
            outcome = str(row["hasAssociations"]).lower()
            verdict = ("unseen" if not options else "wrong" if outcome not in options
                       else "both_possible" if len(options) == 2 else "matched")
            counts[view][verdict] = counts[view].get(verdict, 0) + 1
    result = dict(decisions_json_sha256=hashlib.sha256(model_bytes).hexdigest(), totals=counts, cases=rows)
    (HERE / "fresh-onyx.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
