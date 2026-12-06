"""Line-ending-normalised content hashing, so Windows and Linux checkouts agree."""
from __future__ import annotations

import hashlib
from pathlib import Path

_SKIP_DIRS = {"__pycache__", ".pytest_cache"}
_SKIP_SUFFIXES = (".pyc",)


def file_sha256(path: Path) -> str:
    """sha256 of a file. Text (UTF-8, no NUL) has CRLF folded to LF; binary is raw."""
    data = Path(path).read_bytes()
    if b"\0" not in data:
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            pass
        else:
            data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def is_ignored(rel_parts: tuple[str, ...]) -> bool:
    return (any(p in _SKIP_DIRS for p in rel_parts[:-1])
            or rel_parts[-1] in _SKIP_DIRS
            or rel_parts[-1].endswith(_SKIP_SUFFIXES))


def iter_files(root: Path, paths: list[str]) -> list[str]:
    """Sorted posix relpaths (relative to root) of every file under `paths`,
    minus caches. A path may name a file or a directory; missing ones yield nothing."""
    root = Path(root)
    found: set[str] = set()
    for rel in paths:
        base = root / rel
        if base.is_file():
            candidates = [base]
        elif base.is_dir():
            candidates = [p for p in base.rglob("*") if p.is_file()]
        else:
            continue
        for p in candidates:
            parts = p.relative_to(root).parts
            if not is_ignored(parts):
                found.add("/".join(parts))
    return sorted(found)


def deliverable_hash(root: Path, paths: list[str]) -> str:
    """sha256 over sorted '<posix relpath>\0<file_sha256>\n' lines."""
    h = hashlib.sha256()
    for rel in iter_files(root, paths):
        h.update(f"{rel}\0{file_sha256(Path(root) / rel)}\n".encode("utf-8"))
    return h.hexdigest()
