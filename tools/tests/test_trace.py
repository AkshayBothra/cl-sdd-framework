import pytest

from cl_sdd.__main__ import main

TEST_FILE = "tests/fast/test_calc.py"


@pytest.fixture
def run(sample_repo, monkeypatch, capsys):
    monkeypatch.chdir(sample_repo)

    def _run(*args):
        code = main(["trace", *args])
        out = capsys.readouterr()
        return code, out.out, out.err
    return _run


def test_all_covered_exit_0(run):
    code, out, err = run("SPEC-001")
    assert code == 0, err
    assert "AC1" in out and "test_calc.py::" in out


def test_missing_ac_exit_1(run, sample_repo):
    p = sample_repo / TEST_FILE
    p.write_text(p.read_text(encoding="utf-8").replace("SPEC-001-AC2", "nothing"),
                 encoding="utf-8")
    code, out, err = run("SPEC-001")
    assert code == 1
    assert "SPEC-001-AC2" in err


def test_unknown_ac_exit_1(run, sample_repo):
    p = sample_repo / TEST_FILE
    p.write_text(p.read_text(encoding="utf-8")
                 + "\n\ndef test_ghost():\n    # SPEC-001-AC9\n    pass\n",
                 encoding="utf-8")
    code, out, err = run("SPEC-001")
    assert code == 1
    assert "AC9" in err


def test_name_tag(run, sample_repo):
    p = sample_repo / TEST_FILE
    p.write_text(p.read_text(encoding="utf-8").replace("SPEC-001-AC1", "nothing")
                 + "\n\ndef test_spec_001_ac1_adds():\n    assert True\n",
                 encoding="utf-8")
    code, out, err = run("SPEC-001")
    assert code == 0, err
    assert "test_calc.py::test_spec_001_ac1_adds" in out


def test_marker_tag(run, sample_repo):
    p = sample_repo / TEST_FILE
    p.write_text(p.read_text(encoding="utf-8").replace("SPEC-001-AC2", "nothing")
                 + '\n\n@pytest.mark.ac("SPEC-001-AC2")\ndef test_zero():\n    assert True\n',
                 encoding="utf-8")
    code, out, err = run("SPEC-001")
    assert code == 0, err
    assert "test_calc.py::test_zero" in out


def test_other_spec_ignored(run, sample_repo):
    p = sample_repo / TEST_FILE
    p.write_text(p.read_text(encoding="utf-8")
                 + "\n\ndef test_other():\n    # SPEC-002-AC1 and SPEC-0010-AC7\n    pass\n",
                 encoding="utf-8")
    code, out, err = run("SPEC-001")
    assert code == 0, err
    assert "test_other" not in out


def test_write_creates_matrix(run, sample_repo):
    code, out, err = run("SPEC-001", "--write")
    assert code == 0, err
    text = (sample_repo / "specs/SPEC-001/traceability.md").read_text(encoding="utf-8")
    assert "SPEC-001 AC1" in text and "SPEC-001 AC2" in text
    assert "ADR-0001" in text


def test_bad_spec_id_exit_2(run):
    assert run("nope")[0] == 2


def test_missing_spec_exit_2(run):
    assert run("SPEC-009")[0] == 2


def test_path_with_spaces(tmp_path, monkeypatch, capsys):
    from conftest import make_sample_repo
    repo = make_sample_repo(tmp_path / "my repo")
    monkeypatch.chdir(repo)
    assert main(["trace", "SPEC-001"]) == 0


C_PATH = "specs/SPEC-001/Appendix-C-Acceptance-Criteria.md"


def _edit_c(repo, fn):
    p = repo / C_PATH
    p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")


def test_zero_acs_exit_1(run, sample_repo):
    _edit_c(sample_repo, lambda t: "\n".join(
        l for l in t.splitlines() if not l.startswith("| `AC")) + "\n")
    code, out, err = run("SPEC-001")
    assert code == 1
    assert "no acceptance criteria" in err


def test_duplicate_ac_exit_1(run, sample_repo):
    _edit_c(sample_repo, lambda t: t + "| `AC1` | `dup` | `Deterministic` | `Y` | `U` | `x` |\n")
    code, out, err = run("SPEC-001")
    assert code == 1
    assert "duplicate" in err and "AC1" in err


def test_ac01_and_ac1_are_duplicates(run, sample_repo):
    _edit_c(sample_repo, lambda t: t + "| `AC01` | `dup` | `Deterministic` | `Y` | `U` | `x` |\n")
    code, out, err = run("SPEC-001")
    assert code == 1
    assert "duplicate" in err and "AC1" in err


def test_ac01_normalised_to_ac1(run, sample_repo):
    _edit_c(sample_repo, lambda t: t.replace("`AC1`", "`AC01`"))
    code, out, err = run("SPEC-001")
    assert code == 0, err
    assert "SPEC-001 AC1" in out
