import pytest

from cl_sdd.spec import SpecError, load_spec

C_PATH = "specs/SPEC-001/Appendix-C-Acceptance-Criteria.md"


def test_parses_acs(sample_repo):
    spec = load_spec(sample_repo, "SPEC-001")
    assert spec.acs == ["AC1", "AC2"]
    assert spec.id == "SPEC-001"
    assert spec.dir == sample_repo / "specs" / "SPEC-001"


def test_parses_fields(sample_repo):
    spec = load_spec(sample_repo, "SPEC-001")
    assert spec.tier == "Tier 2 (Standard Business Logic)"
    assert spec.work_type == "New Feature"
    assert spec.area == "calc"
    assert spec.adrs == ["ADR-0001"]
    assert spec.manifest_globs == ["src/**"]


def test_duplicate_ac_raises(sample_repo):
    p = sample_repo / C_PATH
    p.write_text(p.read_text(encoding="utf-8")
                 + "| `AC1` | `dup` | `Deterministic` | `Y` | `UNIT-03` | `x` |\n",
                 encoding="utf-8")
    with pytest.raises(SpecError, match="AC1"):
        load_spec(sample_repo, "SPEC-001")


def test_zero_acs_raises(sample_repo):
    p = sample_repo / C_PATH
    lines = [l for l in p.read_text(encoding="utf-8").splitlines()
             if not l.startswith("| `AC")]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(SpecError, match="no acceptance criteria"):
        load_spec(sample_repo, "SPEC-001")


def test_missing_spec_dir_raises(sample_repo):
    with pytest.raises(SpecError, match="SPEC-009"):
        load_spec(sample_repo, "SPEC-009")


def test_missing_area_is_none(sample_repo):
    p = sample_repo / "specs/SPEC-001/Appendix-B-Feature-Spec.md"
    p.write_text("\n".join(l for l in p.read_text(encoding="utf-8").splitlines()
                           if "Feature area" not in l) + "\n", encoding="utf-8")
    assert load_spec(sample_repo, "SPEC-001").area is None
