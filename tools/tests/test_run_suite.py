"""run-suite.sh: empty suite (pytest exit 5) is a notice, not a pass and not a failure."""
import shutil
import subprocess

import pytest

from conftest import REPO_ROOT

BASH = shutil.which("bash")
pytestmark = pytest.mark.skipif(not BASH, reason="bash required")


def _repo(tmp_path, cmd):
    (tmp_path / "scripts").mkdir()
    shutil.copy(REPO_ROOT / "scripts" / "run-suite.sh", tmp_path / "scripts" / "run-suite.sh")
    (tmp_path / "tests" / "fast").mkdir(parents=True)
    (tmp_path / "tests" / "fast" / "helper.txt").write_text("x\n")
    (tmp_path / "cl-sdd.config.toml").write_text(f'[test_bed]\nfast_command = "{cmd}"\n')
    return subprocess.run([BASH, str(tmp_path / "scripts" / "run-suite.sh"), "fast"],
                          capture_output=True, text=True)


def test_exit_5_is_notice_exit_0(tmp_path):
    r = _repo(tmp_path, "exit 5")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "no tests collected (exit 5)" in r.stdout and "not a pass" in r.stdout


def test_other_failure_fails(tmp_path):
    r = _repo(tmp_path, "exit 1")
    assert r.returncode == 1


def test_success_passes(tmp_path):
    r = _repo(tmp_path, "true")
    assert r.returncode == 0 and "no tests collected" not in r.stdout


def test_failure_in_compound_command_not_masked(tmp_path):
    r = _repo(tmp_path, "false; true")
    assert r.returncode != 0
