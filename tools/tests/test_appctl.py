import dataclasses
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from cl_sdd import appctl
from cl_sdd.appctl import AppError, running_app
from cl_sdd.config import load_config

SAMPLE = str(Path(__file__).parent / "sample_app.py")


def _q(p):
    return f'"{p}"'


@pytest.fixture
def cfg(sample_repo):
    c = load_config(sample_repo)
    return dataclasses.replace(
        c, app_start=f"{_q(sys.executable)} {_q(SAMPLE)} --port {{port}} --db {{db}}")


def with_cmd(cfg, cmd):
    return dataclasses.replace(cfg, app_start=cmd)


def pid_alive(pid):
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                             capture_output=True, text=True).stdout
        return any(pid_str == str(pid) for line in out.splitlines()
                   for pid_str in line.split()[1:2])
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def test_starts_and_stops(cfg, tmp_path):
    with running_app(cfg, tmp_path) as url:
        with urllib.request.urlopen(url + "/health", timeout=3) as r:
            assert r.status == 200
        with urllib.request.urlopen(url + "/add?a=2&b=3", timeout=3) as r:
            assert b"5" in r.read()
        pid = appctl.last_pid
    with pytest.raises(urllib.error.URLError):
        urllib.request.urlopen(url + "/health", timeout=2)
    assert not pid_alive(pid)


def test_db_path_with_spaces(cfg, tmp_path):
    wd = tmp_path / "dir with spaces"
    wd.mkdir()
    with running_app(cfg, wd) as url:
        assert url.startswith("http://127.0.0.1:")


def test_never_healthy_raises_and_kills(cfg, tmp_path, monkeypatch):
    monkeypatch.setattr(appctl, "HEALTH_TIMEOUT_S", 3)  # shortened from 30 s for suite speed
    c = with_cmd(cfg, f'{_q(sys.executable)} -c "import time; time.sleep(60)"')
    with pytest.raises(AppError, match="not healthy"):
        with running_app(c, tmp_path):
            pytest.fail("body must not run")
    assert not pid_alive(appctl.last_pid)


def test_bad_command_raises(cfg, tmp_path):
    c = with_cmd(cfg, f'{_q(sys.executable)} -c "import sys; sys.stderr.write(\'boom-xyz\'); sys.exit(7)"')
    with pytest.raises(AppError) as ei:
        with running_app(c, tmp_path):
            pytest.fail("body must not run")
    assert "boom-xyz" in str(ei.value) and "7" in str(ei.value)


def test_killed_when_body_raises(cfg, tmp_path):
    with pytest.raises(RuntimeError):
        with running_app(cfg, tmp_path):
            pid = appctl.last_pid
            raise RuntimeError("body failed")
    assert not pid_alive(pid)


def test_empty_start_command_raises(cfg, tmp_path):
    with pytest.raises(AppError, match=r"\[app\]\.start"):
        with running_app(with_cmd(cfg, ""), tmp_path):
            pass


def test_healthy_false_on_garbage_listener():
    import socket
    import threading
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)

    def serve():
        c, _ = srv.accept()
        c.sendall(b"\x00garbage not http\r\n\r\n")
        c.close()
    t = threading.Thread(target=serve, daemon=True)
    t.start()
    try:
        assert appctl._healthy(f"http://127.0.0.1:{srv.getsockname()[1]}/health") is False
    finally:
        srv.close()


def test_ignores_proxy_env(cfg, tmp_path, monkeypatch):
    for k in ("HTTP_PROXY", "http_proxy"):
        monkeypatch.setenv(k, "http://127.0.0.1:9")
    monkeypatch.delenv("NO_PROXY", raising=False)
    monkeypatch.delenv("no_proxy", raising=False)
    with running_app(cfg, tmp_path) as url:
        assert url.startswith("http://127.0.0.1:")
