"""Shared fixtures. Later tasks reuse and extend `sample_repo`."""
import shutil
import sys
from pathlib import Path

import pytest

TOOLS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

APPENDIX_A = """# Appendix A — Spec Intake / Backlog Entry (SPEC-001)

| Field | Value |
| :--- | :--- |
| **Intake ID \\*** | `INT-001` |
| **Date raised \\*** | `2026-01-05` |
| **Raised by \\*** | `Product — support signal` |
| **Problem / need \\*** | `Users need a calculator with safe division` |
| **Who is affected \\*** | `All calculator users` |
| **Value if solved \\*** | `Fewer support tickets` |
| **Risk if not solved** | `Crashes on divide by zero` |
| **Risk of doing it** | `Low` |
| **Size class \\*** | `S` |
| **Risk Tier \\*** | `Tier 2 (Standard Business Logic)` |
| **Work Classification \\*** | `New Feature` |
| **Priority score / rank \\*** | `1 of 1` |
| **Decision \\*** | `Accept for spec` |
| **Decided by / date \\*** | `Product Owner — 2026-01-06` |
| **Linked spec** | `SPEC-001` |
"""

APPENDIX_B = """# Appendix B — Feature Spec: SPEC-001 — Calculator

| Field | Value |
| :--- | :--- |
| **Spec ID / title \\*** | `SPEC-001 — Calculator` |
| **Status \\*** | `Approved` |
| **Version \\*** | `1.0` |
| **Intake ID \\*** | `INT-001` |
| **Author / product owner \\*** | `Author: Agent; Product owner: Pat` |
| **Problem and goal \\*** | `Provide add and divide with a safe divide-by-zero failure` |
| **Users / actors \\*** | `Calculator users` |
| **Scope \\*** | `add, divide` |
| **Non-scope \\*** | `Everything else` |
| **User flow \\*** | `1. Call add/divide -> error on zero divisor` |
| **Functional requirements \\*** | `FR1: add; FR2: divide` |
| **Acceptance criteria \\*** | `AC1, AC2 (See Appendix C)` |
| **Edge and negative cases \\*** | `Divide by zero` |
| **Risk Tier** | `Tier 2 (Standard Business Logic)` |
| **Feature area** | `calc` |
| **ADRs touched \\*** | `ADR-0001` |
| **Interface Contracts** | `None` |
| **Context Manifest & Token Budget \\*** | `` `src/**` | Max 50k tokens `` |
| **Test plan \\*** | `TP-SPEC-001` |
| **Amendment history \\*** | `1.0 — 2026-01-06 — Initial draft` |
"""

APPENDIX_C = """# Appendix C — Acceptance Criteria Checklist (SPEC-001)

## C.2 Per-Criterion Record

| Criterion ID \\* | Criterion Statement (Given / When / Then) \\* | Criterion Type \\* | Testable? (Y/N) \\* | Test(s) Covering It \\* | Verified Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AC1` | `Given two numbers, When add is called, Then their sum is returned` | `Deterministic` | `Y` | `UNIT-01` | `[Pending Gate 3]` |
| `AC2` | `Given a zero divisor, When divide is called, Then ZeroDivisionError is raised` | `Deterministic` | `Y` | `UNIT-02` | `[Pending Gate 3]` |
"""

APPENDIX_D = """# Appendix D — Test Plan: TP-SPEC-001

| Field | Value |
| :--- | :--- |
| **Test plan ID / spec \\*** | `TP-SPEC-001` (links to `SPEC-001`) |
| **Feature area \\*** | `calc` |
| **Criteria covered \\*** | `AC1–AC2` |
| **Unit tests \\*** | `UNIT-01 — add — AC1; UNIT-02 — divide by zero — AC2` |
| **Integration tests \\*** | `None` |
| **E2E tests \\*** | `None` |
| **Edge cases \\*** | `Divide by zero — AC2` |
| **Negative cases \\*** | `Zero divisor — AC2` |
| **Test data \\*** | `None` |
| **Environments / suites \\*** | `Unit -> fast suite` |
| **Entry into the bed \\*** | `2026-01-07 — tests/fast/test_calc.py` |
"""

CALC_PY = '''"""Tiny calculator used as a fixture."""


def add(a, b):
    return a + b


def divide(a, b):
    if b == 0:
        raise ZeroDivisionError("divisor must not be zero")
    return a / b
'''

TEST_CALC_PY = '''import pytest

from src.calc import add, divide


def test_add():
    """SPEC-001-AC1: add returns the sum."""
    assert add(2, 3) == 5


def test_divide_by_zero():
    # SPEC-001-AC2: zero divisor raises
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)
'''

ADR = """# ADR-0001: Example decision

Status: Accepted
"""


def make_sample_repo(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO_ROOT / "cl-sdd.config.toml", root / "cl-sdd.config.toml")
    files = {
        "src/calc.py": CALC_PY,
        "tests/fast/test_calc.py": TEST_CALC_PY,
        "docs/adr/0001-x.md": ADR,
        "specs/SPEC-001/Appendix-A-Intake.md": APPENDIX_A,
        "specs/SPEC-001/Appendix-B-Feature-Spec.md": APPENDIX_B,
        "specs/SPEC-001/Appendix-C-Acceptance-Criteria.md": APPENDIX_C,
        "specs/SPEC-001/Appendix-D-Test-Plan.md": APPENDIX_D,
    }
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    return root


@pytest.fixture
def sample_repo(tmp_path) -> Path:
    return make_sample_repo(tmp_path / "repo")
