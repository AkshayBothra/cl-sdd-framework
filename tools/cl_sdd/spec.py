"""Parse a spec folder (Appendix A/B/C Markdown tables) into a Spec."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

APPENDIX_A = "Appendix-A-Intake.md"
APPENDIX_B = "Appendix-B-Feature-Spec.md"
APPENDIX_C = "Appendix-C-Acceptance-Criteria.md"

_AC_RE = re.compile(r"^AC\d+$")
_ADR_RE = re.compile(r"ADR-\d+")


class SpecError(Exception):
    """Raised when a spec folder is missing, incomplete or inconsistent."""


class SpecContentError(SpecError):
    """The spec exists but its content is defective (zero or duplicate ACs)."""


@dataclass(frozen=True)
class Spec:
    id: str
    dir: Path
    acs: list[str]
    tier: str
    work_type: str
    area: str | None
    adrs: list[str]
    manifest_globs: list[str]


def _read(path: Path) -> str:
    if not path.is_file():
        raise SpecError(f"{path.name} not found in {path.parent}")
    return path.read_text(encoding="utf-8")


def _clean_name(cell: str) -> str:
    return cell.replace("\\*", "").replace("*", "").strip().strip("`").strip()


def _fields(text: str) -> dict[str, str]:
    """Two-column field tables: name cell, then everything up to the closing pipe.

    The value is kept raw (it may itself contain a pipe, e.g. the manifest).
    """
    out: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        body = line[1:-1]
        name, sep, value = body.partition("|")
        if not sep:
            continue
        name = _clean_name(name)
        if name and name not in out:
            out[name] = value.strip()
    return out


def _plain(value: str) -> str:
    return value.strip().strip("`").strip()


def _globs(value: str) -> list[str]:
    head = value.split("|")[0]
    parts = [p.strip() for p in head.replace("`", "").split(",")]
    return [p for p in parts if p]


def _acs(text: str, spec_id: str) -> list[str]:
    acs: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        first = _plain(line[1:].split("|")[0])
        if _AC_RE.match(first):
            ac = f"AC{int(first[2:])}"
            if ac in acs:
                raise SpecContentError(
                    f"{spec_id}: duplicate acceptance criterion {ac} (row {first})")
            acs.append(ac)
    if not acs:
        raise SpecContentError(f"{spec_id}: no acceptance criteria found in {APPENDIX_C}")
    return acs


def load_spec(root: Path, spec_id: str) -> Spec:
    spec_dir = Path(root) / "specs" / spec_id
    if not spec_dir.is_dir():
        raise SpecError(f"{spec_id}: spec directory not found at {spec_dir}")
    a = _fields(_read(spec_dir / APPENDIX_A))
    b = _fields(_read(spec_dir / APPENDIX_B))
    acs = _acs(_read(spec_dir / APPENDIX_C), spec_id)
    area = _plain(b.get("Feature area", ""))
    return Spec(
        id=spec_id,
        dir=spec_dir,
        acs=acs,
        tier=_plain(b.get("Risk Tier", "")) or _plain(a.get("Risk Tier", "")),
        work_type=_plain(a.get("Work Classification", "")),
        area=area or None,
        adrs=list(dict.fromkeys(_ADR_RE.findall(b.get("ADRs touched", "")))),
        manifest_globs=_globs(b.get("Context Manifest & Token Budget", "")),
    )
