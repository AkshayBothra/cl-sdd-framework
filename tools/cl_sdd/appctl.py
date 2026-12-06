"""Managed app lifecycle for black-box verification: start, health-poll, always kill the tree."""
from __future__ import annotations

import contextlib
import http.client
import shlex
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterator

from .adapters import _IS_WINDOWS, _kill_tree
from .config import Config

HEALTH_TIMEOUT_S = 30.0  # module constants so tests can shorten them
HEALTH_INTERVAL_S = 0.25
REQUEST_TIMEOUT_S = 1.0
_TAIL_CHARS = 2000

# Test hook: PID of the most recently started app process.
last_pid: int | None = None


class AppError(Exception):
    pass


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _quote_path(p: str) -> str:
    return f'"{p}"' if _IS_WINDOWS else shlex.quote(p)


def _healthy(url: str) -> bool:
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(url, timeout=REQUEST_TIMEOUT_S) as resp:
            return resp.status == 200
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError):
        return False


def _tail(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return text[-_TAIL_CHARS:].strip()


@contextlib.contextmanager
def running_app(cfg: Config, workdir: Path) -> Iterator[str]:
    """Start `[app].start` from the repo, wait until healthy, yield base_url, always kill the tree."""
    global last_pid
    last_pid = None
    template = (cfg.app_start or "").strip()
    if not template:
        raise AppError("black-box verification needs an app command: set [app].start "
                       "in cl-sdd.config.toml (placeholders {port} and {db})")
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    kwargs: dict = {}
    if _IS_WINDOWS:
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    proc = None
    scratch = None
    out = None
    try:
        scratch = Path(tempfile.mkdtemp(prefix="cl-sdd-app-", dir=str(workdir)))
        out_path = scratch / "app-output.txt"
        out = open(out_path, "wb")
        cmd = template.replace("{port}", str(port)).replace("{db}", _quote_path(str(scratch / "app.db")))
        try:
            proc = subprocess.Popen(cmd, shell=True, cwd=cfg.root, stdin=subprocess.DEVNULL,
                                    stdout=out, stderr=subprocess.STDOUT, **kwargs)
        except OSError as exc:
            raise AppError(f"could not start app ({cmd}): {exc}") from exc
        last_pid = proc.pid
        url = base_url + cfg.app_health_path
        deadline = time.monotonic() + HEALTH_TIMEOUT_S
        while True:
            code = proc.poll()
            if code is not None:
                raise AppError(f"app exited with code {code} before becoming healthy "
                               f"({cmd}): {_tail(out_path)}")
            if _healthy(url):
                break
            if time.monotonic() >= deadline:
                raise AppError(f"app not healthy at {url} after {HEALTH_TIMEOUT_S:g}s "
                               f"({cmd}): {_tail(out_path)}")
            time.sleep(HEALTH_INTERVAL_S)
        yield base_url
    finally:
        if proc is not None:
            _kill_tree(proc)
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
        if out is not None:
            out.close()
        if scratch is not None:
            shutil.rmtree(scratch, ignore_errors=True)
