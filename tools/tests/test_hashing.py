import os

import pytest

from cl_sdd.hashing import deliverable_hash, file_sha256


def test_crlf_equals_lf(tmp_path):
    a, b = tmp_path / "a.py", tmp_path / "b.py"
    a.write_bytes(b"x = 1\r\ny = 2\r\n")
    b.write_bytes(b"x = 1\ny = 2\n")
    assert file_sha256(a) == file_sha256(b)


def test_binary_not_normalized(tmp_path):
    a, b = tmp_path / "a.bin", tmp_path / "b.bin"
    a.write_bytes(b"ab\r\n\0cd")
    b.write_bytes(b"ab\n\0cd")
    assert file_sha256(a) != file_sha256(b)


def test_crlf_tree_hash_equals_lf_tree_hash(tmp_path):
    for name, nl in (("crlf", b"\r\n"), ("lf", b"\n")):
        d = tmp_path / name / "src"
        d.mkdir(parents=True)
        (d / "m.py").write_bytes(b"a = 1" + nl + b"b = 2" + nl)
    assert (deliverable_hash(tmp_path / "crlf", ["src"])
            == deliverable_hash(tmp_path / "lf", ["src"]))


def test_hash_ignores_pycache(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "m.py").write_text("a = 1\n", encoding="utf-8")
    before = deliverable_hash(tmp_path, ["src"])
    (src / "__pycache__").mkdir()
    (src / "__pycache__" / "m.cpython-312.pyc").write_bytes(b"\0junk")
    (src / "stray.pyc").write_bytes(b"\0")
    (src / ".pytest_cache").mkdir()
    (src / ".pytest_cache" / "v").write_text("x", encoding="utf-8")
    assert deliverable_hash(tmp_path, ["src"]) == before


def test_hash_changes_on_edit(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    f = src / "m.py"
    f.write_text("a = 1\n", encoding="utf-8")
    before = deliverable_hash(tmp_path, ["src"])
    f.write_text("a = 2\n", encoding="utf-8")
    assert deliverable_hash(tmp_path, ["src"]) != before


def test_hash_changes_on_rename(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "m.py").write_text("a = 1\n", encoding="utf-8")
    before = deliverable_hash(tmp_path, ["src"])
    (src / "m.py").rename(src / "n.py")
    assert deliverable_hash(tmp_path, ["src"]) != before


def test_path_with_spaces(tmp_path):
    root = tmp_path / "dir with space"
    (root / "my src").mkdir(parents=True)
    (root / "my src" / "a b.py").write_text("a = 1\n", encoding="utf-8")
    h = deliverable_hash(root, ["my src"])
    assert len(h) == 64
    (root / "my src" / "a b.py").write_text("a = 2\n", encoding="utf-8")
    assert deliverable_hash(root, ["my src"]) != h


def test_missing_deliverable_path_raises(tmp_path):
    (tmp_path / "src").mkdir()
    with pytest.raises(FileNotFoundError, match="srcc"):
        deliverable_hash(tmp_path, ["srcc"])


def test_log_files_do_not_change_hash(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "m.py").write_text("a = 1\n", encoding="utf-8")
    before = deliverable_hash(tmp_path, ["src"])
    (src / "run.log").write_text("noise", encoding="utf-8")
    assert deliverable_hash(tmp_path, ["src"]) == before


def test_symlink_not_hashed(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "m.py").write_text("a = 1\n", encoding="utf-8")
    before = deliverable_hash(tmp_path, ["src"])
    (tmp_path / "secret.txt").write_text("s", encoding="utf-8")
    try:
        os.symlink(tmp_path / "secret.txt", src / "link.txt")
    except (OSError, NotImplementedError):
        pytest.skip("symlinks unavailable")
    assert deliverable_hash(tmp_path, ["src"]) == before
