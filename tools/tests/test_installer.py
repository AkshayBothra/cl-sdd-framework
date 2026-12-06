"""Installer smoke: fresh install works, is idempotent, never overwrites adopter files."""
import hashlib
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
