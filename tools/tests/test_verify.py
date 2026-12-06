import json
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
