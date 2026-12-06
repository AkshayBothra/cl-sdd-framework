"""new-spec: port of the v1.3 manual checks plus spike, round-trip and rollback."""
import shutil
from pathlib import Path

import pytest

from cl_sdd import newspec
from cl_sdd.__main__ import main
from cl_sdd.spec import load_spec

from conftest import REPO_ROOT


@pytest.fixture
def proj(tmp_path, monkeypatch):
    shutil.copytree(REPO_ROOT / "docs" / "templates", tmp_path / "docs" / "templates")
    (tmp_path / "cl-sdd.config.toml").write_text('[framework]\nprofile = "team"\n',
                                                 encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_readme_form_normalises(proj, capsys):
    assert main(["new-spec", "SPEC-001", "Thing", "--tier", "Tier 2", "--type", "feature"]) == 0
    a = (proj / "specs/SPEC-001/Appendix-A-Intake.md").read_text(encoding="utf-8")
    assert "`Tier 2 (Standard Business Logic)`" in a and "`New Feature`" in a
    assert "Scaffolded" in capsys.readouterr().out
    assert not (proj / "specs/SPEC-001/Appendix-P-Spike.md").exists()


def test_defaults_and_load_spec_round_trip(proj):
    assert main(["new-spec", "SPEC-002", "Round trip", "--tier", "1", "--type", "legacy"]) == 0
    spec = load_spec(proj, "SPEC-002")
    assert spec.tier.startswith("Tier 1 (Regulated") and spec.work_type == "Legacy Characterization"
    assert spec.acs == ["AC1"]


def test_title_survives_verbatim(proj):
    title = r"Login/Logout & SSO \ x|y $1 \1"
    assert main(["new-spec", "SPEC-003", title]) == 0
    b = (proj / "specs/SPEC-003/Appendix-B-Feature-Spec.md").read_text(encoding="utf-8")
    assert f"`SPEC-003 — {title}`" in b
    assert b"\r" not in (proj / "specs/SPEC-003/Appendix-B-Feature-Spec.md").read_bytes()


def test_bad_tier_leaves_no_folder(proj):
    assert main(["new-spec", "SPEC-004", "T", "--tier", "9"]) == 1
    assert not (proj / "specs/SPEC-004").exists()


def test_bad_id_and_unknown_type(proj):
    assert main(["new-spec", "FOO-1", "T"]) == 1
    assert main(["new-spec", "SPEC-005", "T", "--type", "nonsense"]) == 1
    assert not (proj / "specs").exists()


def test_usage_errors_exit_2(proj):
    assert main(["new-spec", "SPEC-006"]) == 2
    assert main(["new-spec", "SPEC-006", "T", "--bogus"]) == 2


def test_existing_folder_untouched(proj):
    d = proj / "specs/SPEC-007"
    d.mkdir(parents=True)
    (d / "keep.txt").write_text("x")
    assert main(["new-spec", "SPEC-007", "T"]) == 1
    assert [p.name for p in d.iterdir()] == ["keep.txt"]


def test_spike_creates_only_spike_file(proj):
    assert main(["new-spec", "SPIKE-001", "Does X work?", "--type", "spike"]) == 0
    files = [p for p in (proj / "spikes").rglob("*") if p.is_file()]
    assert files == [proj / "spikes/SPIKE-001/Appendix-P-Spike.md"]
    text = files[0].read_text(encoding="utf-8")
    assert "SPIKE-001" in text and "{{" not in text
    assert not (proj / "specs").exists()
    assert main(["new-spec", "SPIKE-001", "Again", "--type", "spike"]) == 1


def test_spike_id_validation(proj):
    assert main(["new-spec", "SPIKE-002", "T"]) == 1
    assert main(["new-spec", "SPEC-008", "T", "--type", "spike"]) == 1
    assert not (proj / "specs").exists() and not (proj / "spikes").exists()


def test_normal_spec_excludes_spike_template(proj):
    assert main(["new-spec", "SPEC-009", "T"]) == 0
    assert not (proj / "specs/SPEC-009/Appendix-P-Spike.md").exists()
    assert (proj / "specs/SPEC-009/Appendix-O-GRC-Addendum.md").exists()


def test_rollback_on_failure(proj, monkeypatch, capsys):
    real = newspec._render
    calls = []

    def boom(*a, **k):
        calls.append(1)
        if len(calls) == 3:
            raise OSError("disk full")
        return real(*a, **k)

    monkeypatch.setattr(newspec, "_render", boom)
    assert main(["new-spec", "SPEC-010", "T"]) == 1
    assert not (proj / "specs/SPEC-010").exists()
    assert "Scaffold failed" in capsys.readouterr().err


def test_trailing_newline_ids_rejected(proj):
    assert main(["new-spec", "SPEC-011\n", "T"]) == 1
    assert main(["new-spec", "SEC-HOTFIX-001\n", "T"]) == 1
    assert main(["new-spec", "SPIKE-003\n", "T", "--type", "spike"]) == 1
    assert not (proj / "specs").exists() and not (proj / "spikes").exists()


def test_keyboard_interrupt_rolls_back(proj, monkeypatch):
    def boom(*a, **k):
        raise KeyboardInterrupt
    monkeypatch.setattr(newspec, "_render", boom)
    with pytest.raises(KeyboardInterrupt):
        main(["new-spec", "SPEC-012", "T"])
    assert not (proj / "specs/SPEC-012").exists()


def test_wrapper_anchors_to_repo_root(tmp_path):
    import subprocess
    bash = shutil.which("bash")
    if not bash:
        pytest.skip("bash required")
    root = tmp_path / "my repo"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    r = subprocess.run([bash, str(REPO_ROOT / "scripts/install-cl-sdd.sh"), str(root)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    sub = root / "deep" / "er"
    sub.mkdir(parents=True)
    r = subprocess.run([bash, str(root / "scripts/new-spec.sh"), "SPEC-020", "T"],
                       cwd=sub, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (root / "specs/SPEC-020/Appendix-A-Intake.md").is_file()
    assert not (sub / "specs").exists()


# m1: ids need at least three digits, matching trace/gates.
@pytest.mark.parametrize("bad", ["SPEC-1", "SPEC-01", "SEC-HOTFIX-12"])
def test_short_spec_id_rejected(proj, bad):
    assert main(["new-spec", bad, "T"]) == 1
    assert not (proj / "specs" / bad).exists()


def test_short_spike_id_rejected(proj):
    assert main(["new-spec", "SPIKE-1", "T", "--type", "spike"]) == 1


def test_four_digit_id_ok(proj):
    assert main(["new-spec", "SPEC-1000", "T"]) == 0


# m3: like every other command, new-spec must run from the repository root.
def test_no_config_exit_2(proj, capsys):
    (proj / "cl-sdd.config.toml").unlink()
    assert main(["new-spec", "SPEC-001", "T"]) == 2
    err = capsys.readouterr().err
    assert "run from the repository root (cl-sdd.config.toml not found)" in err
    assert not (proj / "specs").exists()
