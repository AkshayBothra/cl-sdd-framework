"""`new-spec`: scaffold a spec folder (or a spike) from docs/templates/."""
from __future__ import annotations

import re
import shutil
import sys
from datetime import date
from pathlib import Path

from .config import CONFIG_NAME

SPIKE_TEMPLATE = "Appendix-P-Spike.md"
TIERS = {"1": "Tier 1 (Regulated / High Blast Radius)",
         "2": "Tier 2 (Standard Business Logic)",
         "3": "Tier 3 (Low Risk / Reversible)"}
TYPES = {"feature": "New Feature", "new feature": "New Feature",
         "enhancement": "Enhancement",
         "legacy": "Legacy Characterization", "legacy characterization": "Legacy Characterization",
         "security": "Security Containment / CVE", "cve": "Security Containment / CVE",
         "security containment / cve": "Security Containment / CVE",
         "security containment or cve": "Security Containment / CVE",
         "defect": "Defect or Hotfix", "hotfix": "Defect or Hotfix",
         "defect or hotfix": "Defect or Hotfix", "defect / hotfix": "Defect or Hotfix",
         "spike": "Spike"}
_SPEC_ID = re.compile(r"(SPEC|SEC-HOTFIX)-[0-9]{3,}")  # same shape as trace.SPEC_ID_RE
_SPIKE_ID = re.compile(r"SPIKE-[0-9]{3,}")

USAGE = """Usage: cl-sdd new-spec SPEC-### "Short Outcome Title" [--tier 1|2|3] [--type TYPE]

  --tier  1 | 2 | 3            (or "Tier 1" etc.)                 default: 2
          (ignored for --type spike)
  --type  feature | enhancement | legacy | security | defect | spike
          (or the full name, e.g. "Legacy Characterization")     default: feature
          spike needs a SPIKE-### id and creates spikes/SPIKE-###/Appendix-P-Spike.md only

Exit codes: 0 ok; 1 bad input (id/tier/type, existing folder, scaffold failure); 2 usage error."""


def _render(template: str, values: dict[str, str]) -> str:
    """Literal placeholder substitution (no regex replacement semantics)."""
    for key, val in values.items():
        template = template.replace("{{" + key + "}}", val)
    return template


def _templates_dir(root: Path) -> Path:
    for cand in (root / "docs" / "templates", Path(__file__).resolve().parents[2] / "docs" / "templates"):
        if cand.is_dir():
            return cand
    raise FileNotFoundError(f"docs/templates not found under {root}")


def _norm_tier(raw: str) -> str | None:
    key = re.sub(r"^tier[ -]*", "", raw.strip().lower())
    return TIERS.get(key)


def cmd_new_spec(argv: list[str]) -> int:
    args = list(argv)
    if len(args) < 2 or not args[0] or not args[1]:
        print(USAGE, file=sys.stderr)
        return 2
    if not (Path.cwd() / CONFIG_NAME).is_file():
        print(f"cl-sdd new-spec: run from the repository root ({CONFIG_NAME} not found)",
              file=sys.stderr)
        return 2
    spec_id, title, rest = args[0], args[1], args[2:]
    tier_in, type_in = "2", "feature"
    while rest:
        if rest[0] in ("--tier", "--type") and len(rest) >= 2:
            if rest[0] == "--tier":
                tier_in = rest[1]
            else:
                type_in = rest[1]
            rest = rest[2:]
        else:
            print(f"Unknown option: {rest[0]}" if rest[0] not in ("--tier", "--type")
                  else f"Missing value for {rest[0]}", file=sys.stderr)
            print(USAGE, file=sys.stderr)
            return 2

    work_type = TYPES.get(type_in.strip().lower())
    if work_type is None:
        print(f"Error: unknown --type: {type_in}", file=sys.stderr)
        return 1
    is_spike = work_type == "Spike"
    if is_spike:
        if not _SPIKE_ID.fullmatch(spec_id):
            print(f"Error: --type spike needs an ID like SPIKE-001 (got: {spec_id})", file=sys.stderr)
            return 1
    elif _SPIKE_ID.fullmatch(spec_id):
        print(f"Error: a SPIKE- id needs --type spike (got: {spec_id})", file=sys.stderr)
        return 1
    elif not _SPEC_ID.fullmatch(spec_id):
        print(f"Error: spec ID must look like SPEC-001 or SEC-HOTFIX-001 (got: {spec_id})",
              file=sys.stderr)
        return 1
    tier = _norm_tier(tier_in)
    if tier is None and not is_spike:
        print(f"Error: --tier must be 1, 2 or 3 (got: {tier_in})", file=sys.stderr)
        return 1

    root = Path.cwd()
    target = root / ("spikes" if is_spike else "specs") / spec_id
    if target.exists():
        print(f"Error: {target} already exists.", file=sys.stderr)
        return 1
    try:
        tdir = _templates_dir(root)
        if is_spike:
            sources = [tdir / SPIKE_TEMPLATE]
        else:
            sources = [p for p in sorted(tdir.glob("*.md")) if p.name != SPIKE_TEMPLATE]
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    values = {"SPEC_ID": spec_id, "TITLE": title, "DATE": date.today().isoformat(),
              "RISK_TIER": tier or "", "WORK_TYPE": work_type}
    try:
        target.mkdir(parents=True)
        for src in sources:
            text = _render(src.read_text(encoding="utf-8"), values)
            with open(target / src.name, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
    except BaseException as exc:  # roll back: no partial spec left behind
        shutil.rmtree(target, ignore_errors=True)
        if not isinstance(exc, Exception):
            raise
        print(f"Scaffold failed ({exc}); removed {target}", file=sys.stderr)
        return 1
    if is_spike:
        print(f"Scaffolded {target} (Type: Spike)")
    else:
        print(f"Scaffolded {target} (Risk: {tier} | Type: {work_type})")
    return 0
