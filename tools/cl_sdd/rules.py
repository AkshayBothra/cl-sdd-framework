"""`sync-rules`: generate the agent rule packs (CLAUDE.md, AGENTS.md, Cursor) from rules/cl-sdd-rules.md."""
from __future__ import annotations

import sys
from pathlib import Path

SOURCE = "rules/cl-sdd-rules.md"
HEADER = "<!-- GENERATED from rules/cl-sdd-rules.md by cl-sdd sync-rules. Do not edit. -->"
CURSOR_FRONT_MATTER = (
    "---\n"
    "description: CL-SDD v1.4 Closed-Loop Spec-Driven Development Governance & Security Contract\n"
    'globs: ["**/*"]\n'
    "alwaysApply: true\n"
    "---\n"
)
TARGETS = {"claude": "CLAUDE.md", "agents": "AGENTS.md", "cursor": ".cursor/rules/cl-sdd.mdc"}


class RulesError(Exception):
    """Usage or environment problem (e.g. the source file is missing)."""


def render(target: str, source: str) -> str:
    if target not in TARGETS:
        raise ValueError(f"unknown target {target!r}")
    body = HEADER + "\n" + source
    return CURSOR_FRONT_MATTER + body if target == "cursor" else body


def _norm(text: str) -> str:
    return text.replace("\r\n", "\n")


def _read_source(root: Path) -> str:
    path = root / SOURCE
    try:
        return _norm(path.read_bytes().decode("utf-8"))
    except FileNotFoundError:
        raise RulesError(f"source {SOURCE} not found under {root}") from None
    except (OSError, UnicodeDecodeError) as exc:
        raise RulesError(f"cannot read {SOURCE}: {exc}") from None


def _current(path: Path) -> str | None:
    try:
        return _norm(path.read_bytes().decode("utf-8"))
    except (FileNotFoundError, UnicodeDecodeError):
        return None


def _stale(root: Path) -> list[tuple[str, Path, str]]:
    source = _read_source(root)
    out = []
    for target, rel in TARGETS.items():
        want = render(target, source)
        if _current(root / rel) != want:
            out.append((rel, root / rel, want))
    return out


def check(root: Path) -> list[str]:
    """Relative paths (posix) of generated files that are missing or out of date."""
    return [rel for rel, _, _ in _stale(Path(root))]


def sync(root: Path) -> list[str]:
    """Write generated files whose content differs (LF, UTF-8); return the paths written."""
    written = []
    for rel, path, want in _stale(Path(root)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(want.encode("utf-8"))
        written.append(rel)
    return written


def cmd_sync_rules(argv: list[str]) -> int:
    if any(a != "--check" for a in argv):
        print("usage: cl-sdd sync-rules [--check]", file=sys.stderr)
        return 2
    root = Path.cwd()
    try:
        if argv:
            stale = check(root)
            for rel in stale:
                print(rel)
            if stale:
                print("run: cl-sdd sync-rules", file=sys.stderr)
                return 1
            return 0
        for rel in sync(root):
            print(rel)
        return 0
    except (RulesError, OSError) as exc:
        print(f"cl-sdd sync-rules: {exc}", file=sys.stderr)
        return 2
