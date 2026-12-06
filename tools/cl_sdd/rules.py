"""`sync-rules`: generate the agent rule packs (CLAUDE.md, AGENTS.md, Cursor) from rules/cl-sdd-rules.md.

A target file is *managed* only when it contains the exact GENERATED header line. A target
that exists without it (e.g. a CLAUDE.md the adopter hand-merged the rules into) is
*unmanaged*: it is never overwritten, and it is reported, not failed.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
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
MIGRATE_HINT = ("to let CL-SDD manage it: move custom content into rules/cl-sdd-rules.md, "
                "delete the file, run cl-sdd sync-rules")


class RulesError(Exception):
    """Usage or environment problem (e.g. the source file is missing)."""


@dataclass(frozen=True)
class RulesStatus:
    """Relative (posix) paths per category, in TARGETS order."""
    stale: list[str]      # managed (has the header) but content differs: sync rewrites it
    missing: list[str]    # absent: sync creates it
    unmanaged: list[str]  # exists without the header line: sync never touches it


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


def _classify(root: Path) -> list[tuple[str, str, Path, str]]:
    """(category, rel, path, wanted) for every target; category in ok/stale/missing/unmanaged."""
    source = _read_source(root)
    out = []
    for target, rel in TARGETS.items():
        path, want = root / rel, render(target, source)
        try:
            raw = path.read_bytes()
        except FileNotFoundError:
            out.append(("missing", rel, path, want))
            continue
        try:
            text = _norm(raw.decode("utf-8"))
        except UnicodeDecodeError:
            out.append(("unmanaged", rel, path, want))
            continue
        if HEADER not in text.split("\n"):
            out.append(("unmanaged", rel, path, want))
        else:
            out.append(("ok" if text == want else "stale", rel, path, want))
    return out


def status(root: Path) -> RulesStatus:
    rows = _classify(Path(root))
    pick = lambda cat: [rel for c, rel, _, _ in rows if c == cat]  # noqa: E731
    return RulesStatus(stale=pick("stale"), missing=pick("missing"), unmanaged=pick("unmanaged"))


def check(root: Path) -> list[str]:
    """Generated files sync would write: stale-managed or missing (unmanaged ones excluded)."""
    return [rel for c, rel, _, _ in _classify(Path(root)) if c in ("stale", "missing")]


def sync(root: Path) -> list[str]:
    """Write stale-managed and missing files (LF, UTF-8); return the paths written.
    Unmanaged files are never written."""
    written = []
    for cat, rel, path, want in _classify(Path(root)):
        if cat in ("stale", "missing"):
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
        st = status(root)
        if argv:
            for rel in st.stale:
                print(rel)
            for rel in st.missing:
                print(f"note: missing: {rel} (run: cl-sdd sync-rules to create it)",
                      file=sys.stderr)
            for rel in st.unmanaged:
                print(f"note: unmanaged: {rel} (no GENERATED header; {MIGRATE_HINT})",
                      file=sys.stderr)
            if st.stale:
                print("run: cl-sdd sync-rules", file=sys.stderr)
                return 1
            return 0
        for rel in sync(root):
            print(rel)
        for rel in st.unmanaged:
            print(f"skipped (unmanaged): {rel}")
        return 0
    except (RulesError, OSError) as exc:
        print(f"cl-sdd sync-rules: {exc}", file=sys.stderr)
        return 2
