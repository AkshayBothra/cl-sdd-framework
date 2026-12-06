"""`verify`: run the blind verifier agent in an allowlisted workspace, write a hash-bound manifest."""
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
from .adapters import run_agent
from .config import Config, ConfigError, load_config
from .hashing import file_sha256
from .spec import SpecError, load_spec
from .trace import SPEC_ID_RE
from .workspace import WorkspaceError, build_workspace

PROMPT_PATH = Path(__file__).parent / "prompts" / "verifier.md"
SUITE_TIMEOUT_S = 1800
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


def _run_suites(cfg: Config, out_file: Path) -> dict[str, int | None]:
    results: dict[str, int | None] = {}
    chunks: list[str] = []
    for name in ("fast", "integration"):
        cmd = (cfg.test_commands.get(name) or "").strip()
        if not cmd:
            results[name] = None
            chunks.append(f"== {name}: not configured (suite was NOT run) ==\n")
            continue
        try:
            proc = subprocess.run(cmd, shell=True, cwd=cfg.root, capture_output=True,
                                  text=True, errors="replace", timeout=SUITE_TIMEOUT_S)
            code, output = proc.returncode, proc.stdout + proc.stderr
        except subprocess.TimeoutExpired as exc:
            code = -1
            output = f"TIMEOUT after {SUITE_TIMEOUT_S}s\n{exc.stdout or ''}"
        results[name] = code
        chunks.append(f"== {name}: {cmd}\n{output}\n== {name} exit code: {code} ==\n")
    out_file.write_text("\n".join(chunks), encoding="utf-8", newline="\n")
    return results


def _copy_adversarial(ws: Path, dest: Path) -> None:
    """Copy regular files from ws/tests/adversarial into dest; skip symlinks and escapes."""
    src_root = ws / "tests" / "adversarial"
    if not src_root.is_dir() or src_root.is_symlink():
        return
    real_root = src_root.resolve()
    for dirpath, dirnames, filenames in os.walk(src_root, followlinks=False):
        dirnames[:] = [d for d in dirnames if not (Path(dirpath) / d).is_symlink()]
        for name in filenames:
            f = Path(dirpath) / name
            if f.is_symlink() or not f.is_file() or not f.resolve().is_relative_to(real_root):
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
    tmp = Path(tempfile.mkdtemp(prefix="cl-sdd-verify-"))
    try:
        ws = tmp / "workspace"
        wmanifest = build_workspace(cfg, spec, ws, black_box)
        started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        test_results = _run_suites(cfg, ws / "test-results.txt")
        prompt = (PROMPT_PATH.read_text(encoding="utf-8")
                  .replace("{spec_id}", spec_id).replace("{mode}", mode)
                  .replace("{base_url}", "(none)"))
        t0 = time.monotonic()
        result = run_agent(cfg, "verifier", prompt, ws)
        duration = time.monotonic() - t0
        if not result.ok:
            print(f"cl-sdd verify: verifier agent failed: {result.error}", file=sys.stderr)
            return 1
        report = ws / "verification" / "report.md"
        if report.is_symlink() or not report.is_file():
            print("cl-sdd verify: verifier produced no verification/report.md", file=sys.stderr)
            return 1
        match = VERDICT_RE.search(report.read_text(encoding="utf-8", errors="replace"))
        if not match:
            print("cl-sdd verify: report.md has no 'Verdict: Pass|Fail' line", file=sys.stderr)
            return 1
        verdict = match.group(1)

        vdir = spec.dir / "verification"
        vdir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(report, vdir / "report.md")
        script = ws / "verification" / "acceptance-script.md"
        if script.is_file() and not script.is_symlink():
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
    except (ConfigError, SpecError, WorkspaceError) as exc:
        print(f"cl-sdd verify: {exc}", file=sys.stderr)
        return 2
