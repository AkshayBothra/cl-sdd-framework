import os

import pytest

from cl_sdd.config import load_config
from cl_sdd.hashing import file_sha256
from cl_sdd.spec import load_spec
from cl_sdd.workspace import WorkspaceError, build_workspace

APPENDICES = {
    "specs/SPEC-001/Appendix-B-Feature-Spec.md",
    "specs/SPEC-001/Appendix-C-Acceptance-Criteria.md",
    "specs/SPEC-001/Appendix-D-Test-Plan.md",
}
ADR = "docs/adr/0001-x.md"


def _build(repo, dest, black_box=False):
    cfg = load_config(repo)
    return build_workspace(cfg, load_spec(repo, "SPEC-001"), dest, black_box)


def test_whitebox_contents(sample_repo, tmp_path):
    m = _build(sample_repo, tmp_path / "ws")
    assert set(m.files) == APPENDICES | {ADR, "src/calc.py",
                                         "tests/fast/test_calc.py"}
    assert m.black_box is False
    assert not (tmp_path / "ws" / "specs" / "SPEC-001"
                / "Appendix-A-Intake.md").exists()


def test_blackbox_excludes_source(sample_repo, tmp_path):
    m = _build(sample_repo, tmp_path / "ws", black_box=True)
    assert set(m.files) == APPENDICES | {ADR}
    assert not any(k.startswith(("src/", "tests/")) for k in m.files)
    assert not (tmp_path / "ws" / "src").exists()
    assert m.black_box is True


def test_blackbox_and_whitebox_share_deliverable_hash(sample_repo, tmp_path):
    a = _build(sample_repo, tmp_path / "a", black_box=True)
    b = _build(sample_repo, tmp_path / "b", black_box=False)
    assert a.deliverable_hash == b.deliverable_hash and len(a.deliverable_hash) == 64


def test_never_copies_git_or_notes(sample_repo, tmp_path):
    for rel in (".git/HEAD", "specs/SPEC-001/notes.md", "specs/SPEC-001/notes-2.txt",
                "specs/SPEC-002/x.md", "build.log", "src/debug.log",
                "src/__pycache__/calc.cpython-312.pyc", "docs/adr/0002-other.md"):
        p = sample_repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("secret", encoding="utf-8")
    m = _build(sample_repo, tmp_path / "ws")
    ws = tmp_path / "ws"
    for bad in (".git", "specs/SPEC-002", "build.log", "src/debug.log",
                "specs/SPEC-001/notes.md", "specs/SPEC-001/notes-2.txt",
                "docs/adr/0002-other.md", "src/__pycache__"):
        assert not (ws / bad).exists(), bad
    assert not any(".git" in k.split("/") or k.endswith(".log") or "notes" in k
                   for k in m.files)


def test_manifest_hashes_match_files(sample_repo, tmp_path):
    m = _build(sample_repo, tmp_path / "ws")
    for rel, digest in m.files.items():
        assert file_sha256(tmp_path / "ws" / rel) == digest
        assert file_sha256(sample_repo / rel) == digest


def test_contract_files_copied_when_they_exist(sample_repo, tmp_path):
    b = sample_repo / "specs/SPEC-001/Appendix-B-Feature-Spec.md"
    b.write_text(b.read_text(encoding="utf-8").replace(
        "| **Interface Contracts** | `None` |",
        "| **Interface Contracts** | `docs/api.md, docs/missing.md` |"),
        encoding="utf-8", newline="\n")
    (sample_repo / "docs/api.md").write_text("api", encoding="utf-8")
    m = _build(sample_repo, tmp_path / "ws", black_box=True)
    assert "docs/api.md" in m.files
    assert "docs/missing.md" not in m.files


def test_contract_path_traversal_rejected(sample_repo, tmp_path):
    (tmp_path / "outside.md").write_text("x", encoding="utf-8")
    b = sample_repo / "specs/SPEC-001/Appendix-B-Feature-Spec.md"
    b.write_text(b.read_text(encoding="utf-8").replace(
        "| **Interface Contracts** | `None` |",
        "| **Interface Contracts** | `../outside.md` |"),
        encoding="utf-8", newline="\n")
    m = _build(sample_repo, tmp_path / "ws", black_box=True)
    assert not any("outside" in k for k in m.files)


def test_workspace_path_with_spaces(sample_repo, tmp_path):
    m = _build(sample_repo, tmp_path / "ws dir" / "inner")
    assert "src/calc.py" in m.files


def _set_contracts(repo, value):
    b = repo / "specs/SPEC-001/Appendix-B-Feature-Spec.md"
    b.write_text(b.read_text(encoding="utf-8").replace(
        "| **Interface Contracts** | `None` |",
        f"| **Interface Contracts** | `{value}` |"),
        encoding="utf-8", newline="\n")


@pytest.mark.parametrize("named", [
    "src/calc.py", "tests/fast/test_calc.py", "specs/SPEC-002/x.md",
    "specs/SPEC-001/Appendix-A-Intake.md", "specs/SPEC-001/notes.md", ".git/HEAD"])
def test_contract_cannot_pull_in_forbidden_files(sample_repo, tmp_path, named):
    p = sample_repo / named
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_text("x", encoding="utf-8")
    _set_contracts(sample_repo, named)
    m = _build(sample_repo, tmp_path / "ws", black_box=True)
    assert set(m.files) == APPENDICES | {ADR}
    assert not (tmp_path / "ws" / named).exists()


def test_notes_py_in_source_is_copied_but_log_is_not(sample_repo, tmp_path):
    (sample_repo / "src/notes.py").write_text("x = 1\n", encoding="utf-8")
    base = _build(sample_repo, tmp_path / "a")
    (sample_repo / "src/run.log").write_text("noise", encoding="utf-8")
    again = _build(sample_repo, tmp_path / "b")
    assert "src/notes.py" in base.files
    assert "src/run.log" not in again.files
    assert again.deliverable_hash == base.deliverable_hash


def test_symlinks_never_copied(sample_repo, tmp_path):
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    try:
        os.symlink(tmp_path / "secret.txt", sample_repo / "src/leak.txt")
        os.symlink(tmp_path / "secret.txt", sample_repo / "docs/api.md")
        os.symlink(sample_repo / ".git", sample_repo / "src/gitlink")
    except (OSError, NotImplementedError):
        pytest.skip("symlinks unavailable")
    _set_contracts(sample_repo, "docs/api.md")
    m = _build(sample_repo, tmp_path / "ws")
    assert not any("leak" in k or "api.md" in k or "gitlink" in k for k in m.files)
    assert not (tmp_path / "ws" / "src" / "leak.txt").exists()


@pytest.mark.parametrize("name", [
    "Appendix-B-Feature-Spec.md", "Appendix-C-Acceptance-Criteria.md",
    "Appendix-D-Test-Plan.md"])
def test_missing_appendix_raises(sample_repo, tmp_path, name):
    cfg = load_config(sample_repo)
    spec = load_spec(sample_repo, "SPEC-001")
    (sample_repo / "specs/SPEC-001" / name).unlink()
    with pytest.raises(WorkspaceError, match="Appendix-" + name[9]):
        build_workspace(cfg, spec, tmp_path / "ws", False)


def test_missing_adr_raises(sample_repo, tmp_path):
    (sample_repo / ADR).unlink()
    with pytest.raises(WorkspaceError, match="ADR-0001"):
        _build(sample_repo, tmp_path / "ws")


def test_missing_deliverable_path_raises(sample_repo, tmp_path):
    cfg = load_config(sample_repo)
    spec = load_spec(sample_repo, "SPEC-001")
    (sample_repo / "src/calc.py").unlink()
    (sample_repo / "src").rmdir()
    with pytest.raises(FileNotFoundError, match="src"):
        build_workspace(cfg, spec, tmp_path / "ws", True)


def test_nonempty_dest_refused_and_untouched(sample_repo, tmp_path):
    dest = tmp_path / "ws"
    dest.mkdir()
    (dest / "stale.py").write_text("old", encoding="utf-8")
    with pytest.raises(WorkspaceError, match="empty"):
        _build(sample_repo, dest, black_box=True)
    assert [p.name for p in dest.iterdir()] == ["stale.py"]


def test_existing_empty_dest_ok(sample_repo, tmp_path):
    dest = tmp_path / "ws"
    dest.mkdir()
    assert "src/calc.py" in _build(sample_repo, dest).files


def test_symlink_detection_logic_without_real_symlinks(sample_repo, tmp_path, monkeypatch):
    """Windows may not allow symlinks; simulate them so the logic always runs."""
    from pathlib import Path
    (sample_repo / "src/leak.txt").write_text("secret", encoding="utf-8")
    (sample_repo / "docs/api.md").write_text("api", encoding="utf-8")
    _set_contracts(sample_repo, "docs/api.md")
    real = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink",
                        lambda self: self.name in ("leak.txt", "api.md") or real(self))
    m = _build(sample_repo, tmp_path / "ws")
    assert not any("leak" in k or "api.md" in k for k in m.files)
    assert "src/calc.py" in m.files


@pytest.mark.parametrize("named", [
    "C:/Windows/win.ini", r"C:\x.md", r"\\server\share\x.md", "/etc/passwd",
    "Src/calc.py", "SPECS/SPEC-002/x.md", "Tests/fast/test_calc.py"])
def test_contract_escapes_never_copied(sample_repo, tmp_path, named):
    _set_contracts(sample_repo, named)
    ws = tmp_path / "ws"
    m = _build(sample_repo, ws, black_box=True)
    assert set(m.files) == APPENDICES | {ADR}
    assert sorted(p.relative_to(ws).as_posix() for p in ws.rglob("*") if p.is_file())         == sorted(m.files)
