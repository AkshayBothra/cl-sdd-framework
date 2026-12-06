"""`mutate`: seed small defects into the deliverable and report how many the test bed catches.

A measurement, not a gate: exits 0 whatever the score; non-zero only for errors."""
from __future__ import annotations

import ast
import io
import json
import os
import re
import shutil
import sys
import tempfile
import tokenize
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

from .config import Config, ConfigError, load_config
from .hashing import deliverable_hash, iter_files
from .spec import SpecError, load_spec
from .trace import SPEC_ID_RE
from .verify import _rmtree, _run_one_suite

MUTANT_TIMEOUT_S = 300  # per mutant test run; module constant so tests can shorten it
BASELINE_TIMEOUT_S = 1800  # baseline and canary runs (unmutated, so allowed to be slower)
CANARY_SOURCE = "raise SystemExit('cl-sdd canary: mutated copy was imported')" + chr(10)

_CMP_FLIP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}
_BOOL_FLIP = {"and": "or", "or": "and"}
_COPY_SKIP = {".git", "__pycache__", ".pytest_cache"}


class MutateError(Exception):
    """Usage or environment problem that makes the measurement impossible."""


@dataclass(frozen=True)
class Mutant:
    lineno: int  # 1-based
    col: int  # 0-based character column
    op: str
    description: str
    source: str


def _line_starts(text: str) -> list[int]:
    starts, pos = [0], 0
    for m in re.finditer(r"\n", text):
        pos = m.end()
        starts.append(pos)
    return starts


def generate_mutants(source: str) -> list[Mutant]:
    """All mutants of `source`, each produced by splicing the original text at one AST span,
    so comments and formatting elsewhere are untouched. Mutants that do not compile are
    dropped. Order: (line, col, op). Raises SyntaxError if `source` does not parse."""
    tree = ast.parse(source)
    starts = _line_starts(source)
    lines = source.split("\n")

    def off(lineno: int, byte_col: int) -> int:
        # ast columns are UTF-8 byte offsets; convert to a character offset
        line = lines[lineno - 1].encode("utf-8")
        return starts[lineno - 1] + len(line[:byte_col].decode("utf-8", errors="ignore"))

    def start(n) -> int:
        return off(n.lineno, n.col_offset)

    def end(n) -> int:
        return off(n.end_lineno, n.end_col_offset)

    toks = [(starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1], t.string)
            for t in tokenize.generate_tokens(io.StringIO(source).readline)
            if t.type in (tokenize.OP, tokenize.NAME)]

    def find_tok(lo: int, hi: int, wanted) -> tuple[int, int, str] | None:
        for s, e, text in toks:
            if s >= lo and e <= hi and text in wanted:
                return s, e, text
        return None

    found: list[tuple[int, int, str, str, int, int, str]] = []  # (line, col, op, desc, s, e, repl)

    def add(op: str, desc: str, s: int, e: int, repl: str) -> None:
        line = source.count("\n", 0, s) + 1
        found.append((line, s - starts[line - 1], op, desc, s, e, repl))

    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            prev = node.left
            for op_node, comp in zip(node.ops, node.comparators):
                hit = find_tok(end(prev), start(comp), _CMP_FLIP)
                if hit:
                    s, e, text = hit
                    add("cmp_flip", f"`{text}` -> `{_CMP_FLIP[text]}`", s, e, _CMP_FLIP[text])
                prev = comp
        elif isinstance(node, ast.BoolOp):
            for a, b in zip(node.values, node.values[1:]):
                hit = find_tok(end(a), start(b), _BOOL_FLIP)
                if hit:
                    s, e, text = hit
                    add("bool_flip", f"`{text}` -> `{_BOOL_FLIP[text]}`", s, e, _BOOL_FLIP[text])
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            s = start(node)
            add("not_drop", "removed `not`", s, s + 3, "")
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            add("const_bump", f"`{node.value}` -> `{node.value + 1}`",
                start(node), end(node), str(node.value + 1))
        elif (isinstance(node, ast.If) and len(node.body) == 1
              and isinstance(node.body[0], ast.Raise)):
            add("guard_drop", "guard body `raise ...` replaced by `pass`",
                start(node.body[0]), end(node.body[0]), "pass")

    out: list[Mutant] = []
    seen: set[tuple] = set()
    for line, col, op, desc, s, e, repl in sorted(found, key=lambda f: (f[0], f[1], f[2], f[3])):
        mutated = source[:s] + repl + source[e:]
        if mutated == source or (line, col, op, mutated) in seen:
            continue
        try:
            compile(mutated, "<mutant>", "exec")
        except (SyntaxError, ValueError):
            continue
        seen.add((line, col, op, mutated))
        out.append(Mutant(line, col, op, desc, mutated))
    return out


def _glob_re(glob: str) -> re.Pattern:
    g = glob.strip().removeprefix("./")
    if not any(c in g for c in "*?["):
        # exact file or bare directory: match it and anything under it
        return re.compile(re.escape(g.rstrip("/")) + r"(?:/.*)?\Z")
    if g.endswith("/"):
        g += "**"
    out, i = [], 0
    while i < len(g):
        if g.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif g.startswith("**", i):
            out.append(".*")
            i += 2
        elif g[i] == "*":
            out.append("[^/]*")
            i += 1
        elif g[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(g[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def _select_files(cfg: Config, spec, paths: list[str] | None) -> list[str]:
    root = cfg.root
    if paths:
        for p in paths:
            if (os.path.isabs(p) or PureWindowsPath(p).drive or PureWindowsPath(p).root
                    or ".." in PurePosixPath(p.replace("\\", "/")).parts):
                raise MutateError(f"--paths entry must be repo-relative without '..': {p!r}")
            if not (root / p).resolve().is_relative_to(root.resolve()):
                raise MutateError(f"--paths entry escapes the repository: {p!r}")
        try:
            files = iter_files(root, paths)
        except FileNotFoundError as exc:
            raise MutateError(str(exc)) from None
    else:
        pats = [_glob_re(g) for g in spec.manifest_globs]
        files = [f for f in iter_files(root, cfg.deliverable) if any(p.match(f) for p in pats)]
    files = [f for f in files if f.endswith(".py")]
    if not files:
        raise MutateError("no candidate .py files to mutate (check the spec's Context Manifest, "
                          "[verify].deliverable, or --paths)")
    return files


def _ignore_for(root: Path):
    def ignore(directory, names):
        rel = Path(directory).relative_to(root).parts
        skip = {n for n in names if n in _COPY_SKIP}
        if len(rel) == 2 and rel[0] == "specs" and "verification" in names:
            skip.add("verification")
        return skip
    return ignore


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def _test_env(root: Path, work: Path) -> dict:
    env = dict(os.environ)
    if env.get("PYTHONPATH"):  # entries pointing into the real repo must point into the copy
        real = root.resolve()
        entries = []
        for entry in env["PYTHONPATH"].split(os.pathsep):
            try:
                rel = Path(entry).resolve().relative_to(real) if entry else None
            except (OSError, ValueError):
                rel = None
            entries.append(str(work / rel) if rel is not None else entry)
        env["PYTHONPATH"] = os.pathsep.join(entries)
    env["PYTHONDONTWRITEBYTECODE"] = "1"  # stale .pyc must not mask a mutant on a fast rerun
    return env


def run_mutate(cfg: Config, spec_id: str, paths: list[str] | None = None,
               max_mutants: int | None = None) -> int:
    root = cfg.root
    limit = max_mutants if max_mutants is not None else cfg.mutate_max
    spec = load_spec(root, spec_id)
    files = _select_files(cfg, spec, paths)

    mutants: list[tuple[str, bytes, Mutant]] = []  # (file, original bytes, mutant)
    for rel in files:
        raw = (root / rel).read_bytes()
        try:
            text = raw.decode("utf-8")
            generated = generate_mutants(text)
        except (UnicodeDecodeError, SyntaxError, ValueError):
            print(f"cl-sdd mutate: skipping {rel} (does not parse as UTF-8 Python)", file=sys.stderr)
            continue
        mutants += [(rel, raw, m) for m in generated]
    mutants.sort(key=lambda t: (t[0], t[2].lineno, t[2].col, t[2].op))
    mutants = mutants[:limit]
    if not mutants:
        raise MutateError("no mutants could be generated from the selected files")

    cmd = cfg.mutate_test_command
    tmp = Path(tempfile.mkdtemp(prefix="cl-sdd-mutate-"))
    survived: list[dict] = []
    timeout_lines: list[str] = []
    killed = timeouts = 0
    try:
        work = tmp / "repo"
        shutil.copytree(root, work, symlinks=True, ignore=_ignore_for(root))
        env = _test_env(root, work)
        code, output = _run_one_suite(cmd, work, timeout=BASELINE_TIMEOUT_S, env=env)
        if code != 0:
            tail = "\n".join(output.strip().splitlines()[-15:])
            raise MutateError("baseline test run failed; mutation score would be meaningless "
                              f"(exit {code}):\n{tail}")
        # Canary: if the tests still pass with every candidate file replaced by a module that
        # aborts on import, they never exercise the copy (PYTHONPATH, editable install, ...).
        originals = {rel: (work / rel).read_bytes() for rel in files}
        try:
            for rel in files:
                (work / rel).write_bytes(CANARY_SOURCE.encode("utf-8"))
            code, _ = _run_one_suite(cmd, work, timeout=BASELINE_TIMEOUT_S, env=env)
        finally:
            for rel, orig in originals.items():
                (work / rel).write_bytes(orig)
        if code == 0:
            raise MutateError("test command does not exercise the files under mutation "
                              "(check PYTHONPATH / editable installs, or the test command)")
        for rel, raw, m in mutants:
            target = work / rel
            try:
                target.write_bytes(m.source.encode("utf-8"))
                code, output = _run_one_suite(cmd, work, timeout=MUTANT_TIMEOUT_S, env=env)
            finally:
                target.write_bytes(raw)
            timed_out = code == -1 and "SUITE TIMED OUT" in output
            if code != 0:
                killed += 1
                timeouts += timed_out
                if timed_out:
                    timeout_lines.append(
                        f"{rel}:{m.lineno}: timeout (counted as killed): {m.description}")
            else:
                survived.append({"file": rel, "line": m.lineno, "col": m.col,
                                 "op": m.op, "description": m.description})
    finally:
        _rmtree(tmp)

    total = len(mutants)
    data = {"spec_id": spec_id, "total": total, "killed": killed, "timeouts": timeouts,
            "survived": survived, "rate": round(killed / total, 4),
            "test_command": cmd,
            "deliverable_hash": deliverable_hash(root, cfg.deliverable)}
    _write_json(spec.dir / "verification" / "mutation.json", data)
    print(f"{killed}/{total} mutants killed ({timeouts} by timeout)")
    for line in timeout_lines:
        print(line)
    for s in survived:
        print(f"{s['file']}:{s['line']}: {s['description']}")
    return 0


def cmd_mutate(argv: list[str]) -> int:
    usage = ("usage: cl-sdd mutate SPEC-### [--paths p ...] [--max N]\n"
             "  --paths: files named must be imported by the test command, otherwise the canary stops the run")
    spec_id, paths, max_n = None, None, None
    i = 0
    try:
        while i < len(argv):
            a = argv[i]
            if a == "--paths":
                paths = []
                i += 1
                while i < len(argv) and not argv[i].startswith("--"):
                    paths.append(argv[i])
                    i += 1
                if not paths:
                    raise ValueError
                continue
            if a == "--max":
                max_n = int(argv[i + 1])
                if max_n < 1:
                    raise ValueError
                i += 2
                continue
            if a.startswith("--") or spec_id is not None:
                raise ValueError
            spec_id = a
            i += 1
        if spec_id is None or not SPEC_ID_RE.match(spec_id):
            raise ValueError
    except (ValueError, IndexError):
        print(usage, file=sys.stderr)
        return 2
    try:
        cfg = load_config(Path.cwd())
        return run_mutate(cfg, spec_id, paths, max_n)
    except (ConfigError, SpecError, MutateError, OSError) as exc:
        print(f"cl-sdd mutate: {exc}", file=sys.stderr)
        return 2
