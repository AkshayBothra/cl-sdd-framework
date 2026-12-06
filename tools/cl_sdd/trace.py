"""Traceability: find AC tags in tests, build and render the matrix, `trace` command."""
from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from .config import ConfigError, load_config
from .spec import Spec, SpecContentError, SpecError, load_spec

SPEC_ID_RE = re.compile(r"^(SPEC|SEC-HOTFIX)-\d{3,}$")
# Spec ids inside free text (PR title / branch). Same id shape as SPEC_ID_RE; delimited by any
# non-alphanumeric (so `feat/spec-001_calc` matches); case-insensitive, normalised to upper.
ID_IN_TEXT_RE = re.compile(r"(?<![A-Za-z0-9])((?:SPEC|SEC-HOTFIX)-\d{3,})(?![A-Za-z0-9])",
                           re.IGNORECASE)


def extract_ids(text: str) -> list[str]:
    """Spec ids named in `text`, upper-cased, de-duplicated, in order of appearance."""
    return list(dict.fromkeys(m.upper() for m in ID_IN_TEXT_RE.findall(text)))


@dataclass(frozen=True)
class TraceRow:
    ac: str
    tests: list[str]


@dataclass(frozen=True)
class TraceResult:
    rows: list[TraceRow]
    missing: list[str]
    unknown: list[str]


def _tag_re(spec_id: str) -> re.Pattern[str]:
    sep = "[-_]"
    body = sep.join(re.escape(p) for p in re.split(r"[-_]", spec_id))
    return re.compile(rf"(?<![A-Za-z0-9]){body}{sep}AC(\d+)", re.IGNORECASE)


def _test_defs(source: str) -> list[tuple[int, int, str]]:
    """(start_line, end_line, qualified name) for every test function, incl. decorators."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    found: list[tuple[int, int, str]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, f"{prefix}{child.name}::")
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if child.name.startswith("test_"):
                    start = min([child.lineno] + [d.lineno for d in child.decorator_list])
                    found.append((start, child.end_lineno or child.lineno,
                                  f"{prefix}{child.name}"))
                visit(child, f"{prefix}{child.name}::")
            else:
                visit(child, prefix)

    visit(tree, "")
    return found


def _owner(defs: list[tuple[int, int, str]], line: int) -> str | None:
    enclosing = [d for d in defs if d[0] <= line <= d[1]]
    if enclosing:
        return max(enclosing, key=lambda d: d[0])[2]  # innermost
    preceding = [d for d in defs if d[0] < line]
    if preceding:
        return max(preceding, key=lambda d: d[0])[2]
    return None


def find_tags(root: Path, spec_id: str) -> dict[str, list[str]]:
    root = Path(root)
    pattern = _tag_re(spec_id)
    tags: dict[str, set[str]] = {}
    tests_dir = root / "tests"
    if not tests_dir.is_dir():
        return {}
    for path in sorted(tests_dir.rglob("*.py")):
        source = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root).as_posix()
        defs = None
        for lineno, line in enumerate(source.splitlines(), start=1):
            for m in pattern.finditer(line):
                if defs is None:
                    defs = _test_defs(source)
                name = _owner(defs, lineno)
                tags.setdefault(f"AC{int(m.group(1))}", set()).add(
                    f"{rel}::{name}" if name else rel)
    return {ac: sorted(ids) for ac, ids in tags.items()}


def _ac_key(ac: str) -> int:
    return int(ac[2:])


def build_matrix(spec: Spec, tags: dict[str, list[str]]) -> TraceResult:
    rows = [TraceRow(ac, list(tags.get(ac, []))) for ac in spec.acs]
    missing = [r.ac for r in rows if not r.tests]
    unknown = sorted((ac for ac in tags if ac not in spec.acs), key=_ac_key)
    return TraceResult(rows, missing, unknown)


def render_matrix(spec: Spec, result: TraceResult) -> str:
    adrs = ", ".join(spec.adrs) or "N/A"
    lines = [
        f"# Traceability matrix: {spec.id}",
        "",
        "| Criterion | Test(s) | Code / change | Verification result | ADR(s) | Regulatory Control ID |",
        "|---|---|---|---|---|---|",
    ]
    for row in result.rows:
        tests = ", ".join(f"`{t}`" for t in row.tests) if row.tests else "**MISSING**"
        lines.append(f"| {spec.id} {row.ac} | {tests} | [Not recorded] | "
                     f"[Not recorded] | {adrs} | [Not recorded] |")
    if result.unknown:
        lines += ["", "Tests tagged with criteria this spec does not define: "
                  + ", ".join(f"{spec.id}-{a}" for a in result.unknown)]
    return "\n".join(lines) + "\n"


def cmd_trace(argv: list[str]) -> int:
    write = "--write" in argv
    rest = [a for a in argv if a != "--write"]
    if len(rest) != 1 or not SPEC_ID_RE.match(rest[0]):
        print("usage: cl-sdd trace SPEC-### [--write]", file=sys.stderr)
        return 2
    spec_id = rest[0]
    root = Path.cwd()
    try:
        load_config(root)
        spec = load_spec(root, spec_id)
    except SpecContentError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    except (ConfigError, SpecError) as exc:
        print(f"cl-sdd trace: {exc}", file=sys.stderr)
        return 2
    result = build_matrix(spec, find_tags(root, spec_id))
    text = render_matrix(spec, result)
    print(text, end="")
    if write:
        (spec.dir / "traceability.md").write_text(text, encoding="utf-8", newline="\n")
    for ac in result.missing:
        print(f"FAIL: no test tagged {spec_id}-{ac}", file=sys.stderr)
    for ac in result.unknown:
        print(f"FAIL: test tagged {spec_id}-{ac} but the spec defines no {ac}",
              file=sys.stderr)
    return 1 if result.missing or result.unknown else 0
