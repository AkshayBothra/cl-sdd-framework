"""ci: PR checks run against a real temp git repo (main base commit + a feature branch)."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from cl_sdd import rules
from cl_sdd.__main__ import main
from cl_sdd.config import load_config
from cl_sdd.hashing import deliverable_hash
from conftest import REPO_ROOT

PR = "SPEC-001 add calculator feat/SPEC-001-calc"


def git(root, *args):
    p = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args],
                       cwd=root, capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    return p.stdout


@pytest.fixture
def repo(sample_repo, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    src = sample_repo / "rules" / "cl-sdd-rules.md"
    src.parent.mkdir(parents=True)
    shutil.copy(REPO_ROOT / "rules" / "cl-sdd-rules.md", src)
    rules.sync(sample_repo)
    git(sample_repo, "init", "-q", "-b", "main")
    git(sample_repo, "add", "-A")
    git(sample_repo, "commit", "-qm", "base")
    git(sample_repo, "checkout", "-qb", "feat")
    monkeypatch.chdir(sample_repo)
    return sample_repo


def commit(root, msg="change"):
    git(root, "add", "-A")
    git(root, "commit", "-qm", msg)


def run_ci(capsys, pr_text=PR, base="main"):
    code = main(["ci", "--pr-text", pr_text, "--base", base])
    cap = capsys.readouterr()
    return code, cap.out, cap.err


def write_manifest(root, verdict="Pass"):
    cfg = load_config(root)
    p = root / "specs" / "SPEC-001" / "verification" / "manifest.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"verdict": verdict,
                             "deliverable_hash": deliverable_hash(root, cfg.deliverable)}),
                 encoding="utf-8")


def edit_src(root):
    with open(root / "src" / "calc.py", "a", encoding="utf-8", newline="\n") as f:
        f.write("\n\ndef sub(a, b):\n    return a - b\n")


def test_no_spec_id_fails(repo, capsys):
    code, out, _ = run_ci(capsys, pr_text="just a title")
    assert code == 1
    assert "FAIL spec-id:" in out


def test_adopt_branch_skips(repo, capsys):
    code, out, _ = run_ci(capsys, pr_text="adopt chore/adopt-cl-sdd")
    assert code == 0
    assert "SKIP spec-id" in out
    assert "PASS spike-guard" in out and "PASS rules-sync" in out
    assert "FAIL" not in out


def test_docs_only_pr_skips_binding(repo, capsys):
    (repo / "docs" / "note.md").write_text("hi\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 0, out
    assert "PASS trace SPEC-001" in out
    assert "SKIP verify-binding SPEC-001: no deliverable change" in out


def test_src_change_without_manifest_fails(repo, capsys):
    edit_src(repo)
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1
    assert "FAIL verify-binding SPEC-001: no verification manifest" in out


def test_src_change_after_verify_fails(repo, capsys):
    write_manifest(repo)
    edit_src(repo)
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1
    assert "FAIL verify-binding SPEC-001" in out and "changed after verification" in out


def test_verified_pass_passes(repo, capsys):
    edit_src(repo)
    write_manifest(repo)
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 0, out
    assert "PASS verify-binding SPEC-001" in out
    h = deliverable_hash(repo, load_config(repo).deliverable)
    assert ("PASS verify-binding SPEC-001: manifest verdict Pass matches current code "
            f"({h[:12]})") in out


def test_spike_import_fails(repo, capsys):
    (repo / "app.py").write_text("from spikes.x import y\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1
    assert "FAIL spike-guard" in out and "app.py:1" in out


def test_spike_inside_spikes_dir_ok(repo, capsys):
    (repo / "spikes").mkdir()
    (repo / "spikes" / "a.py").write_text("import spikes\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert "PASS spike-guard" in out


def test_behaviour_doc_warns_not_fails(repo, capsys):
    edit_src(repo)
    write_manifest(repo)
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 0, out
    assert "WARN behaviour-doc" in out and "docs/behaviour/calc.md" in out


def test_behaviour_doc_present_passes(repo, capsys):
    edit_src(repo)
    write_manifest(repo)
    (repo / "docs" / "behaviour").mkdir(parents=True)
    (repo / "docs" / "behaviour" / "calc.md").write_text("x\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert "WARN" not in out


def test_bad_base_ref_fails_not_skips(repo, capsys):
    code, out, _ = run_ci(capsys, base="nope/missing")
    assert code == 1
    assert "FAIL diff:" in out
    assert "SKIP verify-binding" not in out


def test_verdict_fail_fails(repo, capsys):
    edit_src(repo)
    write_manifest(repo, verdict="Fail")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1
    assert "FAIL verify-binding SPEC-001: verdict is Fail" in out


def test_rules_out_of_sync_fails(repo, capsys):
    (repo / "CLAUDE.md").write_text(rules.HEADER + "\nstale\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1
    assert "FAIL rules-sync" in out and "CLAUDE.md" in out


def test_lowercase_id_normalised_and_deduped(repo, capsys):
    code, out, _ = run_ci(capsys, pr_text="spec-001 feat/SPEC-001-x")
    assert "PASS spec-id: SPEC-001" in out
    assert out.count("trace SPEC-001") == 1


def test_unknown_spec_dir_fails(repo, capsys):
    code, out, _ = run_ci(capsys, pr_text="SPEC-999 thing")
    assert code == 1
    assert "FAIL spec-id" in out and "SPEC-999" in out


def test_github_annotations(repo, capsys, monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    code, out, _ = run_ci(capsys, pr_text="no id")
    assert "::error::spec-id:" in out


def test_usage_errors(repo, capsys):
    assert main(["ci", "--base", "main"]) == 2
    assert main(["ci", "--pr-text", "x"]) == 2


def test_adopt_with_deliverable_change_fails(repo, capsys):
    edit_src(repo)
    commit(repo)
    code, out, _ = run_ci(capsys, pr_text="x chore/adopt-cl-sdd")
    assert code == 1
    assert "FAIL adopt:" in out and "src/calc.py" in out


def test_adopt_docs_only_skips(repo, capsys):
    (repo / "docs" / "n.md").write_text("hi\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys, pr_text="Chore/Adopt-CL-SDD")
    assert code == 0, out
    assert "SKIP spec-id: adoption PR" in out


def test_adopt_bad_base_fails(repo, capsys):
    code, out, _ = run_ci(capsys, pr_text="chore/adopt-cl-sdd", base="nope/missing")
    assert code == 1 and "FAIL diff:" in out


def test_rename_out_of_deliverable_counts(repo, capsys):
    (repo / "lib").mkdir()
    git(repo, "mv", "src/calc.py", "lib/calc.py")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1
    assert "FAIL verify-binding SPEC-001" in out


def test_spike_import_in_env_dir_flagged(repo, capsys):
    (repo / "env").mkdir()
    (repo / "env" / "x.py").write_text("import spikes\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys)
    assert code == 1 and "env/x.py:1" in out


def test_spikes_helper_not_flagged(repo, capsys):
    (repo / "h.py").write_text("import spikes_helper\n", encoding="utf-8")
    commit(repo)
    _, out, _ = run_ci(capsys)
    assert "PASS spike-guard" in out


def test_sec_hotfix_id(repo, capsys):
    shutil.copytree(repo / "specs" / "SPEC-001", repo / "specs" / "SEC-HOTFIX-001")
    for f in (repo / "specs" / "SEC-HOTFIX-001").iterdir():
        f.write_text(f.read_text(encoding="utf-8").replace("SPEC-001", "SEC-HOTFIX-001"),
                     encoding="utf-8", newline="\n")
    commit(repo)
    code, out, _ = run_ci(capsys, pr_text="fix sec-hotfix-001")
    assert "PASS spec-id: SEC-HOTFIX-001" in out


# F2: unmanaged (hand-merged) and missing rule files warn, never fail.

def test_rules_unmanaged_warns_with_migration_hint(repo, capsys):
    (repo / "CLAUDE.md").write_text("# our own CLAUDE.md with CL-SDD merged in\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys, pr_text="chore/adopt-cl-sdd")
    assert code == 0, out
    assert "FAIL rules-sync" not in out
    line = next(l for l in out.splitlines() if l.startswith("WARN rules-sync"))
    assert "CLAUDE.md" in line and "unmanaged" in line
    assert "rules/cl-sdd-rules.md" in line and "cl-sdd sync-rules" in line


def test_rules_missing_cursor_warns(repo, capsys):
    (repo / ".cursor" / "rules" / "cl-sdd.mdc").unlink()
    commit(repo)
    code, out, _ = run_ci(capsys, pr_text="chore/adopt-cl-sdd")
    assert code == 0, out
    assert "WARN rules-sync" in out and ".cursor/rules/cl-sdd.mdc" in out and "missing" in out


def test_rules_stale_and_unmanaged_fail_and_warn(repo, capsys):
    (repo / "CLAUDE.md").write_text(rules.HEADER + "\nstale\n", encoding="utf-8")
    (repo / "AGENTS.md").write_text("mine\n", encoding="utf-8")
    commit(repo)
    code, out, _ = run_ci(capsys, pr_text="chore/adopt-cl-sdd")
    assert code == 1
    assert any(l.startswith("FAIL rules-sync") and "CLAUDE.md" in l and "AGENTS.md" not in l
               for l in out.splitlines())
    assert any(l.startswith("WARN rules-sync") and "AGENTS.md" in l for l in out.splitlines())


def test_rules_current_passes(repo, capsys):
    _, out, _ = run_ci(capsys, pr_text="chore/adopt-cl-sdd")
    assert "PASS rules-sync" in out and "WARN rules-sync" not in out


# m2: workflow-command injection via newlines / % in the message is escaped.

def test_annotation_message_escaped(repo, capsys, monkeypatch):
    from cl_sdd import ci
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setattr(ci, "run_checks", lambda root, t, b: [
        ("FAIL", "x", "100% bad\r\n::error::forged"), ("WARN", "y", "a\nb")])
    assert main(["ci", "--pr-text", "SPEC-001", "--base", "main"]) == 1
    out = capsys.readouterr().out
    assert "::error::x: 100%25 bad%0D%0A::error::forged" in out
    assert "::warning::y: a%0Ab" in out
    assert not any(l.startswith("::error::forged") for l in out.splitlines())


# m1: ids need at least three digits.

def test_short_spec_id_not_recognised():
    from cl_sdd.ci import extract_ids
    assert extract_ids("SPEC-1 and SPEC-01 sec-hotfix-12") == []
    assert extract_ids("feat/spec-0001_x SEC-HOTFIX-123") == ["SPEC-0001", "SEC-HOTFIX-123"]
