"""Find potential output sites and lexically enclosing if arms from observed JSON values."""
import argparse
import ast
from bisect import bisect_right
from collections import defaultdict
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import re


def norm(value):
    return value.replace("_", "").casefold()


@dataclass(frozen=True)
class Guard:
    line: int
    condition: str
    arm: bool


@dataclass(frozen=True)
class Site:
    file: str
    line: int
    guards: tuple


class Index:
    def __init__(self):
        self.sites = defaultdict(set)
        self.templates = defaultdict(set)
        self.files = {}
        self.skipped = {}

    def query(self, kind, value, field=""):
        sites = set()
        values = value if isinstance(value, list) else [value]
        for item in values:
            if type(item) not in (bool, str, int):
                continue
            key = norm(field) if kind == "field" else ""
            atom = item.casefold() if kind == "return" and isinstance(item, str) else item
            sites.update(self.sites.get((kind, key, type(atom), atom), ()))
            if kind == "message" and isinstance(item, str):
                for prefix, matches in self.templates.items():
                    if item.startswith(prefix) and len(item) > len(prefix):
                        sites.update(matches)
        ordered = sorted(sites, key=lambda x: (x.file, x.line, repr(x.guards)))
        if not ordered:
            state = "no_site"
        elif len(ordered) > 1:
            state = "multiple_sites"
        else:
            state = "guarded_site" if ordered[0].guards else "site_only"
        return {"state": state, "candidates": [asdict(site) for site in ordered]}

    def add_file(self, path, label):
        source = path.read_text(encoding="utf-8-sig")
        if label in self.files:
            raise ValueError(f"Duplicate source label: {label}")
        self.files[label] = hashlib.sha256(source.encode()).hexdigest()
        def emit(kind, field, value, line, guards):
            site = Site(label, line, tuple(guards))
            if kind == "prefix":
                self.templates[value].add(site)
            else:
                self.sites[kind, norm(field), type(value), value].add(site)
        if path.suffix == ".py":
            try:
                tree = ast.parse(source)
            except SyntaxError as exc:
                self.skipped[label] = str(exc)
                return
            scan_python(tree, emit)
        else:
            if not scan_braces(source, emit):
                self.skipped[label] = "unbalanced or unsupported delimiters"


def scan_python(tree, emit):
    def visit(node, guards):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            guards = ()
        if isinstance(node, ast.If):
            condition = ast.unparse(node.test)
            for body, arm in ((node.body, True), (node.orelse, False)):
                for child in body:
                    visit(child, (*guards, Guard(node.lineno, condition, arm)))
            return
        if isinstance(node, ast.Return):
            value = node.value
            fields = []
            if isinstance(value, ast.Call):
                fields = [(kw.arg, kw.value) for kw in value.keywords]
            elif isinstance(value, ast.Dict):
                fields = [(k.value, v) for k, v in zip(value.keys, value.values)
                          if isinstance(k, ast.Constant) and isinstance(k.value, str)]
            for key, expr in fields:
                if key and isinstance(expr, ast.Constant):
                    emit("field", key, expr.value, expr.lineno, guards)
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                emit("return", "", value.value.casefold(), node.lineno, guards)
        if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
            args = node.exc.args
            if args and isinstance(args[0], ast.Constant) and isinstance(args[0].value, str):
                emit("message", "", args[0].value, args[0].lineno, guards)
        for child in ast.iter_child_nodes(node):
            visit(child, guards)
    visit(tree, ())


# Only balanced braced if bodies and a small number of output expressions are indexed.
# Treat comments and quoted text as units so braces and examples inside them cannot open a block.
TOKEN = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\x60(?:\\.|[^\x60\\])*\x60|[A-Za-z_$][\w$]*|\d+|[^\s]''')
SUFFIXES = {".py", ".cs", ".ts", ".js"}


def scan_braces(source, emit):
    matches = [m for m in TOKEN.finditer(source) if not m[0].startswith(("//", "/*"))]
    t = [m[0] for m in matches]
    newlines = [m.start() for m in re.finditer("\n", source)]
    def line(i):
        return 1 + bisect_right(newlines, matches[i].start())
    stack, ends = [], {}
    pairs = {")": "(", "]": "[", "}": "{"}
    for i, token in enumerate(t):
        if token in ("{", "[", "("):
            stack.append(i)
        elif token in pairs:
            if not stack or t[stack[-1]] != pairs[token]:
                return False
            ends[stack.pop()] = i
    if stack:
        return False

    blocks = {}
    json_objects = set()
    for i, token in enumerate(t):
        if token == "if" and t[i+1:i+2] == ["("]:
            close = ends[i+1]
            if t[close+1:close+2] == ["{"]:
                expr = source[matches[i+1].end():matches[close].start()].strip()
                blocks[close+1] = Guard(line(i), expr, True)
                after = ends[close+1]+1
                if t[after:after+2] == ["else", "{"]:
                    blocks[after+1] = Guard(line(i), expr, False)
        if t[i:i+3] == ["json", "(", "{"] or t[i:i+2] == ["return", "{"]:
            json_objects.add(i+2 if token == "json" else i+1)

    braces, guards = [], []
    for i, token in enumerate(t):
        if token == "{":
            braces.append(i)
            if i in blocks:
                guards.append(blocks[i])
        elif token == "}":
            if braces.pop() in blocks:
                guards.pop()
        elif t[i:i+3] == ["AddDomainEvent", "(", "new"] and t[i+4:i+5] == ["("]:
            emit("event", "", t[i+3], line(i), guards)
        elif t[i:i+1] == ["return"] and t[i+2:i+3] == ["."] and t[i+4:i+5] == [";"]:
            emit("return", "", t[i+3].casefold(), line(i), guards)
        elif token in ("status", "code") and i and t[i-1] == "." and t[i+1:i+2] == ["("] and t[i+3:i+4] == [")"] and t[i+2].isdigit():
            emit("status", "", int(t[i+2]), line(i), guards)
        elif braces and braces[-1] in json_objects and t[i+1:i+2] == [":"] and i+2 < len(t):
            literal = t[i+2]
            if literal[0] in "\"'" and "\\" not in literal:
                emit("field", token.strip("\"'"), literal[1:-1], line(i), guards)
        elif t[i:i+2] == ["throw", "new"] and t[i+3:i+4] == ["("]:
            parts = t[i+4:i+7]
            if parts and parts[0] == "$" and len(parts) >= 3 and parts[2] == ")":
                # A single trailing interpolated field with a nonempty static prefix.
                m = re.fullmatch(r'"([^"{}\\]+)\{[\w.]+\}"', parts[1])
                if m:
                    emit("prefix", "", m[1], line(i), guards)
            elif len(parts) >= 2 and parts[1] == ")" and parts[0].startswith('"'):
                emit("message", "", parts[0][1:-1], line(i), guards)
    return True


def build_index(paths, base):
    files = set()
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(path)
        files.update(f.resolve() for f in (path.rglob("*") if path.is_dir() else [path])
                     if f.is_file() and f.suffix in SUFFIXES)
    index = Index()
    for f in sorted(files):
        label = f.relative_to(base).as_posix() if f.is_relative_to(base) else f.as_posix()
        index.add_file(f, label)
    return index


def records(path):
    if path.suffix == ".jsonl":
        with path.open(encoding="utf-8-sig") as stream:
            for line in stream:
                yield json.loads(line)
    else:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        yield from (data if isinstance(data, list) else [data])


def select(obj, path):
    for key in path.split("."):
        if not isinstance(obj, dict) or key not in obj:
            raise KeyError(path)
        obj = obj[key]
    return obj


def compare_branch_runs(runs):
    """Compare one action and source version. Missing and mixed-arm runs stay unclassified."""
    locations = sorted({hit["line"] for run in runs for hit in run["guards"]})
    contrasts = []
    for line in locations:
        arms = {False: [], True: []}
        unknown = []
        for run in runs:
            seen = {h["arm"] for h in run["guards"] if h["line"] == line}
            if len(seen) != 1:
                unknown.append(run["id"])
                continue
            arms[seen.pop()].append(run)
        if not all(arms.values()):
            continue
        outputs = {arm: {json.dumps(r["output"], sort_keys=True) for r in rows}
                   for arm, rows in arms.items()}
        if outputs[True].isdisjoint(outputs[False]):
            contrasts.append({"line": line, "true_runs": [r["id"] for r in arms[True]],
                              "false_runs": [r["id"] for r in arms[False]], "unclassified": unknown,
                              "true_outputs": [json.loads(x) for x in sorted(outputs[True])],
                              "false_outputs": [json.loads(x) for x in sorted(outputs[False])]})
    return contrasts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, action="append", required=True)
    p.add_argument("--records", type=Path, required=True)
    p.add_argument("--field", required=True, help="Dotted observation path, e.g. actual.events")
    p.add_argument("--kind", choices=["event","return","field","status","message"], required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    index = build_index(args.source, Path.cwd().resolve())
    rows = []
    for n, row in enumerate(records(args.records), 1):
        try:
            value = select(row, args.field)
        except KeyError:
            rows.append({"row": n, "state": "missing_field", "candidates": []})
            continue
        rows.append({"row": n, "value": value, **index.query(args.kind, value, args.field.split(".")[-1])})
    args.output.write_text(json.dumps({"source_sha256_lf": index.files, "skipped": index.skipped,
                                       "rows": rows}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
