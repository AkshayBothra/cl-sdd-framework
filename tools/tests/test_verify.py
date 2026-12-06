import json
import re
import sys
from pathlib import Path

import pytest

from cl_sdd import verify as verify_mod
from cl_sdd.config import load_config
from cl_sdd.hashing import deliverable_hash, file_sha256
from cl_sdd.verify import read_manifest, verify

FAKE = str(Path(__file__).parent / "fake_agent.py")
PROMPT = Path(verify_mod.__file__).parent / "prompts" / "verifier.md"
CALC_EVIL = "def add(a, b):\n    return 0\n"


@pytest.fixture
def repo(sample_repo):
    cfgp = sample_repo / "cl-sdd.config.toml"
    text = cfgp.read_text(encoding="utf-8")
    text = text.replace('fast_command = "pytest tests/fast"',
                        'fast_command = "python -c \\"print(\'fast ok\')\\""')
    text = text.replace('integration_command = "pytest tests/integration"',
                        'integration_command = ""')
    lines = text.splitlines()
    out, in_adapters = [], False
    for line in lines:
        if line.strip() == "[adapters]":
            in_adapters = True
            out.append(line)
            out.append("fake = [%s, %s]" % (json.dumps(sys.executable), json.dumps(FAKE)))
            continue
        if in_adapters and line.startswith("claude-code"):
            continue
        if in_adapters and line.startswith(" "):
            continue
        if line.startswith("["):
            in_adapters = False
        out.append(line)
    text = "\n".join(out).replace('adapter = "claude-code"', 'adapter = "fake"')
    cfgp.write_text(text, encoding="utf-8")
    return sample_repo


def agent(monkeypatch, files=None, mode="ok"):
    monkeypatch.setenv("FAKE_AGENT_MODE", mode)
    monkeypatch.setenv("FAKE_AGENT_WRITE", json.dumps(files or {}))


def report(verdict="Pass"):
    return f"# Report\n\n**Verdict:** {verdict}\n"


GOOD = {
    "verification/report.md": report(),
    "verification/acceptance-script.md": "1. step\n",
    "tests/adversarial/test_adv.py": "def test_x():\n    '''SPEC-001-AC1'''\n",
    "src/calc.py": CALC_EVIL,
    "notes.txt": "stray",
}


def run(repo, **kw):
    return verify(load_config(repo), "SPEC-001", **kw)


def test_pass_writes_manifest(repo, monkeypatch):
    agent(monkeypatch, GOOD)
    assert run(repo) == 0
    m = read_manifest(repo, "SPEC-001")
    assert m["verdict"] == "Pass" and m["mode"] == "white-box"
    assert m["deliverable_hash"] == deliverable_hash(repo, ["src"])
    assert m["prompt_sha256"] == file_sha256(PROMPT)
    assert m["cost_usd"] == 0.12 and m["session_id"] == "abc"
    assert m["adapter"] == "fake" and m["cl_sdd_version"] == "1.4"
    assert m["test_results"] == {"fast": 0, "integration": None}
    assert "src/calc.py" in m["workspace_files"]
    assert m["started_at"].endswith("Z")
    assert (repo / "tests/integration/adversarial/SPEC-001/test_adv.py").is_file()
    v = repo / "specs/SPEC-001/verification"
    assert (v / "report.md").is_file() and (v / "acceptance-script.md").is_file()
    assert not (repo / "notes.txt").exists()


def test_fail_verdict_exit_1(repo, monkeypatch):
    agent(monkeypatch, {"verification/report.md": "**Verdict**: Fail\n"})
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001")["verdict"] == "Fail"


def test_agent_error_no_manifest(repo, monkeypatch):
    agent(monkeypatch, mode="fail")
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001") is None


def test_missing_report_no_manifest(repo, monkeypatch, capsys):
    agent(monkeypatch)
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001") is None
    assert "report.md" in capsys.readouterr().err


def test_no_verdict_line_no_manifest(repo, monkeypatch, capsys):
    agent(monkeypatch, {"verification/report.md": "# nothing\n"})
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001") is None
    assert "Verdict" in capsys.readouterr().err


def test_previous_manifest_kept_without_verdict(repo, monkeypatch):
    agent(monkeypatch, GOOD)
    assert run(repo) == 0
    agent(monkeypatch)
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001")["verdict"] == "Pass"


def test_agent_cannot_change_src(repo, monkeypatch):
    before = (repo / "src/calc.py").read_text()
    agent(monkeypatch, GOOD)
    run(repo)
    assert (repo / "src/calc.py").read_text() == before


def test_workspace_removed_unless_keep(repo, monkeypatch, capsys):
    agent(monkeypatch, GOOD)
    seen = []
    orig = verify_mod.build_workspace

    def spy(cfg, spec, dest, bb):
        seen.append(Path(dest))
        return orig(cfg, spec, dest, bb)
    monkeypatch.setattr(verify_mod, "build_workspace", spy)
    run(repo)
    assert not seen[0].exists()
    capsys.readouterr()
    run(repo, keep=True)
    assert seen[1].exists() and str(seen[1]) in capsys.readouterr().out
    verify_mod._rmtree(seen[1].parent)


def test_unconfigured_suite_noted(repo, monkeypatch):
    agent(monkeypatch, GOOD)
    kept = []
    orig = verify_mod.build_workspace
    monkeypatch.setattr(verify_mod, "build_workspace",
                        lambda c, s, d, b: kept.append(Path(d)) or orig(c, s, d, b))
    run(repo, keep=True)
    text = (kept[0] / "test-results.txt").read_text()
    assert "fast ok" in text and "not configured" in text
    verify_mod._rmtree(kept[0].parent)


def test_symlink_in_adversarial_not_copied(repo, monkeypatch):
    # copy-back helper must ignore symlinks and escaping paths
    ws = repo / "ws"
    adv = ws / "tests/adversarial"
    adv.mkdir(parents=True)
    (adv / "ok.py").write_text("x")
    secret = repo / "secret.txt"
    secret.write_text("s")
    try:
        (adv / "link.py").symlink_to(secret)
    except OSError:
        pytest.skip("symlinks unavailable")
    dest = repo / "out"
    verify_mod._copy_adversarial(ws, dest)
    assert (dest / "ok.py").exists() and not (dest / "link.py").exists()


def test_cli_usage_and_errors(repo, monkeypatch, capsys):
    from cl_sdd.__main__ import main
    monkeypatch.chdir(repo)
    assert main(["verify"]) == 2
    assert main(["verify", "SPEC-999"]) == 2
    assert "Traceback" not in capsys.readouterr().err
    agent(monkeypatch, GOOD)
    assert main(["verify", "SPEC-001"]) == 0


# ---- fix round 1 ----

def set_fast(repo, cmd):
    p = repo / "cl-sdd.config.toml"
    t = p.read_text(encoding="utf-8")
    import re
    t = re.sub(r'^fast_command = .*$', "fast_command = " + json.dumps(cmd), t, flags=re.M)
    p.write_text(t, encoding="utf-8")


def test_failing_suite_forces_fail(repo, monkeypatch, capsys):
    set_fast(repo, 'python -c "import sys; sys.exit(3)"')
    agent(monkeypatch, {"verification/report.md": "Verdict: Pass\n"})
    assert run(repo) == 1
    m = read_manifest(repo, "SPEC-001")
    assert m["verdict"] == "Fail" and m["agent_verdict"] == "Pass"
    assert m["test_results"]["fast"] == 3
    assert "fast" in capsys.readouterr().err


def test_passing_suites_bare_verdict_pass(repo, monkeypatch):
    agent(monkeypatch, {"verification/report.md": "Verdict: Pass\n"})
    assert run(repo) == 0
    m = read_manifest(repo, "SPEC-001")
    assert m["verdict"] == "Pass" and m["agent_verdict"] == "Pass"


def test_suite_timeout_kills_tree(repo, monkeypatch):
    monkeypatch.setattr(verify_mod, "SUITE_TIMEOUT_S", 2)
    set_fast(repo, "python -c \"import subprocess,sys,time;"
                   "subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);"
                   "time.sleep(60)\"")
    agent(monkeypatch, {"verification/report.md": "**Verdict:** Pass\n"})
    kept = []
    orig = verify_mod.build_workspace
    monkeypatch.setattr(verify_mod, "build_workspace",
                        lambda c, s, d, b: kept.append(Path(d)) or orig(c, s, d, b))
    import time
    t0 = time.monotonic()
    assert run(repo, keep=True) == 1
    assert time.monotonic() - t0 < 15
    m = read_manifest(repo, "SPEC-001")
    assert m["test_results"]["fast"] != 0 and m["verdict"] == "Fail"
    text = (kept[0] / "test-results.txt").read_text()
    assert "timed out" in text.lower() and "b'" not in text
    verify_mod._rmtree(kept[0].parent)


def _fake_symlinks(monkeypatch, names):
    real = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: self.name in names or real(self))


def test_symlinked_tests_dir_not_copied(tmp_path, monkeypatch):
    ws = tmp_path / "ws"
    (ws / "tests/adversarial").mkdir(parents=True)
    (ws / "tests/adversarial/a.py").write_text("x")
    _fake_symlinks(monkeypatch, {"tests"})
    verify_mod._copy_adversarial(ws, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_symlinked_verification_dir_not_copied(repo, monkeypatch, capsys):
    agent(monkeypatch, GOOD)
    _fake_symlinks(monkeypatch, {"verification"})
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001") is None
    assert not (repo / "specs/SPEC-001/verification/report.md").exists()


def test_real_symlinked_dirs(tmp_path):
    outside = tmp_path / "outside"
    (outside / "adversarial").mkdir(parents=True)
    (outside / "adversarial/leak.py").write_text("x")
    ws = tmp_path / "ws"
    ws.mkdir()
    try:
        (ws / "tests").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks unavailable")
    verify_mod._copy_adversarial(ws, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_oserror_gives_exit_2(repo, monkeypatch, capsys):
    from cl_sdd.__main__ import main
    monkeypatch.chdir(repo)
    agent(monkeypatch, GOOD)

    def boom(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(verify_mod, "_write_manifest", boom)
    assert main(["verify", "SPEC-001"]) == 2
    err = capsys.readouterr().err
    assert "disk full" in err and "Traceback" not in err


def _bb_repo(repo):
    cfgp = repo / "cl-sdd.config.toml"
    text = cfgp.read_text(encoding="utf-8")
    sample = str(Path(__file__).parent / "sample_app.py")
    start = f'"{sys.executable}" "{sample}" --port {{port}} --db {{db}}'
    new = re.sub(r'(?m)^start = ""', lambda m: "start = %s" % json.dumps(start), text, count=1)
    assert new != text
    cfgp.write_text(new, encoding="utf-8")
    return repo


def test_blackbox_verify_passes_base_url(repo, monkeypatch):
    _bb_repo(repo)
    agent(monkeypatch, {"tests/adversarial/test_adv.py": "def test_x():\n    '''SPEC-001-AC1'''\n"})
    monkeypatch.setenv("FAKE_AGENT_RECORD_BASE_URL", "1")
    kept = []
    orig = verify_mod.build_workspace
    monkeypatch.setattr(verify_mod, "build_workspace",
                        lambda c, s, d, b: kept.append(Path(d)) or orig(c, s, d, b))
    assert run(repo, black_box=True) == 0
    m = read_manifest(repo, "SPEC-001")
    assert m["mode"] == "black-box" and m["verdict"] == "Pass"
    rep = (repo / "specs/SPEC-001/verification/report.md").read_text(encoding="utf-8")
    assert "base_url=http://127.0.0.1:" in rep
    assert "health=200" in rep and "prompt_has_url=True" in rep
    assert not any(f.startswith("src/") for f in m["workspace_files"])
    # R3: black-box adversarial tests go to tests/e2e, not tests/integration
    assert (repo / "tests/e2e/adversarial/SPEC-001/test_adv.py").is_file()
    assert not (repo / "tests/integration/adversarial/SPEC-001").exists()


def test_blackbox_without_app_start_exit_2(repo, monkeypatch, capsys):
    agent(monkeypatch, GOOD)
    monkeypatch.chdir(repo)
    assert verify_mod.cmd_verify(["SPEC-001", "--black-box"]) == 2
    err = capsys.readouterr().err
    assert "[app].start" in err and "Traceback" not in err
    assert read_manifest(repo, "SPEC-001") is None


def test_verifier_prompt_requires_env_base_url():
    text = PROMPT.read_text(encoding="utf-8")
    assert "CL_SDD_BASE_URL" in text and "pytest.skip" in text


def test_blackbox_empty_start_runs_no_suites(repo, monkeypatch, capsys):
    marker = repo / "suite-ran.txt"
    cfgp = repo / "cl-sdd.config.toml"
    text = cfgp.read_text(encoding="utf-8")
    cmd = "python -c \"import pathlib; pathlib.Path('%s').touch()\"" % marker.as_posix()
    old = [l for l in text.splitlines() if l.startswith("fast_command")][0]
    new = text.replace(old, "fast_command = " + json.dumps(cmd))
    assert new != text
    cfgp.write_text(new, encoding="utf-8")
    agent(monkeypatch, GOOD)
    monkeypatch.chdir(repo)
    assert verify_mod.cmd_verify(["SPEC-001", "--black-box"]) == 2
    assert "[app].start" in capsys.readouterr().err
    assert not marker.exists()


# ---- Task 13 follow-up ----

def set_integration(repo, cmd):
    import re
    p = repo / "cl-sdd.config.toml"
    t = re.sub(r'^integration_command = .*$', "integration_command = " + json.dumps(cmd),
               p.read_text(encoding="utf-8"), flags=re.M)
    p.write_text(t, encoding="utf-8")


def test_empty_suite_exit_5_not_failure(repo, monkeypatch, capsys):
    set_integration(repo, 'python -c "import sys; sys.exit(5)"')
    agent(monkeypatch, {"verification/report.md": "**Verdict:** Pass\n"})
    assert run(repo) == 0
    m = read_manifest(repo, "SPEC-001")
    assert m["verdict"] == "Pass" and m["test_results"]["integration"] == 5
    assert "collected no tests" in capsys.readouterr().err


def test_suite_exit_1_still_fails(repo, monkeypatch):
    set_integration(repo, 'python -c "import sys; sys.exit(1)"')
    agent(monkeypatch, {"verification/report.md": "**Verdict:** Pass\n"})
    assert run(repo) == 1
    assert read_manifest(repo, "SPEC-001")["verdict"] == "Fail"


def test_pycache_not_copied_back(tmp_path):
    adv = tmp_path / "ws/tests/adversarial"
    (adv / "__pycache__").mkdir(parents=True)
    (adv / "__pycache__/x.pyc").write_bytes(b"x")
    (adv / "t.py").write_text("x")
    (adv / "t.pyo").write_bytes(b"x")
    verify_mod._copy_adversarial(tmp_path / "ws", tmp_path / "out")
    assert sorted(p.name for p in (tmp_path / "out").rglob("*")) == ["t.py"]
