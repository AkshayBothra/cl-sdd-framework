import os
import shutil
from pathlib import Path

import pytest

from cl_sdd import rules
from cl_sdd.__main__ import main

REPO_ROOT = Path(__file__).resolve().parents[2]
GENERATED = ["CLAUDE.md", "AGENTS.md", ".cursor/rules/cl-sdd.mdc"]


@pytest.fixture
def rules_repo(tmp_path, monkeypatch):
    (tmp_path / "rules").mkdir()
    (tmp_path / "rules" / "cl-sdd-rules.md").write_text("# Rules\n\nBody.\n", encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_render_cursor_has_frontmatter_first():
    out = rules.render("cursor", "# Rules\n")
    assert out.startswith("---\ndescription: CL-SDD v1.4 Closed-Loop Spec-Driven Development "
                          "Governance & Security Contract\nglobs: [\"**/*\"]\nalwaysApply: true\n---\n")
    assert out.endswith(rules.HEADER + "\n# Rules\n")


def test_render_claude_and_agents_start_with_header():
    for target in ("claude", "agents"):
        assert rules.render(target, "# Rules\n") == rules.HEADER + "\n# Rules\n"


def test_render_unknown_target():
    with pytest.raises(ValueError):
        rules.render("vim", "x")


def test_sync_writes_three(rules_repo):
    written = rules.sync(rules_repo)
    assert sorted(written) == sorted(GENERATED)
    for rel in GENERATED:
        assert (rules_repo / rel).is_file()
    assert b"\r\n" not in (rules_repo / "CLAUDE.md").read_bytes()
    assert rules.check(rules_repo) == []


def test_sync_does_not_rewrite_unchanged(rules_repo):
    rules.sync(rules_repo)
    p = rules_repo / "AGENTS.md"
    os.utime(p, (1000, 1000))
    (rules_repo / "CLAUDE.md").write_text("drift", encoding="utf-8")
    assert rules.sync(rules_repo) == ["CLAUDE.md"]
    assert p.stat().st_mtime == 1000


def test_check_detects_drift(rules_repo, capsys):
    rules.sync(rules_repo)
    (rules_repo / "AGENTS.md").write_text("edited\n", encoding="utf-8")
    assert main(["sync-rules", "--check"]) == 1
    cap = capsys.readouterr()
    assert cap.out.splitlines() == ["AGENTS.md"]
    assert "run: cl-sdd sync-rules" in cap.err


def test_check_clean_exit_0(rules_repo):
    assert main(["sync-rules"]) == 0
    assert main(["sync-rules", "--check"]) == 0


def test_crlf_only_difference_is_not_drift(rules_repo):
    rules.sync(rules_repo)
    p = rules_repo / "CLAUDE.md"
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert rules.check(rules_repo) == []


def test_check_reports_missing_generated_file(rules_repo):
    rules.sync(rules_repo)
    (rules_repo / ".cursor" / "rules" / "cl-sdd.mdc").unlink()
    assert rules.check(rules_repo) == [".cursor/rules/cl-sdd.mdc"]


def test_missing_source_exit_2(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    for args in (["sync-rules"], ["sync-rules", "--check"]):
        assert main(args) == 2
        err = capsys.readouterr().err
        assert "rules/cl-sdd-rules.md" in err and "Traceback" not in err


def test_bad_args_exit_2(rules_repo):
    assert main(["sync-rules", "--bogus"]) == 2


def test_real_repo_in_sync():
    assert rules.check(REPO_ROOT) == []
