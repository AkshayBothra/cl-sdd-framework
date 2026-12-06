import json
import sys
import time
from pathlib import Path

import pytest

from cl_sdd.adapters import AgentResult, run_agent
from cl_sdd.config import AgentRole, Config, ConfigError

FAKE = str(Path(__file__).parent / "fake_agent.py")


def make_cfg(root, command=None, timeout_s=20):
    command = command or [sys.executable, FAKE, "{model}", "{budget}"]
    return Config(
        root=Path(root), profile="solo-lite", test_commands={}, deliverable=[],
        app_start="", app_health_path="/",
        agents={"builder": AgentRole("fake", "m-1", 5.0, timeout_s)},
        adapters={"fake": command}, mutate_max=1, mutate_test_command="",
    )


@pytest.fixture
def mode(monkeypatch):
    def _set(value):
        monkeypatch.setenv("FAKE_AGENT_MODE", value)
    return _set


def test_ok_parses_cost_and_session(tmp_path, mode):
    mode("ok")
    r = run_agent(make_cfg(tmp_path), "builder", "hello", tmp_path)
    assert isinstance(r, AgentResult)
    assert r.ok and r.exit_code == 0 and r.error is None
    assert r.cost_usd == 0.12 and r.session_id == "abc"
    assert r.result_text.startswith("done:5")
    assert r.raw["type"] == "result" and r.duration_s >= 0


def test_placeholders_substituted(tmp_path, mode):
    mode("ok")
    r = run_agent(make_cfg(tmp_path), "builder", "x", tmp_path)
    assert r.raw["argv"] == ["m-1", "5.0"]


def test_writes_files_in_cwd(tmp_path, mode, monkeypatch):
    mode("ok")
    monkeypatch.setenv("FAKE_AGENT_WRITE", json.dumps({"out.txt": "hi"}))
    run_agent(make_cfg(tmp_path), "builder", "x", tmp_path)
    assert (tmp_path / "out.txt").read_text() == "hi"


def test_badjson_not_ok(tmp_path, mode):
    mode("badjson")
    r = run_agent(make_cfg(tmp_path), "builder", "x", tmp_path)
    assert not r.ok and "JSON" in r.error


def test_nonzero_exit_not_ok(tmp_path, mode):
    mode("fail")
    r = run_agent(make_cfg(tmp_path), "builder", "x", tmp_path)
    assert not r.ok and r.exit_code == 3
    assert "fake agent failure" in r.error


def test_is_error_not_ok(tmp_path, mode):
    mode("error")
    r = run_agent(make_cfg(tmp_path), "builder", "x", tmp_path)
    assert not r.ok and r.error and r.raw["is_error"] is True


def test_timeout_kills(tmp_path, mode):
    mode("sleep")
    start = time.monotonic()
    r = run_agent(make_cfg(tmp_path, timeout_s=2), "builder", "x", tmp_path)
    assert not r.ok and "timeout" in r.error.lower()
    assert time.monotonic() - start < 10 and r.duration_s < 10


def test_missing_binary(tmp_path):
    r = run_agent(make_cfg(tmp_path, command=["no-such-agent-xyz"]),
                  "builder", "x", tmp_path)
    assert not r.ok and "not found" in r.error


def test_cwd_with_spaces(tmp_path, mode):
    mode("ok")
    d = tmp_path / "dir with spaces"
    d.mkdir()
    assert run_agent(make_cfg(d), "builder", "x", d).ok


def test_env_is_merged(tmp_path, mode):
    mode("ok")
    r = run_agent(make_cfg(tmp_path), "builder", "x", tmp_path,
                  env={"FAKE_AGENT_ECHO_ENV": "custom-value"})
    assert r.ok and r.result_text.endswith(":custom-value")


def test_unknown_role_raises(tmp_path):
    with pytest.raises(ConfigError, match="verifier"):
        run_agent(make_cfg(tmp_path), "verifier", "x", tmp_path)


def test_unknown_adapter_raises(tmp_path):
    cfg = make_cfg(tmp_path)
    object.__setattr__(cfg, "adapters", {})
    with pytest.raises(ConfigError, match="fake"):
        run_agent(cfg, "builder", "x", tmp_path)


def _pid_alive(pid):
    import os
    import subprocess
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                             capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def _kill_pid(pid):
    import os
    import subprocess
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def test_timeout_kills_grandchild(tmp_path, mode, monkeypatch):
    mode("spawn_sleep")
    pidfile = tmp_path / "gc.pid"
    monkeypatch.setenv("FAKE_AGENT_PIDFILE", str(pidfile))
    pid = None
    try:
        r = run_agent(make_cfg(tmp_path, timeout_s=3), "builder", "x", tmp_path)
        assert not r.ok and "timeout" in r.error.lower()
        pid = int(pidfile.read_text())
        deadline = time.monotonic() + 5
        while _pid_alive(pid) and time.monotonic() < deadline:
            time.sleep(0.2)
        assert not _pid_alive(pid), "grandchild survived the timeout kill"
    finally:
        if pid is None and pidfile.exists():
            pid = int(pidfile.read_text())
        if pid is not None and _pid_alive(pid):
            _kill_pid(pid)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows .cmd shim resolution")
def test_cmd_shim_resolved(tmp_path, mode):
    mode("ok")
    (tmp_path / "myagent.cmd").write_text(
        f'@"{sys.executable}" "{FAKE}" %*\r\n')
    cfg = make_cfg(tmp_path, command=["myagent", "{model}"])
    r = run_agent(cfg, "builder", "x", tmp_path, env={"PATH": str(tmp_path)})
    assert r.ok, r.error
