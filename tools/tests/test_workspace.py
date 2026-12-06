from cl_sdd.config import load_config
from cl_sdd.hashing import file_sha256
from cl_sdd.spec import load_spec
from cl_sdd.workspace import build_workspace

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
