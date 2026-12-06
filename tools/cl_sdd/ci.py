"""`ci`: the free, deterministic PR checks (spec id, trace, Gate 3 binding, spike guard, rules sync).

Output is one line per result: `PASS|FAIL|SKIP|WARN <check>: <reason>`. Exit 1 if any FAIL.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from . import rules
from .config import Config, ConfigError, load_config
from .gates import under_path
from .hashing import deliverable_hash
from .spec import SpecContentError, SpecError, load_spec
from .trace import build_matrix, extract_ids, find_tags
from .verify import read_manifest

SPIKE_RE = re.compile(r"^[ \t]*(?:from|import)[ \t]+spikes\b", re.MULTILINE)
ADOPT = "chore/adopt-cl-sdd"
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv"}

Result = tuple[str, str, str]  # status, check, reason


def _gha_escape(message: str) -> str:
    """Escape a GitHub workflow-command message so it cannot end the annotation early."""
    return message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _changed_files(root: Path, base: str) -> list[str]:
    try:
        p = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", f"{base}...HEAD"], cwd=root,
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"git unavailable: {exc}") from exc
    if p.returncode != 0:
        raise RuntimeError(f"git diff against {base!r} failed: "
                           f"{(p.stderr or p.stdout).strip()[:200]}")
    return [f.replace("\\", "/") for f in p.stdout.split("\x00") if f]


def _trace(root: Path, spec_id: str) -> Result:
    check = f"trace {spec_id}"
    try:
        spec = load_spec(root, spec_id)
        result = build_matrix(spec, find_tags(root, spec_id))
    except SpecError as exc:  # includes SpecContentError
        return "FAIL", check, str(exc)
    if result.missing or result.unknown:
        parts = []
        if result.missing:
            parts.append(f"{len(result.missing)} AC without a tagged test ({', '.join(result.missing)})")
        if result.unknown:
            parts.append(f"{len(result.unknown)} tag for an undefined AC ({', '.join(result.unknown)})")
        return "FAIL", check, "; ".join(parts)
    return "PASS", check, f"{len(result.rows)} AC(s) covered"


def _binding(cfg: Config, spec_id: str, current: str | None, err: str | None) -> Result:
    check = f"verify-binding {spec_id}"
    manifest = read_manifest(cfg.root, spec_id)
    if manifest is None:
        return "FAIL", check, "no verification manifest"
    verdict = manifest.get("verdict")
    if verdict != "Pass":
        return "FAIL", check, f"verdict is {verdict}"
    if current is None:
        return "FAIL", check, err or "cannot hash deliverable"
    recorded = str(manifest.get("deliverable_hash", ""))
    if recorded != current:
        return ("FAIL", check, f"deliverable changed after verification "
                f"(verified {recorded[:12] or 'none'}, now {current[:12]})")
    return "PASS", check, f"manifest verdict Pass matches current code ({current[:12]})"


def _spike_guard(root: Path) -> Result:
    hits: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS
                             and not (rel_dir == Path(".") and d == "spikes"))
        for name in sorted(filenames):
            if not name.endswith(".py"):
                continue
            path = Path(dirpath) / name
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for m in SPIKE_RE.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                hits.append(f"{path.relative_to(root).as_posix()}:{line}")
    if hits:
        return "FAIL", "spike-guard", "production code imports spikes: " + ", ".join(hits)
    return "PASS", "spike-guard", "no imports of spikes outside spikes/"


def _rules_sync(root: Path) -> list[Result]:
    """Stale managed files FAIL; missing or unmanaged (hand-merged) files only WARN."""
    try:
        st = rules.status(root)
    except (rules.RulesError, OSError) as exc:
        return [("FAIL", "rules-sync", str(exc))]
    out: list[Result] = []
    if st.stale:
        out.append(("FAIL", "rules-sync", "out of date: " + ", ".join(st.stale)
                    + " (run: cl-sdd sync-rules)"))
    notes = ([f"missing: {', '.join(st.missing)}"] if st.missing else []) + \
        ([f"unmanaged (no GENERATED header): {', '.join(st.unmanaged)}"] if st.unmanaged else [])
    if notes:
        out.append(("WARN", "rules-sync", "; ".join(notes) + f" — {rules.MIGRATE_HINT}"))
    return out or [("PASS", "rules-sync", "generated rule files are current")]


def run_checks(root: Path, pr_text: str, base: str) -> list[Result]:
    cfg = load_config(root)
    out: list[Result] = []
    adopt = ADOPT in pr_text.lower()
    ids: list[str] = []
    if not adopt:
        found = extract_ids(pr_text)
        ids = [i for i in found if (root / "specs" / i).is_dir()]
        missing = [i for i in found if i not in ids]
        if not found:
            out.append(("FAIL", "spec-id", "PR title or branch must reference a SPEC-### "
                        "or SEC-HOTFIX-### id"))
        elif missing:
            out.append(("FAIL", "spec-id", "no specs/<ID>/ directory for " + ", ".join(missing)))
        else:
            out.append(("PASS", "spec-id", ", ".join(found)))

    changed: list[str] | None = None
    diff_err = None
    try:
        changed = _changed_files(root, base)
    except RuntimeError as exc:
        diff_err = str(exc)
        out.append(("FAIL", "diff", diff_err))
    hit = [f for f in (changed or []) if any(under_path(f, p) for p in cfg.deliverable)]
    touched = bool(hit)
    if adopt and hit:
        out.append(("FAIL", "adopt", "adoption PR must not change the deliverable "
                    f"({', '.join(hit[:5])})"))
    elif adopt:
        out.append(("SKIP", "spec-id", f"adoption PR ({ADOPT})"))

    for spec_id in ids:
        out.append(_trace(root, spec_id))
    current = hash_err = None
    if touched:
        try:
            current = deliverable_hash(root, cfg.deliverable)
        except (OSError, ValueError) as exc:
            hash_err = f"cannot hash deliverable: {exc}"
    for spec_id in ids:
        if diff_err is not None:
            out.append(("FAIL", f"verify-binding {spec_id}", f"cannot tell if deliverable "
                        f"changed ({diff_err})"))
        elif not touched:
            out.append(("SKIP", f"verify-binding {spec_id}", "no deliverable change"))
        else:
            out.append(_binding(cfg, spec_id, current, hash_err))

    out.append(_spike_guard(root))
    out.extend(_rules_sync(root))

    for spec_id in ids:
        check = f"behaviour-doc {spec_id}"
        if not touched:
            out.append(("SKIP", check, "no deliverable change"))
            continue
        try:
            area = load_spec(root, spec_id).area
        except SpecError:
            area = None
        if not area:
            out.append(("SKIP", check, "spec has no feature area"))
            continue
        doc = f"docs/behaviour/{area}.md"
        if doc in (changed or []):
            out.append(("PASS", check, f"{doc} updated"))
        else:
            out.append(("WARN", check, f"deliverable changed but {doc} was not updated"))
    return out


def cmd_ci(argv: list[str]) -> int:
    pr_text = base = None
    it = iter(argv)
    try:
        for a in it:
            if a == "--pr-text":
                pr_text = next(it)
            elif a == "--base":
                base = next(it)
            else:
                raise ValueError(a)
    except (StopIteration, ValueError):
        pr_text = None
    if pr_text is None or not base:
        print('usage: cl-sdd ci --pr-text "<title> <branch>" --base <ref>', file=sys.stderr)
        return 2
    try:
        results = run_checks(Path.cwd(), pr_text, base)
    except (ConfigError, SpecError, OSError) as exc:
        print(f"cl-sdd ci: {exc}", file=sys.stderr)
        return 2
    gha = os.environ.get("GITHUB_ACTIONS") == "true"
    for status, check, reason in results:
        # One line per result: a CR/LF in a reason must not start a new (command) line.
        print(f"{status} {check}: " + " ".join(reason.splitlines()))
        if gha and status in ("FAIL", "WARN"):
            print(f"::{'error' if status == 'FAIL' else 'warning'}::"
                  + _gha_escape(f"{check}: {reason}"))
    return 1 if any(s == "FAIL" for s, _, _ in results) else 0
