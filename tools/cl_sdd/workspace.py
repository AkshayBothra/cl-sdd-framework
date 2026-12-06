"""Build the blind verifier's workspace: an allowlist copy plus a hashed manifest."""
from __future__ import annotations

import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

from .config import Config
from .hashing import deliverable_hash, file_sha256, iter_files
from .spec import APPENDIX_B, Spec, _fields, _read

_NONE_VALUES = {"", "none", "n/a", "na", "-", "tbd"}


class WorkspaceError(Exception):
    """Required workspace input is missing, or the destination is unusable."""


@dataclass(frozen=True)
class Manifest:
    files: dict[str, str]  # posix relpath -> sha256
    deliverable_hash: str
    black_box: bool


def _forbidden(rel: str) -> bool:
    parts = rel.split("/")
    return ".git" in parts or parts[-1].lower().endswith(".log")


def _has_symlink(root: Path, rel: str) -> bool:
    cur = root
    for part in rel.split("/"):
        cur = cur / part
        if cur.is_symlink():
            return True
    return False


def _contract_paths(spec: Spec) -> list[str]:
    value = _fields(_read(spec.dir / APPENDIX_B)).get("Interface Contracts", "")
    out = []
    for item in re.split(r"[,;\n]", value.replace("`", "")):
        item = item.strip()
        if item.lower() not in _NONE_VALUES:
            out.append(item)
    return out


def _contract_rel(cfg: Config, root: Path, item: str) -> str | None:
    """Normalised posix relpath for a contract, or None if it is not allowed.
    A contract may not be absolute or drive/UNC-qualified, escape the repo, or smuggle
    in source, tests, any spec folder or .git (case-insensitively)."""
    for flavour in (PureWindowsPath, PurePosixPath):
        pure = flavour(item)
        if pure.drive or pure.root or pure.is_absolute():
            return None
    rel = os.path.normpath(item).replace("\\", "/")
    if rel == ".." or rel.startswith("../") or rel == ".":
        return None
    parts = [p.casefold() for p in rel.split("/")]
    if parts[0] in ("specs", "tests", ".git"):
        return None
    for d in cfg.deliverable:
        dparts = [p.casefold() for p in os.path.normpath(d).replace("\\", "/").split("/")]
        if parts[:len(dparts)] == dparts:
            return None
    # Resolve the parent only, so a final symlink is left for _has_symlink.
    target = (root / rel).parent.resolve() / _name(rel)
    if not target.is_relative_to(root):
        return None
    return rel


def _name(rel: str) -> str:
    return rel.rsplit("/", 1)[-1]


def _allowed_sources(cfg: Config, spec: Spec, black_box: bool) -> list[str]:
    root = cfg.root.resolve()
    rels: list[str] = []
    spec_rel = f"specs/{spec.id}"
    for letter in "BCD":
        found = [p for p in sorted((root / spec_rel).glob(f"Appendix-{letter}*.md"))
                 if p.is_file() and not p.is_symlink()]
        if not found:
            raise WorkspaceError(f"{spec.id}: Appendix-{letter}*.md not found in {root / spec_rel}")
        rels += [f"{spec_rel}/{p.name}" for p in found]
    for item in _contract_paths(spec):
        rel = _contract_rel(cfg, root, item)
        if rel and (root / rel).is_file():
            rels.append(rel)
    for adr in spec.adrs:
        num = adr.split("-", 1)[1]
        found = [p for p in sorted((root / "docs/adr").glob(f"{num}-*.md"))
                 if p.is_file() and not p.is_symlink()]
        if not found:
            raise WorkspaceError(f"{spec.id}: {adr} has no docs/adr/{num}-*.md")
        rels += [f"docs/adr/{p.name}" for p in found]
    if not black_box:
        extra = ["tests"] if (root / "tests").is_dir() else []
        rels += iter_files(root, [*cfg.deliverable, *extra])
    return sorted({r for r in rels
                   if not _forbidden(r) and not _has_symlink(root, r)})


def build_workspace(cfg: Config, spec: Spec, dest: Path, black_box: bool) -> Manifest:
    """Copy only the allowlist into an empty `dest`. The deliverable hash is always
    computed from the real repo, so black-box and white-box runs bind to the same code."""
    root, dest = cfg.root.resolve(), Path(dest)
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise WorkspaceError(f"workspace destination must be empty: {dest}")
    sources = _allowed_sources(cfg, spec, black_box)
    dhash = deliverable_hash(root, cfg.deliverable)
    files: dict[str, str] = {}
    for rel in sources:
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, out)
        files[rel] = file_sha256(out)
    return Manifest(files=files, deliverable_hash=dhash, black_box=black_box)
