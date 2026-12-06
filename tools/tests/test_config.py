import os
import subprocess
import sys
from pathlib import Path

import pytest

from cl_sdd.config import ConfigError, load_config

TOOLS = Path(__file__).resolve().parents[1]


def test_loads_defaults(sample_repo):
    cfg = load_config(sample_repo)
    assert cfg.profile == "team"
    assert cfg.test_commands["fast"] == "pytest tests/fast"
    assert cfg.agents["verifier"].model == "claude-sonnet-5-5"
    assert cfg.adapters["claude-code"][0] == "claude"
    assert cfg.deliverable == ["src"]
    assert cfg.mutate_max == 50


def test_missing_file_raises(tmp_path):
    with pytest.raises(ConfigError, match=r"cl-sdd\.config\.toml"):
        load_config(tmp_path)


def _edit(repo, old, new):
    p = repo / "cl-sdd.config.toml"
    text = p.read_text(encoding="utf-8")
    assert old in text
    p.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_unknown_profile_raises(sample_repo):
    _edit(sample_repo, 'profile = "team"', 'profile = "agile"')
    with pytest.raises(ConfigError) as e:
        load_config(sample_repo)
    for name in ("solo-lite", "team", "regulated", "exploratory", "oss"):
        assert name in str(e.value)


def test_agent_refs_unknown_adapter_raises(sample_repo):
    cfg = sample_repo / "cl-sdd.config.toml"
    text = cfg.read_text(encoding="utf-8")
    head, tail = text.split("[agents.verifier]")
    tail = tail.replace('adapter = "claude-code"', 'adapter = "codex"', 1)
    cfg.write_text(head + "[agents.verifier]" + tail, encoding="utf-8")
    with pytest.raises(ConfigError, match="codex"):
        load_config(sample_repo)


def test_invalid_toml_raises(sample_repo):
    (sample_repo / "cl-sdd.config.toml").write_text("not = [valid", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(sample_repo)


def _run(*args):
    env = dict(os.environ, PYTHONPATH=str(TOOLS))
    return subprocess.run([sys.executable, "-m", "cl_sdd", *args],
                          capture_output=True, text=True, env=env)


def test_cli_version():
    r = _run("--version")
    assert r.returncode == 0
    assert r.stdout.strip() == "1.4"


def test_cli_unknown_command_exits_2():
    assert _run("nope").returncode == 2


def _write(repo, text):
    (repo / "cl-sdd.config.toml").write_text(text, encoding="utf-8")


@pytest.mark.parametrize("old,new,key", [
    ("max_budget_usd = 5.0\ntimeout_s = 1800\n\n[agents.verifier]",
     "max_budget_usd = \"lots\"\ntimeout_s = 1800\n\n[agents.verifier]", "max_budget_usd"),
    ("timeout_s = 1800\n\n[adapters]", "timeout_s = \"soon\"\n\n[adapters]", "timeout_s"),
    ("max_mutants = 50", "max_mutants = \"many\"", "max_mutants"),
])
def test_bad_numeric_value_raises(sample_repo, old, new, key):
    _edit(sample_repo, old, new)
    with pytest.raises(ConfigError, match=key):
        load_config(sample_repo)


def test_agent_entry_not_table_raises(sample_repo):
    _write(sample_repo, '[agents]\nverifier = "x"\n[adapters]\ncc = ["a"]\n')
    with pytest.raises(ConfigError, match="agents.verifier"):
        load_config(sample_repo)


def test_adapter_not_list_of_strings_raises(sample_repo):
    _write(sample_repo, '[adapters]\ncc = "claude -p"\n')
    with pytest.raises(ConfigError, match="adapters.cc"):
        load_config(sample_repo)
    _write(sample_repo, '[adapters]\ncc = ["a", 1]\n')
    with pytest.raises(ConfigError, match="adapters.cc"):
        load_config(sample_repo)


def test_framework_not_table_raises(sample_repo):
    _write(sample_repo, 'framework = "x"\n')
    with pytest.raises(ConfigError, match="framework"):
        load_config(sample_repo)
