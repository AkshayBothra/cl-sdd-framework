"""Installer smoke: fresh install works, is idempotent, never overwrites adopter files."""
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import REPO_ROOT

BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(not (shutil.which("bash") and shutil.which("git")),
                                reason="bash and git required")


def _hashes(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".git" not in p.relative_to(root).parts}


def _install(target: Path):
    return subprocess.run([BASH, str(REPO_ROOT / "scripts/install-cl-sdd.sh"), str(target)],
                          capture_output=True, text=True)


def test_install_and_idempotent(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    r = _install(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not list(tmp_path.rglob("__pycache__")) and not list(tmp_path.rglob("*.pyc"))
    v = subprocess.run([BASH, str(tmp_path / "scripts/cl-sdd"), "--version"],
                       capture_output=True, text=True)
    assert v.stdout.strip() == "1.4", v.stderr
    assert (tmp_path / "docs/behaviour/.gitkeep").is_file()
    assert (tmp_path / "rules/cl-sdd-rules.md").is_file()
    assert (tmp_path / "cl-sdd.config.toml").is_file()
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8").startswith("<!-- GENERATED")
    before = _hashes(tmp_path)
    r2 = _install(tmp_path)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    assert _hashes(tmp_path) == before


def test_never_overwrites_adopter_files(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "CLAUDE.md").write_text("mine\n")
    (tmp_path / "cl-sdd.config.toml").write_text("# mine\n")
    assert _install(tmp_path).returncode == 0
    assert (tmp_path / "CLAUDE.md").read_text() == "mine\n"
    assert (tmp_path / "cl-sdd.config.toml").read_text() == "# mine\n"
    assert (tmp_path / "AGENTS.md").is_file()


def test_existing_claude_md_byte_identical_and_missing_created(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "CLAUDE.md").write_bytes(b"mine\r\nbytes\n")
    assert _install(tmp_path).returncode == 0
    assert (tmp_path / "CLAUDE.md").read_bytes() == b"mine\r\nbytes\n"
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8").startswith("<!-- GENERATED")


def test_generation_failure_leaves_adopter_files(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "CLAUDE.md").write_bytes(b"mine\n")
    # fake python that always fails, first on PATH for the launcher
    fake = tmp_path.parent / (tmp_path.name + "-fakebin")
    fake.mkdir()
    for name in ("python3", "python"):
        f = fake / name
        f.write_text('#!/usr/bin/env bash\n[ "${1:-}" = "-c" ] && exit 0\nexit 3\n')
        f.chmod(0o755)
    monkeypatch.setenv("PATH", str(fake) + os.pathsep + os.environ["PATH"])
    r = _install(tmp_path)
    assert r.returncode != 0
    assert "could not generate" in r.stderr
    assert (tmp_path / "CLAUDE.md").read_bytes() == b"mine\n"
    assert not (tmp_path / "AGENTS.md").exists()


def test_installed_workflow_guards_tool_tests(tmp_path):
    """F1: adopters get tools/cl_sdd but not tools/tests; the tool-tests job must not fail."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert _install(tmp_path).returncode == 0
    assert not (tmp_path / "tools" / "tests").exists()
    wf = (tmp_path / ".github/workflows/cl-sdd-gates.yml").read_text(encoding="utf-8")
    assert "if [ ! -d tools/tests ]" in wf
    guard = wf.index("if [ ! -d tools/tests ]")
    assert guard < wf.index("python -m pytest tools/tests")


def test_kept_rule_file_reported_unmanaged(tmp_path):
    """F2: a hand-merged CLAUDE.md is unmanaged; the installer says how to migrate."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "CLAUDE.md").write_text("mine\n")
    r = _install(tmp_path)
    assert r.returncode == 0, r.stderr
    assert "unmanaged" in r.stdout and "CLAUDE.md" in r.stdout
    assert "rules/cl-sdd-rules.md" in r.stdout and "sync-rules" in r.stdout
