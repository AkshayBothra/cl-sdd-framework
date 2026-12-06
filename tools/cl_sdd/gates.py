"""`gates`: report each CL-SDD gate's state from GitHub and git records.

Anything not provable from those records is `pending`, never `passed`.
`GateStatus.gate` is an int 1-5; under solo-lite gates 2 and 3 are reported as one
combined row numbered 2 (name "2+3 Build & Verify").
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any, Callable, Literal

from .config import Config, ConfigError, load_config
from .hashing import deliverable_hash
from .spec import SpecError
from .trace import SPEC_ID_RE, extract_ids
from .verify import read_manifest

SOLO_PROFILES = ("solo-lite", "exploratory")
TEAM_PROFILES = ("team", "regulated", "oss")
PR_FIELDS = "number,title,headRefName,author,mergedBy,mergeCommit,mergedAt,files,reviews"
ACCEPT_RE = re.compile(
    r"^[ \t]*(?:\*\*)?[ \t]*Decision:?(?:\*\*)?:?[ \t]*(?:\*\*)?Accepted[ \t]*\.?(?:\*\*)?[ \t]*$",
    re.MULTILINE | re.IGNORECASE)
FENCE_RE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.MULTILINE | re.DOTALL)
PR_LIMIT = 200
FILES_CAP = 100  # GraphQL returns at most this many files per PR
G1_FILE_RE = re.compile(r"^specs/(?P<id>[^/]+)/Appendix-B(?:[-_.][^/]*)?$")


class GhUnavailable(Exception):
    """gh is missing or a gh command failed; the message is the reason."""


class GateError(Exception):
    pass


@dataclass(frozen=True)
class GateStatus:
    gate: int
    name: str
    state: Literal["passed", "pending", "failed"]
    evidence: str
    signer: str | None = None
    at: str | None = None


def _default_gh(root: Path) -> Callable[[list[str]], Any]:
    def gh(args: list[str]) -> Any:
        try:
            p = subprocess.run(["gh", *args], cwd=root, capture_output=True, text=True,
                               encoding="utf-8", timeout=120)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            raise GhUnavailable(f"gh unavailable: {exc}") from exc
        if p.returncode != 0:
            raise GhUnavailable(f"gh {' '.join(args[:2])} failed: "
                                f"{(p.stderr or p.stdout).strip()[:200]}")
        try:
            return json.loads(p.stdout)
        except ValueError as exc:
            raise GhUnavailable(f"gh returned non-JSON output: {exc}") from exc
    return gh


def _default_git(root: Path) -> Callable[[list[str]], str]:
    def git(args: list[str]) -> str:
        try:
            p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                               encoding="utf-8", timeout=120)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            raise GateError(f"git unavailable: {exc}") from exc
        if p.returncode != 0:
            raise GateError(f"git {args[0]} failed: {p.stderr.strip()[:200]}")
        return p.stdout
    return git


def _extract_at(root: Path, oid: str, paths: list[str], dest: Path) -> None:
    """Extract `paths` as of commit `oid` into dest (git archive piped through tarfile)."""
    try:
        p = subprocess.run(["git", "archive", "--format=tar", oid, "--", *paths], cwd=root,
                           capture_output=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as exc:
        raise GateError(f"git archive failed: {exc}") from exc
    if p.returncode != 0:
        raise GateError(f"git archive {oid[:12]} failed: "
                        f"{p.stderr.decode('utf-8', 'replace').strip()[:200]}")
    with tarfile.open(fileobj=BytesIO(p.stdout)) as tar:
        tar.extractall(dest, filter="data")


def _login(obj: Any) -> str | None:
    return obj.get("login") if isinstance(obj, dict) else None


def under_path(path: str, prefix: str) -> bool:
    a = [s for s in path.split("/") if s]
    b = [s for s in prefix.replace("\\", "/").split("/") if s not in ("", ".")]
    return bool(b) and a[:len(b)] == b


def _touches(pr: dict, prefixes: list[str]) -> bool:
    files = pr.get("files")
    return any(under_path(f.get("path", ""), p) for f in (files if isinstance(files, list) else [])
               if isinstance(f, dict) for p in prefixes)


def _names_spec(pr: dict, spec_id: str) -> bool:
    """The PR's title or head branch names spec_id (same extraction as `cl-sdd ci`)."""
    text = " ".join(str(pr.get(k) or "") for k in ("title", "headRefName"))
    return spec_id.upper() in extract_ids(text)


def _approved_by_other(pr: dict) -> str | None:
    """A non-author whose latest substantive review (COMMENTED/PENDING ignored) is APPROVED."""
    author = _login(pr.get("author"))
    latest: dict[str, tuple[str, int, str]] = {}
    reviews = pr.get("reviews")
    for i, r in enumerate(reviews if isinstance(reviews, list) else []):
        if not isinstance(r, dict) or r.get("state") in ("COMMENTED", "PENDING"):
            continue
        who = _login(r.get("author"))
        if not who:
            continue
        key = (str(r.get("submittedAt") or ""), i)
        if who not in latest or key >= latest[who][:2]:
            latest[who] = (*key, str(r.get("state")))
    for who, (_, _, state) in latest.items():
        if state == "APPROVED" and who != author:
            return who
    return None


def _short(h: str) -> str:
    return h[:12]


def _verify_state(cfg: Config, spec_id: str, impl: dict, extract) -> tuple[str, str]:
    manifest = read_manifest(cfg.root, spec_id)
    if manifest is None or not manifest.get("deliverable_hash"):
        return "pending", "no verification manifest"
    oid = (impl.get("mergeCommit") or {}).get("oid")
    if not oid:
        return "pending", f"PR #{impl.get('number')} has no merge commit"
    try:
        with tempfile.TemporaryDirectory(prefix="cl-sdd-gates-") as tmp:
            extract(cfg.root, oid, list(cfg.deliverable), Path(tmp))
            actual = deliverable_hash(Path(tmp), list(cfg.deliverable))
    except (GateError, OSError, RuntimeError, tarfile.TarError,
            subprocess.SubprocessError) as exc:
        return "pending", f"could not compute deliverable hash at {oid[:12]}: {exc}"
    want = manifest["deliverable_hash"]
    if actual != want:
        return "failed", (f"deliverable hash mismatch: manifest {_short(want)} vs "
                          f"merge commit {oid[:12]} {_short(actual)}")
    verdict = manifest.get("verdict")
    if verdict == "Pass":
        return "passed", f"manifest hash {_short(want)} matches merge commit, verdict Pass"
    return "failed", f"manifest hash matches but verdict is {verdict!r}"


def _g4(cfg: Config, spec_id: str, git) -> GateStatus:
    name = "4 Acceptance"
    rel = f"specs/{spec_id}/acceptance.md"
    if not (cfg.root / rel).is_file():
        return GateStatus(4, name, "pending", f"{rel} not found")
    try:
        committed = git(["show", f"HEAD:{rel}"])
    except (GateError, ValueError):
        return GateStatus(4, name, "pending", f"{rel} not committed")
    try:
        dirty = bool(git(["status", "--porcelain", "--", rel]).strip())
    except (GateError, ValueError):
        dirty = False
    note = " (working tree has uncommitted changes; committed content judged)" if dirty else ""
    if not ACCEPT_RE.search(FENCE_RE.sub("", committed)):
        return GateStatus(4, name, "pending",
                          f"committed {rel} has no 'Decision: Accepted' line{note}")
    try:
        signer = git(["log", "-1", "--format=%an", "HEAD", "--", rel]).strip()
        at = git(["log", "-1", "--format=%cI", "HEAD", "--", rel]).strip()
    except (GateError, ValueError) as exc:
        return GateStatus(4, name, "pending", f"git history unavailable: {exc}")
    if not signer:
        return GateStatus(4, name, "pending", f"{rel} not committed")
    return GateStatus(4, name, "passed",
                      f"committed {rel} records Decision: Accepted{note}", signer, at or None)


def _g5(gh) -> GateStatus:
    name = "5 Release"
    repo = gh(["repo", "view", "--json", "nameWithOwner"])
    slug = repo.get("nameWithOwner") if isinstance(repo, dict) else None
    if not isinstance(slug, str) or not slug:
        return GateStatus(5, name, "pending", "could not determine owner/repo")
    deps = gh(["api", f"repos/{slug}/deployments?environment=production"])
    if not isinstance(deps, list) or not deps or not isinstance(deps[0], dict):
        return GateStatus(5, name, "pending", "no production deployments")
    latest = deps[0]
    statuses = gh(["api", f"repos/{slug}/deployments/{latest.get('id')}/statuses"])
    if not isinstance(statuses, list) or not statuses or not isinstance(statuses[0], dict):
        return GateStatus(5, name, "pending",
                          f"latest production deployment {latest.get('id')} has no status")
    s0 = statuses[0]  # the API returns newest first
    if s0.get("state") == "success":
        return GateStatus(5, name, "passed",
                          f"production deployment {latest.get('id')} succeeded",
                          _login(s0.get("creator")), s0.get("created_at"))
    return GateStatus(5, name, "pending",
                      f"latest status of production deployment {latest.get('id')} "
                      f"is {s0.get('state')!r}")


def gate_status(cfg: Config, spec_id: str,
                gh: Callable[[list[str]], Any] | None = None,
                git: Callable[[list[str]], str] | None = None,
                extract: Callable[[Path, str, list[str], Path], None] | None = None,
                ) -> list[GateStatus]:
    """Rows for G1..G5 (solo-lite: G1, combined 2+3 as gate 2, G4, G5)."""
    if cfg.profile in SOLO_PROFILES:
        solo = True
    elif cfg.profile in TEAM_PROFILES:
        solo = False
    else:
        raise ConfigError(f"no gate rules for profile {cfg.profile!r}")
    gh = gh or _default_gh(cfg.root)
    git = git or _default_git(cfg.root)
    extract = extract or _extract_at

    rows: dict[int, GateStatus] = {}
    names = {1: "1 Spec approved", 2: "2 Build", 3: "3 Verify", 4: "4 Acceptance",
             5: "5 Release"}
    try:
        repo = gh(["repo", "view", "--json", "defaultBranchRef"])
        base = ((repo or {}).get("defaultBranchRef") or {}).get("name") \
            if isinstance(repo, dict) else None
        if not isinstance(base, str) or not base:
            raise GhUnavailable("could not determine the default branch")
        prs = gh(["pr", "list", "--state", "merged", "--base", base,
                  "--limit", str(PR_LIMIT), "--json", PR_FIELDS])
        prs = [p for p in prs if isinstance(p, dict)] if isinstance(prs, list) else []
        gh_err = None
    except GhUnavailable as exc:
        prs, gh_err = [], str(exc)

    gh_gates = (1, 2) if solo else (1, 2, 3)
    if gh_err:
        for g in gh_gates:
            rows[g] = GateStatus(g, "2+3 Build & Verify" if solo and g == 2 else names[g],
                                 "pending", f"GitHub unavailable: {gh_err}")
    else:
        # G1
        def _is_b(path: str) -> bool:
            m = G1_FILE_RE.match(path)
            return bool(m) and m.group("id") == spec_id
        g1 = [p for p in prs if any(isinstance(f, dict) and _is_b(f.get("path", ""))
                                    for f in p.get("files") or [])]
        if g1:
            p = max(g1, key=lambda x: x.get("mergedAt") or "")
            rows[1] = GateStatus(1, names[1], "passed",
                                 f"PR #{p.get('number')} merged touching Appendix-B",
                                 _login(p.get("mergedBy")), p.get("mergedAt"))
        else:
            rows[1] = GateStatus(1, names[1], "pending",
                                 "no merged PR touched Appendix-B for this spec")
        # G2 / G3
        impls = [p for p in prs if _touches(p, cfg.deliverable) and _names_spec(p, spec_id)]
        impl = max(impls, key=lambda x: x.get("mergedAt") or "") if impls else None
        trunc = None
        if len(prs) >= PR_LIMIT:
            trunc = (f"PR history truncated at {PR_LIMIT}; cannot prove latest "
                     "implementation PR")
        elif any(len(p.get("files") or []) >= FILES_CAP for p in prs):
            trunc = (f"a PR file list may be truncated at {FILES_CAP} files; cannot "
                     "prove latest implementation PR")
        if trunc:
            if solo:
                rows[2] = GateStatus(2, "2+3 Build & Verify", "pending", trunc)
            else:
                rows[2] = GateStatus(2, names[2], "pending", trunc)
                rows[3] = GateStatus(3, names[3], "pending", trunc)
        elif impl is None:
            ev = f"no merged PR naming {spec_id} in its title or branch touched the deliverable"
            if solo:
                rows[2] = GateStatus(2, "2+3 Build & Verify", "pending", ev)
            else:
                rows[2] = GateStatus(2, names[2], "pending", ev)
                rows[3] = GateStatus(3, names[3], "pending", ev)
        else:
            num, at, merger = impl.get("number"), impl.get("mergedAt"), _login(impl.get("mergedBy"))
            vstate, vev = _verify_state(cfg, spec_id, impl, extract)
            if solo:
                rows[2] = GateStatus(2, "2+3 Build & Verify", vstate,
                                     f"PR #{num}: {vev}", merger, at)
            else:
                approver = _approved_by_other(impl)
                if approver:
                    rows[2] = GateStatus(2, names[2], "passed",
                                         f"PR #{num} merged, approved by {approver}",
                                         approver, at)
                else:
                    rows[2] = GateStatus(2, names[2], "pending",
                                         f"PR #{num} merged without a non-author approval")
                if vstate == "passed" and not approver:
                    rows[3] = GateStatus(3, names[3], "pending",
                                         f"PR #{num}: {vev}; no non-author approval")
                elif vstate == "passed":
                    rows[3] = GateStatus(3, names[3], "passed", f"PR #{num}: {vev}",
                                         approver, at)
                else:
                    rows[3] = GateStatus(3, names[3], vstate, f"PR #{num}: {vev}",
                                         approver, at if vstate == "failed" else None)

    rows[4] = _g4(cfg, spec_id, git)
    try:
        rows[5] = _g5(gh)
    except (GhUnavailable, AttributeError, TypeError) as exc:
        rows[5] = GateStatus(5, names[5], "pending", f"GitHub unavailable: {exc}")
    return [rows[g] for g in sorted(rows)]


def _format(rows: list[GateStatus]) -> str:
    head = ["Gate", "Name", "State", "Signer", "At", "Evidence"]
    body = [[str(r.gate), r.name, r.state, r.signer or "-", r.at or "-", r.evidence]
            for r in rows]
    widths = [max(len(x[i]) for x in [head, *body]) for i in range(5)]
    lines = []
    for row in [head, *body]:
        lines.append("  ".join(c.ljust(widths[i]) for i, c in enumerate(row[:5]))
                     + "  " + row[5])
    return "\n".join(lines)


def cmd_gates(argv: list[str]) -> int:
    if len(argv) != 1 or not SPEC_ID_RE.match(argv[0]):
        print("usage: cl-sdd gates SPEC-###", file=sys.stderr)
        return 2
    spec_id = argv[0]
    try:
        root = Path.cwd()
        cfg = load_config(root)
        if not (root / "specs" / spec_id).is_dir():
            raise SpecError(f"{spec_id}: spec directory not found at "
                            f"{root / 'specs' / spec_id}")
        rows = gate_status(cfg, spec_id)
    except (ConfigError, SpecError, GateError, GhUnavailable, OSError, ValueError,
            subprocess.SubprocessError) as exc:
        print(f"cl-sdd gates: {exc}", file=sys.stderr)
        return 2
    print(_format(rows))
    return 0
