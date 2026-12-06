"""`verify`: run the blind verifier agent in an allowlisted workspace, write a hash-bound manifest.

A fast/integration suite exiting non-zero forces verdict Fail, except exit 5 (pytest: no tests
collected), which is recorded as 5 but treated as an empty suite, not a failure."""
from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .appctl import AppError, running_app
from .adapters import _IS_WINDOWS, _kill_tree, run_agent
from .config import Config, ConfigError, load_config
from .hashing import file_sha256
from .spec import SpecError, load_spec
from .trace import SPEC_ID_RE
from .workspace import WorkspaceError, build_workspace

PROMPT_PATH = Path(__file__).parent / "prompts" / "verifier.md"
SUITE_TIMEOUT_S = 1800  # module constant so tests can shorten it
VERDICT_RE = re.compile(
    r"^(?:\*\*Verdict:?\*\*:?|Verdict:)[ \t]*(Pass|Fail)\b", re.MULTILINE)


def _on_rm_error(func, path, exc):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        pass


def _rmtree(path: Path) -> None:
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=lambda f, p, e: _on_rm_error(f, p, e))
    else:  # pragma: no cover
        shutil.rmtree(path, onerror=lambda f, p, e: _on_rm_error(f, p, e))


NO_TESTS_EXIT = 5  # pytest's documented "no tests collected" exit code


def _suite_empty(code) -> bool:
    return code == NO_TESTS_EXIT


def _suite_failed(code) -> bool:
    """Non-zero exit forces Fail (R5), except exit 5 (empty suite: neither pass nor fail)."""
    return code is not None and code != 0 and not _suite_empty(code)


def _run_one_suite(cmd: str, cwd: Path, timeout: float | None = None,
                   env: dict | None = None) -> tuple[int, str]:
    """Run a shell command with a tree-killing timeout (default SUITE_TIMEOUT_S). Output
    goes to a temp file so a surviving grandchild holding a pipe cannot block us."""
    limit = SUITE_TIMEOUT_S if timeout is None else timeout
    kwargs: dict = {}
    if _IS_WINDOWS:
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    with tempfile.TemporaryFile() as buf:
        proc = subprocess.Popen(cmd, shell=True, cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=buf, stderr=subprocess.STDOUT, env=env, **kwargs)
        timed_out = False
        try:
            code = proc.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            timed_out = True
            _kill_tree(proc)
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            code = -1
        buf.seek(0)
        output = buf.read().decode("utf-8", errors="replace")
    if timed_out:
        output += f"\nSUITE TIMED OUT after {limit}s (process tree killed)\n"
    return code, output


def _run_suites(cfg: Config, out_file: Path) -> dict[str, int | None]:
    results: dict[str, int | None] = {}
    chunks: list[str] = []
    for name in ("fast", "integration"):
        cmd = (cfg.test_commands.get(name) or "").strip()
        if not cmd:
            results[name] = None
            chunks.append(f"== {name}: not configured (suite was NOT run) ==\n")
            continue
        code, output = _run_one_suite(cmd, cfg.root)
        results[name] = code
        note = ""
        if _suite_empty(code):
            note = f"no tests collected (exit {NO_TESTS_EXIT}) — not counted as a failure, not a pass\n"
            print(f"cl-sdd verify: {name} suite collected no tests (exit {NO_TESTS_EXIT}); "
                  "not counted as a failure", file=sys.stderr)
        chunks.append(f"== {name}: {cmd}\n{output}\n{note}== {name} exit code: {code} ==\n")
    out_file.write_text("\n".join(chunks), encoding="utf-8", newline="\n")
    return results


def _no_symlink_between(base: Path, path: Path) -> bool:
    """True if path is inside base and neither it nor any component below base is a symlink."""
    try:
        rel = path.relative_to(base)
    except ValueError:
        return False
    cur = base
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            return False
    return path.resolve().is_relative_to(base.resolve())


def _copy_adversarial(ws: Path, dest: Path) -> None:
    """Copy regular files from ws/tests/adversarial into dest; skip symlinks and escapes."""
    src_root = ws / "tests" / "adversarial"
    if not src_root.is_dir() or not _no_symlink_between(ws, src_root):
        return
    for dirpath, dirnames, filenames in os.walk(src_root, followlinks=False):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"
                       and _no_symlink_between(ws, Path(dirpath) / d)]
        for name in filenames:
            if name.endswith((".pyc", ".pyo")):
                continue
            f = Path(dirpath) / name
            if not f.is_file() or not _no_symlink_between(ws, f):
                continue
            target = dest / f.relative_to(src_root)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, target)


def _write_manifest(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_manifest(root: Path, spec_id: str) -> dict | None:
    path = Path(root) / "specs" / spec_id / "verification" / "manifest.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def verify(cfg: Config, spec_id: str, black_box: bool = False, keep: bool = False) -> int:
    mode = "black-box" if black_box else "white-box"
    root = cfg.root
    spec = load_spec(root, spec_id)
    if black_box and not (cfg.app_start or "").strip():  # fail fast, before the slow suites
        raise AppError("black-box verification needs an app command: set [app].start "
                       "in cl-sdd.config.toml (placeholders {port} and {db})")
    tmp = Path(tempfile.mkdtemp(prefix="cl-sdd-verify-"))
    try:
        ws = tmp / "workspace"
        wmanifest = build_workspace(cfg, spec, ws, black_box)
        started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        test_results = _run_suites(cfg, ws / "test-results.txt")
        template = (PROMPT_PATH.read_text(encoding="utf-8")
                    .replace("{spec_id}", spec_id).replace("{mode}", mode))
        t0 = time.monotonic()
        if black_box:
            with running_app(cfg, tmp) as base_url:
                result = run_agent(cfg, "verifier", template.replace("{base_url}", base_url),
                                   ws, env={"CL_SDD_BASE_URL": base_url})
        else:
            result = run_agent(cfg, "verifier", template.replace("{base_url}", "(none)"), ws)
        duration = time.monotonic() - t0
        if not result.ok:
            print(f"cl-sdd verify: verifier agent failed: {result.error}", file=sys.stderr)
            return 1
        report = ws / "verification" / "report.md"
        if not _no_symlink_between(ws, report) or not report.is_file():
            print("cl-sdd verify: verifier produced no verification/report.md", file=sys.stderr)
            return 1
        match = VERDICT_RE.search(report.read_text(encoding="utf-8", errors="replace"))
        if not match:
            print("cl-sdd verify: report.md has no 'Verdict: Pass|Fail' line", file=sys.stderr)
            return 1
        agent_verdict = match.group(1)
        failed = [n for n, c in test_results.items() if _suite_failed(c)]
        verdict = agent_verdict
        if failed:
            verdict = "Fail"
            print(f"cl-sdd verify: suite(s) failed or timed out: {', '.join(failed)}; "
                  f"verdict forced to Fail (agent said {agent_verdict})", file=sys.stderr)

        vdir = spec.dir / "verification"
        vdir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(report, vdir / "report.md")
        script = ws / "verification" / "acceptance-script.md"
        if script.is_file() and _no_symlink_between(ws, script):
            shutil.copyfile(script, vdir / "acceptance-script.md")
        suite = "e2e" if black_box else "integration"
        _copy_adversarial(ws, root / "tests" / suite / "adversarial" / spec_id)

        role = cfg.agents["verifier"]
        _write_manifest(vdir / "manifest.json", {
            "spec_id": spec_id,
            "mode": mode,
            "deliverable_hash": wmanifest.deliverable_hash,
            "workspace_files": wmanifest.files,
            "prompt_sha256": file_sha256(PROMPT_PATH),
            "adapter": role.adapter,
            "model": role.model,
            "started_at": started,
            "duration_s": round(duration, 3),
            "cost_usd": result.cost_usd,
            "session_id": result.session_id,
            "verdict": verdict,
            "agent_verdict": agent_verdict,
            "test_results": test_results,
            "cl_sdd_version": __version__,
        })
        print(f"{spec_id}: verifier verdict {verdict} ({mode})")
        return 0 if verdict == "Pass" else 1
    finally:
        if keep:
            print(f"workspace kept at {tmp / 'workspace'}")
        else:
            _rmtree(tmp)


def cmd_verify(argv: list[str]) -> int:
    flags = {a for a in argv if a.startswith("--")}
    rest = [a for a in argv if not a.startswith("--")]
    if len(rest) != 1 or not SPEC_ID_RE.match(rest[0]) or flags - {"--black-box", "--keep-workspace"}:
        print("usage: cl-sdd verify SPEC-### [--black-box] [--keep-workspace]", file=sys.stderr)
        return 2
    try:
        cfg = load_config(Path.cwd())
        return verify(cfg, rest[0], black_box="--black-box" in flags,
                      keep="--keep-workspace" in flags)
    except (ConfigError, SpecError, WorkspaceError, AppError, OSError) as exc:
        print(f"cl-sdd verify: {exc}", file=sys.stderr)
        return 2
