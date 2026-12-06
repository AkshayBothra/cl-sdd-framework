"""Vendor-neutral runner that launches a coding agent as a subprocess."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from .config import Config, ConfigError

_IS_WINDOWS = os.name == "nt"
_STDERR_TAIL = 500


@dataclass(frozen=True)
class AgentResult:
    ok: bool
    exit_code: int
    duration_s: float
    cost_usd: float | None
    session_id: str | None
    result_text: str
    raw: dict | None
    error: str | None


def _kill_tree(proc: subprocess.Popen) -> None:
    try:
        if _IS_WINDOWS:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           capture_output=True, check=False)
        else:
            import signal
            os.killpg(proc.pid, signal.SIGKILL)
    except (OSError, ProcessLookupError):
        pass
    try:
        proc.kill()
    except OSError:
        pass


def _tail(text: str) -> str:
    return text.strip()[-_STDERR_TAIL:]


def _num(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def run_agent(cfg: Config, role: str, prompt: str, cwd: Path,
              env: dict[str, str] | None = None) -> AgentResult:
    if role not in cfg.agents:
        raise ConfigError(f"unknown agent role {role!r} (not in [agents])")
    spec = cfg.agents[role]
    if spec.adapter not in cfg.adapters:
        raise ConfigError(
            f"adapter {spec.adapter!r} for role {role!r} is not defined in [adapters]")
    argv = [a.replace("{model}", spec.model).replace("{budget}", str(spec.max_budget_usd))
            for a in cfg.adapters[spec.adapter]]
    child_env = {**os.environ, **(env or {})}
    kwargs: dict = {}
    if _IS_WINDOWS:
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True

    start = time.monotonic()

    def fail(error: str, code: int = -1, text: str = "") -> AgentResult:
        return AgentResult(False, code, time.monotonic() - start, None, None,
                           text, None, error)

    exe = shutil.which(argv[0], path=child_env.get("PATH"))
    if exe is None:
        return fail(f"agent binary not found: {argv[0]}")
    argv[0] = exe
    try:
        proc = subprocess.Popen(
            argv, cwd=str(cwd), env=child_env, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
    except FileNotFoundError:
        return fail(f"agent binary not found: {argv[0]}")
    except OSError as exc:
        return fail(f"could not start agent {argv[0]}: {exc}")

    try:
        out, err = proc.communicate(prompt.encode("utf-8"), timeout=spec.timeout_s)
    except subprocess.TimeoutExpired:
        _kill_tree(proc)
        try:
            proc.communicate(timeout=10)
        except (subprocess.TimeoutExpired, OSError):
            pass
        return fail(f"agent timeout after {spec.timeout_s}s (process tree killed)")

    duration = time.monotonic() - start
    stdout = out.decode("utf-8", errors="replace")
    stderr = err.decode("utf-8", errors="replace")
    code = proc.returncode

    def result(error, raw=None, text=""):
        return AgentResult(False, code, duration, _num((raw or {}).get("total_cost_usd")),
                           (raw or {}).get("session_id"), text, raw, error)

    if code != 0:
        return result(f"agent exited with code {code}: {_tail(stderr)}", text=stdout)
    try:
        raw = json.loads(stdout)
    except json.JSONDecodeError as exc:
        return result(f"agent output is not valid JSON ({exc}): {_tail(stdout)}",
                      text=stdout)
    if not isinstance(raw, dict):
        return result("agent output is not a JSON object", text=stdout)
    text = raw.get("result")
    text = text if isinstance(text, str) else ""
    session = raw.get("session_id")
    session = session if isinstance(session, str) else None
    if raw.get("is_error"):
        r = result(f"agent reported is_error: {_tail(text) or _tail(stderr)}", raw, text)
        return r
    return AgentResult(True, code, duration, _num(raw.get("total_cost_usd")),
                       session, text, raw, None)
