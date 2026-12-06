"""gates: gate status from GitHub/git records; everything unprovable is pending."""
import json
from pathlib import Path

import pytest

from cl_sdd import __main__ as cli
from cl_sdd.config import ConfigError, load_config
from cl_sdd.gates import GateError, GhUnavailable, _extract_at, gate_status
from cl_sdd.hashing import deliverable_hash

SPEC = "SPEC-001"


def make_repo(tmp_path, profile="solo-lite", verdict="Pass", manifest=True,
              deliverable='["src"]', hash_override=None):
    (tmp_path / "cl-sdd.config.toml").write_text(
        f'[framework]\nprofile = "{profile}"\n[verify]\ndeliverable = {deliverable}\n',
        encoding="utf-8")
    (tmp_path / "specs" / SPEC / "verification").mkdir(parents=True)
    src = tmp_path / "src"
    src.mkdir()
    (src / "a.py").write_text("x = 1\n", encoding="utf-8")
    h = hash_override or deliverable_hash(tmp_path, ["src"])
    if manifest:
        (tmp_path / "specs" / SPEC / "verification" / "manifest.json").write_text(
            json.dumps({"deliverable_hash": h, "verdict": verdict, "mode": "white-box"}),
            encoding="utf-8")
    return load_config(tmp_path)


def extract_ok(root, oid, paths, dest):
    (Path(dest) / "src").mkdir(parents=True, exist_ok=True)
    (Path(dest) / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")


def extract_other(root, oid, paths, dest):
    (Path(dest) / "src").mkdir(parents=True, exist_ok=True)
    (Path(dest) / "src" / "a.py").write_text("x = 2\n", encoding="utf-8")


def pr(number, files, author="alice", merger="bob", merged="2026-01-10T00:00:00Z",
       reviews=(), oid="abc123def456", title=f"{SPEC}: change", branch=f"feat/{SPEC}"):
    return {"number": number, "title": title, "headRefName": branch,
            "author": {"login": author}, "mergedBy": {"login": merger},
            "mergeCommit": {"oid": oid}, "mergedAt": merged,
            "files": [{"path": f} for f in files],
            "reviews": [{"author": {"login": a}, "state": s} for a, s in reviews]}


def fake_gh(prs=(), deployments=(), statuses=()):
    def gh(args):
        if args[:2] == ["pr", "list"]:
            return list(prs)
        if args[:2] == ["repo", "view"]:
            return {"nameWithOwner": "o/r", "defaultBranchRef": {"name": "main"}}
        if args[0] == "api" and args[1].endswith("/statuses"):
            return list(statuses)
        if args[0] == "api" and "/deployments" in args[1]:
            return list(deployments)
        raise AssertionError(args)
    return gh


LAST_ACCEPT = {"text": ""}


def fake_git(committed=None, show=None, dirty=False):
    """committed: {'--format=%an': name, '--format=%cI': ts} or None for uncommitted.
    show: committed file content (default: what accept() last wrote)."""
    def git(args):
        if committed is None and args[0] in ("show", "log"):
            if args[0] == "show":
                raise GateError("path not in HEAD")
            return ""
        if args[0] == "show":
            return LAST_ACCEPT["text"] if show is None else show
        if args[0] == "status":
            return " M specs/x\n" if dirty else ""
        if args[0] == "log":
            return committed[args[2]] + "\n"
        return ""
    return git


COMMITTED = {"--format=%an": "carol", "--format=%cI": "2026-01-12T00:00:00+00:00"}
G1_PR = pr(1, [f"specs/{SPEC}/Appendix-B-Design.md"])
IMPL = pr(2, ["src/a.py"], merged="2026-01-11T00:00:00Z",
          reviews=[("dave", "APPROVED")])


def by_gate(rows):
    return {r.gate: r for r in rows}


def accept(cfg, text="Decision: Accepted\n"):
    LAST_ACCEPT["text"] = text
    (cfg.root / "specs" / SPEC / "acceptance.md").write_text(text, encoding="utf-8")


def test_solo_all_passed(tmp_path):
    cfg = make_repo(tmp_path)
    accept(cfg)
    gh = fake_gh([G1_PR, IMPL], deployments=[{"id": 9}],
                 statuses=[{"state": "success", "creator": {"login": "erin"}}])
    rows = gate_status(cfg, SPEC, gh, fake_git(COMMITTED), extract_ok)
    assert [r.gate for r in rows] == [1, 2, 4, 5]
    assert rows[1].name == "2+3 Build & Verify"
    assert all(r.state == "passed" for r in rows)
    assert rows[0].signer == "bob" and rows[0].at == "2026-01-10T00:00:00Z"
    assert rows[2].signer == "carol"
    assert rows[3].signer == "erin"


def test_team_self_approval_not_counted(tmp_path):
    cfg = make_repo(tmp_path, "team")
    impl = pr(2, ["src/a.py"], author="alice", reviews=[("alice", "APPROVED")])
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([G1_PR, impl]), fake_git(), extract_ok))
    assert rows[2].state == "pending"
    assert rows[3].state == "pending"
    assert rows[1].state == "passed"


def test_team_g3_requires_nonauthor_approval(tmp_path):
    cfg = make_repo(tmp_path, "team")
    impl = pr(2, ["src/a.py"], reviews=[("alice", "APPROVED")])
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([impl]), fake_git(), extract_ok))
    assert rows[3].state == "pending"
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), extract_ok))
    assert rows[2].state == "passed" and rows[3].state == "passed"
    assert [r.gate for r in gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), extract_ok)] \
        == [1, 2, 3, 4, 5]


def test_hash_mismatch_g3_failed(tmp_path):
    cfg = make_repo(tmp_path, "team")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), extract_other))
    assert rows[3].state == "failed"
    manifest_h = deliverable_hash(tmp_path, ["src"])
    assert manifest_h[:12] in rows[3].evidence
    assert "mismatch" in rows[3].evidence
    from cl_sdd.hashing import deliverable_hash as dh
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        extract_other(None, "x", [], t)
        assert dh(Path(t), ["src"])[:12] in rows[3].evidence


def test_solo_hash_mismatch_failed(tmp_path):
    cfg = make_repo(tmp_path)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), extract_other))
    assert rows[2].state == "failed"


def test_verdict_fail_equal_hash_failed(tmp_path):
    cfg = make_repo(tmp_path, verdict="Fail")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), extract_ok))
    assert rows[2].state == "failed"


def test_no_manifest_pending(tmp_path):
    cfg = make_repo(tmp_path, manifest=False)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), extract_ok))
    assert rows[2].state == "pending" and "no verification manifest" in rows[2].evidence


def test_extraction_failure_pending(tmp_path):
    cfg = make_repo(tmp_path)

    def boom(*a):
        raise RuntimeError("bad object")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL]), fake_git(), boom))
    assert rows[2].state == "pending" and "bad object" in rows[2].evidence


def test_no_data_all_pending(tmp_path):
    cfg = make_repo(tmp_path, "team")
    rows = gate_status(cfg, SPEC, fake_gh(), fake_git(), extract_ok)
    assert len(rows) == 5
    assert all(r.state == "pending" for r in rows)
    assert all(r.signer is None and r.at is None for r in rows)


def test_gh_missing_reports_pending_with_reason(tmp_path):
    cfg = make_repo(tmp_path, "team")
    accept(cfg)

    def gh(args):
        raise GhUnavailable("gh not installed")
    rows = by_gate(gate_status(cfg, SPEC, gh, fake_git(COMMITTED), extract_ok))
    for g in (1, 2, 3, 5):
        assert rows[g].state == "pending"
        assert "gh not installed" in rows[g].evidence
    assert rows[4].state == "passed"


def test_g4_bold_decision(tmp_path):
    cfg = make_repo(tmp_path)
    accept(cfg, "# Acceptance\n\n**Decision:** Accepted\n")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(COMMITTED), extract_ok))
    assert rows[4].state == "passed" and rows[4].signer == "carol"
    assert rows[4].at == "2026-01-12T00:00:00+00:00"


def test_g4_not_accepted_or_missing_pending(tmp_path):
    cfg = make_repo(tmp_path)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(COMMITTED), extract_ok))
    assert rows[4].state == "pending"
    accept(cfg, "Decision: Rejected\n")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(COMMITTED), extract_ok))
    assert rows[4].state == "pending"


def test_g4_uncommitted_pending(tmp_path):
    cfg = make_repo(tmp_path)
    accept(cfg)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(None), extract_ok))
    assert rows[4].state == "pending" and "not committed" in rows[4].evidence


def test_g5_success_and_no_success(tmp_path):
    cfg = make_repo(tmp_path)
    gh = fake_gh(deployments=[{"id": 9}],
                 statuses=[{"state": "pending", "creator": {"login": "x"}}])
    rows = by_gate(gate_status(cfg, SPEC, gh, fake_git(), extract_ok))
    assert rows[5].state == "pending"


def test_deliverable_prefix_not_substring(tmp_path):
    cfg = make_repo(tmp_path)
    near = pr(2, ["srcfoo/x.py", "docs/src/y.py"], reviews=[("dave", "APPROVED")])
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([near]), fake_git(), extract_ok))
    assert rows[2].state == "pending" and "no merged PR" in rows[2].evidence


def test_latest_impl_pr_wins(tmp_path):
    cfg = make_repo(tmp_path, "team")
    old = pr(2, ["src/a.py"], merged="2026-01-01T00:00:00Z", reviews=[("dave", "APPROVED")])
    new = pr(3, ["src/a.py"], merged="2026-01-20T00:00:00Z")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([old, new]), fake_git(), extract_ok))
    assert rows[2].state == "pending"


def test_unknown_profile_rejected(tmp_path):
    cfg = make_repo(tmp_path)
    from dataclasses import replace
    with pytest.raises(ConfigError):
        gate_status(replace(cfg, profile="weird"), SPEC, fake_gh(), fake_git(), extract_ok)


def test_cli_table_and_errors(tmp_path, monkeypatch, capsys):
    make_repo(tmp_path, "team")
    monkeypatch.chdir(tmp_path)
    import cl_sdd.gates as g
    monkeypatch.setattr(g, "_default_gh", lambda root: (lambda a: (_ for _ in ()).throw(
        GhUnavailable("no gh"))))
    assert cli.main(["gates", SPEC]) == 0
    out = capsys.readouterr().out
    assert "Gate" in out and "Evidence" in out and "no gh" in out
    assert cli.main(["gates", "SPEC-999"]) == 2
    assert cli.main(["gates", "bogus"]) == 2
    assert cli.main(["gates"]) == 2
    capsys.readouterr()


def test_cli_unknown_profile_exit_2(tmp_path, monkeypatch, capsys):
    make_repo(tmp_path)
    cfgp = tmp_path / "cl-sdd.config.toml"
    cfgp.write_text(cfgp.read_text().replace("solo-lite", "weird"))
    monkeypatch.chdir(tmp_path)
    assert cli.main(["gates", SPEC]) == 2
    assert "profile" in capsys.readouterr().err


def test_g4_uncommitted_edit_stays_pending(tmp_path):
    cfg = make_repo(tmp_path)
    accept(cfg)  # working tree says Accepted
    git = fake_git(COMMITTED, show="Decision: Pending\n", dirty=True)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), git, extract_ok))
    assert rows[4].state == "pending" and "uncommitted" in rows[4].evidence


def test_g4_committed_accepted_dirty_notes(tmp_path):
    cfg = make_repo(tmp_path)
    accept(cfg)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(COMMITTED, dirty=True),
                               extract_ok))
    assert rows[4].state == "passed" and "uncommitted" in rows[4].evidence


@pytest.mark.parametrize("text", [
    "Decision: Accepted | Rejected\n",
    "**Decision:** Accepted / Rejected\n",
    "```\nDecision: Accepted\n```\n",
    "~~~\n**Decision:** Accepted\n~~~\n",
])
def test_g4_template_forms_pending(tmp_path, text):
    cfg = make_repo(tmp_path)
    accept(cfg, text)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(COMMITTED), extract_ok))
    assert rows[4].state == "pending"


@pytest.mark.parametrize("text", ["**Decision: Accepted**\n", "Decision: Accepted.\n",
                                  "**Decision:** Accepted\n"])
def test_g4_accepted_forms_pass(tmp_path, text):
    cfg = make_repo(tmp_path)
    accept(cfg, text)
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(), fake_git(COMMITTED), extract_ok))
    assert rows[4].state == "passed"


def test_pr_history_truncated_caps_g2_g3(tmp_path):
    cfg = make_repo(tmp_path, "team")
    prs = [IMPL] + [pr(100 + i, ["docs/x.md"]) for i in range(199)]
    rows = by_gate(gate_status(cfg, SPEC, fake_gh(prs), fake_git(), extract_ok))
    assert rows[2].state == rows[3].state == "pending"
    assert "truncated at 200" in rows[2].evidence
    (tmp_path / "s").mkdir()
    solo = make_repo(tmp_path / "s")
    rows = by_gate(gate_status(solo, SPEC, fake_gh(prs), fake_git(), extract_ok))
    assert rows[2].state == "pending"


def test_file_list_truncated_caps(tmp_path):
    cfg = make_repo(tmp_path, "team")
    big = pr(5, [f"docs/f{i}.md" for i in range(100)])
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([IMPL, big]), fake_git(), extract_ok))
    assert rows[2].state == "pending" and "truncated" in rows[2].evidence


def test_base_branch_passed_to_gh(tmp_path):
    cfg = make_repo(tmp_path)
    seen = []
    inner = fake_gh([IMPL])

    def gh(args):
        seen.append(args)
        return inner(args)
    gate_status(cfg, SPEC, gh, fake_git(), extract_ok)
    lst = next(a for a in seen if a[:2] == ["pr", "list"])
    assert lst[lst.index("--base") + 1] == "main"


def test_approve_then_changes_requested_pending(tmp_path):
    cfg = make_repo(tmp_path, "team")
    impl = pr(2, ["src/a.py"], reviews=[("dave", "APPROVED"), ("dave", "CHANGES_REQUESTED")])
    impl["reviews"][0]["submittedAt"] = "2026-01-10T01:00:00Z"
    impl["reviews"][1]["submittedAt"] = "2026-01-10T02:00:00Z"
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([impl]), fake_git(), extract_ok))
    assert rows[2].state == "pending" and rows[3].state == "pending"


def test_approve_then_comment_still_approved(tmp_path):
    cfg = make_repo(tmp_path, "team")
    impl = pr(2, ["src/a.py"], reviews=[("dave", "APPROVED"), ("dave", "COMMENTED")])
    impl["reviews"][0]["submittedAt"] = "2026-01-10T01:00:00Z"
    impl["reviews"][1]["submittedAt"] = "2026-01-10T02:00:00Z"
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([impl]), fake_git(), extract_ok))
    assert rows[2].state == "passed"


def test_g5_newest_status_failure_not_passed(tmp_path):
    cfg = make_repo(tmp_path)
    gh = fake_gh(deployments=[{"id": 9}], statuses=[
        {"state": "failure", "creator": {"login": "x"}},
        {"state": "success", "creator": {"login": "y"}}])
    rows = by_gate(gate_status(cfg, SPEC, gh, fake_git(), extract_ok))
    assert rows[5].state == "pending"


def test_g1_appendix_b_name_rule(tmp_path):
    cfg = make_repo(tmp_path)
    for name, want in [("Appendix-Bfoo.md", "pending"), ("Appendix-B.md", "passed"),
                       ("Appendix-B-Feature-Spec.md", "passed")]:
        p = pr(1, [f"specs/{SPEC}/{name}"])
        rows = by_gate(gate_status(cfg, SPEC, fake_gh([p]), fake_git(), extract_ok))
        assert rows[1].state == want, name


def test_malformed_gh_shapes_pending(tmp_path):
    cfg = make_repo(tmp_path, "team")

    def gh(args):
        if args[:2] == ["repo", "view"]:
            return {"nameWithOwner": "o/r", "defaultBranchRef": {"name": "main"}}
        return {"unexpected": 1}
    rows = gate_status(cfg, SPEC, gh, fake_git(), extract_ok)
    assert all(r.state == "pending" for r in rows if r.gate != 4)


def test_extract_at_real_git_repo(tmp_path):
    import shutil
    import subprocess
    if not shutil.which("git"):
        pytest.skip("git not on PATH")
    cfg = make_repo(tmp_path)

    def g(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@x", *a],
                       cwd=tmp_path, check=True, capture_output=True)
    g("init", "-q")
    g("add", "src")
    g("commit", "-qm", "c")
    (tmp_path / "src" / "a.py").write_text("changed\n", encoding="utf-8")  # post-commit drift
    dest = tmp_path / "out"
    dest.mkdir()
    _extract_at(tmp_path, "HEAD", ["src"], dest)
    (tmp_path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    assert deliverable_hash(dest, ["src"]) == deliverable_hash(tmp_path, ["src"])


# F4: G2/G3 judge only merged PRs that name this spec in their title or branch.

def test_other_specs_pr_does_not_pass_g2_g3(tmp_path):
    cfg = make_repo(tmp_path, "team")
    other = pr(5, ["src/a.py"], merged="2026-01-20T00:00:00Z", reviews=[("dave", "APPROVED")],
               title="SPEC-002: other feature", branch="feat/SPEC-002-other")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([G1_PR, other]), fake_git(), extract_ok))
    assert rows[2].state == "pending" and rows[3].state == "pending"
    assert SPEC in rows[2].evidence


def test_other_spec_newer_pr_ignored_own_pr_judged(tmp_path):
    cfg = make_repo(tmp_path, "team")
    own = pr(2, ["src/a.py"], merged="2026-01-11T00:00:00Z", reviews=[("dave", "APPROVED")],
             title="calc", branch="feat/spec-001-calc")
    other = pr(5, ["src/a.py"], merged="2026-01-20T00:00:00Z", oid="fff",
               title="SPEC-002 other", branch="feat/x")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([G1_PR, own, other]), fake_git(), extract_ok))
    assert rows[2].state == "passed" and "PR #2" in rows[2].evidence
    assert rows[3].state == "passed"


def test_spec_id_prefix_does_not_match_longer_id(tmp_path):
    cfg = make_repo(tmp_path)
    p = pr(2, ["src/a.py"], title="SPEC-0010 thing", branch="feat/SPEC-0010")
    rows = by_gate(gate_status(cfg, SPEC, fake_gh([G1_PR, p]), fake_git(), extract_ok))
    assert rows[2].state == "pending"


def test_gh_fields_include_title_and_branch(tmp_path):
    cfg = make_repo(tmp_path)
    seen = []
    base = fake_gh([G1_PR, IMPL])
    def gh(args):
        seen.append(args)
        return base(args)
    gate_status(cfg, SPEC, gh, fake_git(), extract_ok)
    fields = next(a[a.index("--json") + 1] for a in seen if a[:2] == ["pr", "list"])
    assert "title" in fields.split(",") and "headRefName" in fields.split(",")
