"""Build the blind verifier's workspace: an allowlist copy plus a hashed manifest."""
from __future__ import annotations

import fnmatch
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

from .config import Config
from .hashing import deliverable_hash, file_sha256, iter_files
from .spec import APPENDIX_B, Spec, _fields, _read

_FORBIDDEN_NAMES = ("*.log", "notes*")
_NONE_VALUES = {"", "none", "n/a", "na", "-", "tbd"}


@dataclass(frozen=True)
class Manifest:
    files: dict[str, str]  # posix relpath -> sha256
    deliverable_hash: str
    black_box: bool


def _forbidden(rel: str) -> bool:
    parts = rel.split("/")
    return ".git" in parts or any(
        fnmatch.fnmatch(parts[-1].lower(), pat) for pat in _FORBIDDEN_NAMES)


def _contract_paths(spec: Spec) -> list[str]:
    value = _fields(_read(spec.dir / APPENDIX_B)).get("Interface Contracts", "")
    out = []
    for item in re.split(r"[,;\n]", value.replace("`", "")):
        item = item.strip()
        if item.lower() not in _NONE_VALUES:
            out.append(item)
    return out


def _allowed_sources(cfg: Config, spec: Spec, black_box: bool) -> list[str]:
    root = cfg.root.resolve()
    rels: list[str] = []
    spec_rel = f"specs/{spec.id}"
    for letter in "BCD":
        rels += [f"{spec_rel}/{p.name}"
                 for p in sorted((root / spec_rel).glob(f"Appendix-{letter}*.md"))]
    for item in _contract_paths(spec):
        target = (root / item).resolve()
        if target.is_file() and target.is_relative_to(root):
            rels.append(target.relative_to(root).as_posix())
    for adr in spec.adrs:
        num = adr.split("-", 1)[1]
        rels += [f"docs/adr/{p.name}"
                 for p in sorted((root / "docs/adr").glob(f"{num}-*.md"))]
    if not black_box:
        rels += iter_files(root, [*cfg.deliverable, "tests"])
    return sorted({r for r in rels if not _forbidden(r)})


def build_workspace(cfg: Config, spec: Spec, dest: Path, black_box: bool) -> Manifest:
    """Copy only the allowlist into `dest`. The deliverable hash is always computed
    from the real repo, so black-box and white-box runs bind to the same code."""
    root, dest = cfg.root.resolve(), Path(dest)
    files: dict[str, str] = {}
    for rel in _allowed_sources(cfg, spec, black_box):
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, out)
        files[rel] = file_sha256(out)
    return Manifest(files=files,
                    deliverable_hash=deliverable_hash(root, cfg.deliverable),
                    black_box=black_box)
