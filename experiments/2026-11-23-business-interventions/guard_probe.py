"""Read the positive association guard in the pinned Onyx handler, then challenge it before deletion."""
import ast
from itertools import product
import json
from pathlib import Path

from python_components import onyx

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "data/repositories/2026-11-23-components"


def returned_flag(statement):
    if isinstance(statement, ast.Return) and isinstance(statement.value, ast.Call):
        for arg in statement.value.keywords:
            if arg.arg == "has_associations" and isinstance(arg.value, ast.Constant) and type(arg.value.value) is bool:
                return arg.value.value
    return None


def extract(path):
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    fn, = [f for f in tree.body if getattr(f, "name", None) == "delete_user_file"]
    check, = [n for n in fn.body if isinstance(n, ast.If) and len(n.body) == 1 and returned_flag(n.body[0]) is True]
    if check.orelse or returned_flag(fn.body[-1]) is not False or not isinstance(check.test, ast.BoolOp) or not isinstance(check.test.op, ast.Or):
        raise ValueError("Unsupported guard branches")
    terms = []
    for term in check.test.values:
        if not (isinstance(term, ast.Compare) and len(term.ops) == 1 and isinstance(term.ops[0], ast.Gt)
                and ast.unparse(term.comparators[0]) == "0" and isinstance(term.left, ast.Call)
                and ast.unparse(term.left.func) == "len" and len(term.left.args) == 1):
            raise ValueError("Unsupported presence check")
        name = ast.unparse(term.left.args[0])
        definitions = [n for n in fn.body[:fn.body.index(check)] if isinstance(n, ast.Assign) and
                       len(n.targets) == 1 and ast.unparse(n.targets[0]) == name]
        binding, = definitions
        items = binding.value
        if not isinstance(items, ast.ListComp) or len(items.generators) != 1:
            raise ValueError("Unsupported collection")
        gen = items.generators[0]
        if gen.ifs or gen.is_async or not isinstance(gen.iter, ast.Attribute) or ast.unparse(gen.iter.value) != "user_file":
            raise ValueError("Cannot infer count from filtered or indirect relationship")
        terms.append({"name":gen.iter.attr, "source":ast.get_source_segment(source, binding), "line":binding.lineno})
    return {"function":fn.name, "guard":ast.unparse(check.test), "line":check.lineno, "anyOf":terms,
            "trueReturnLine":check.body[0].lineno, "falseReturnLine":fn.body[-1].lineno}


def predict(file, terms, available):
    reads = {}
    for name in terms:
        if name in available:
            reads[name] = bool(getattr(file, name))
            if reads[name]:
                return {"value":True, "reads":reads}
    return {"value":False if len(reads) == len(terms) else None, "reads":reads}


def main():
    guard = extract(CACHE / "onyx.py")
    names = [t["name"] for t in guard["anyOf"]]
    scopes = {"neither":set(), "projectOnly":{"projects"}, "assistantOnly":{"assistants"}, "both":set(names)}

    def observe(file):
        return {k: predict(file, names, available) for k, available in scopes.items()}

    cases = onyx(CACHE, list(product(range(4), repeat=2)), observe)
    totals = {}
    for label in scopes:
        preds = [r["predictionBeforeDelete"][label] for r in cases]
        totals[label] = {"correct":sum(p["value"] == r["hasAssociations"] for p,r in zip(preds,cases)),
                         "unknown":sum(p["value"] is None for p in preds),
                         "wrong":sum(p["value"] is not None and p["value"] != r["hasAssociations"] for p,r in zip(preds,cases)),
                         "relationshipReads":sum(len(p["reads"]) for p in preds)}
    assert totals["both"] == {"correct":16, "unknown":0, "wrong":0, "relationshipReads":20}
    assert totals["projectOnly"]["unknown"] == totals["assistantOnly"]["unknown"] == 4
    assert totals["neither"]["unknown"] == 16
    (HERE / "guard-probe.json").write_text(json.dumps({"guard":guard,"totals":totals,"cases":cases}, indent=2)+"\n",
                                          encoding="utf-8")
    print(totals)


if __name__ == "__main__":
    main()

