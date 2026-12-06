import json
import re
import sys

import pytest

from cl_sdd import mutate as mutate_mod
from cl_sdd.__main__ import main
from cl_sdd.hashing import deliverable_hash
from cl_sdd.mutate import generate_mutants

SRC = '''def f(x, y):
    if x < 3 and not y:
        raise ValueError("bad")
    return x + 1
'''


@pytest.fixture
def repo(sample_repo, monkeypatch):
    cfgp = sample_repo / "cl-sdd.config.toml"
    text = cfgp.read_text(encoding="utf-8")
    text = re.sub(r'(?m)^test_command = .*$',
                  'test_command = "python -m pytest tests/fast -x -q -p no:cacheprovider"', text)
    cfgp.write_text(text, encoding="utf-8")
    # The stock fixture's guard is redundant (a / 0 raises anyway), so no test could ever
    # kill its removal. Make the guard load-bearing: raise ValueError, which tests assert.
    calc = sample_repo / "src/calc.py"
    calc.write_text(calc.read_text("utf-8").replace("ZeroDivisionError", "ValueError"), "utf-8")
    t = sample_repo / "tests/fast/test_calc.py"
    t.write_text(t.read_text("utf-8").replace("ZeroDivisionError", "ValueError"), "utf-8")
    monkeypatch.chdir(sample_repo)
    return sample_repo


def set_cmd(repo, cmd):
    cfgp = repo / "cl-sdd.config.toml"
    text = re.sub(r'(?m)^test_command = .*$',
                  lambda _m: "test_command = '" + cmd + "'", cfgp.read_text(encoding="utf-8"))
    cfgp.write_text(text, encoding="utf-8")


def src_hash(repo):
    return deliverable_hash(repo, ["src"])


def test_generates_each_operator():
    ops = {m.op for m in generate_mutants(SRC)}
    assert ops == {"cmp_flip", "bool_flip", "not_drop", "const_bump", "guard_drop"}


def test_cmp_flip_variants():
    ops = [m.source for m in generate_mutants("a = x <= 1\nb = x == y\n") if m.op == "cmp_flip"]
    assert "a = x < 1\nb = x == y\n" in ops
    assert "a = x <= 1\nb = x != y\n" in ops


def test_mutants_parse():
    muts = generate_mutants(SRC)
    assert muts
    for m in muts:
        compile(m.source, "<m>", "exec")
        assert m.source != SRC


def test_deterministic():
    a = generate_mutants(SRC)
    assert a == generate_mutants(SRC)
    keys = [(m.lineno, m.col, m.op) for m in a]
    assert keys == sorted(keys)


def test_non_ascii_before_site_splices_correctly():
    src = 's = "héllo wörld ✓"; ok = 1 < 2\n'
    muts = generate_mutants(src)
    flips = [m for m in muts if m.op == "cmp_flip"]
    assert [m.source for m in flips] == ['s = "héllo wörld ✓"; ok = 1 <= 2\n']


def test_comments_preserved():
    src = "x = 1  # keep me\n"
    assert generate_mutants(src)[0].source == "x = 2  # keep me\n"


def test_bool_not_bumped():
    assert not [m for m in generate_mutants("x = True\n") if m.op == "const_bump"]


def run_cli(*args):
    return main(["mutate", "SPEC-001", *args])


def test_rate_on_sample_repo(repo, capsys):
    assert run_cli() == 0
    data = json.loads((repo / "specs/SPEC-001/verification/mutation.json").read_text("utf-8"))
    assert data["total"] >= 1 and data["killed"] >= 1
    assert data["rate"] == round(data["killed"] / data["total"], 4)
    assert data["spec_id"] == "SPEC-001"
    assert data["deliverable_hash"] == src_hash(repo)
    assert data["timeouts"] == 0
    assert any(m.op == "guard_drop" for m in generate_mutants((repo / "src/calc.py").read_text("utf-8")))
    assert not [x for x in data["survived"] if x["op"] == "guard_drop"]
    out = capsys.readouterr().out
    assert f"{data['killed']}/{data['total']}" in out
    for s in data["survived"]:
        assert f"{s['file']}:{s['line']}: {s['description']}" in out
        assert set(s) == {"file", "line", "col", "op", "description"}


def test_original_untouched(repo):
    before = src_hash(repo)
    assert run_cli() == 0
    assert src_hash(repo) == before
    assert (repo / "src/calc.py").read_text("utf-8").count("raise ValueError") == 1


def test_max_limits(repo):
    assert run_cli("--max", "2") == 0
    data = json.loads((repo / "specs/SPEC-001/verification/mutation.json").read_text("utf-8"))
    assert data["total"] == 2


def test_baseline_failing_exit_2(repo, capsys):
    set_cmd(repo, f'"{sys.executable}" -c "import sys; sys.exit(1)"')
    assert run_cli() == 2
    assert "baseline test run failed" in capsys.readouterr().err
    assert not (repo / "specs/SPEC-001/verification/mutation.json").exists()


def test_zero_candidates_exit_2(repo, capsys):
    (repo / "src/calc.py").write_text("# nothing\n", encoding="utf-8")
    assert run_cli() == 2
    assert "no mutants" in capsys.readouterr().err
    (repo / "src/calc.py").unlink()
    (repo / "src/notpy.txt").write_text("x", encoding="utf-8")
    assert run_cli() == 2
    assert not (repo / "specs/SPEC-001/verification/mutation.json").exists()


@pytest.mark.parametrize("bad", ["../x.py", "/abs/x.py", "src/../../x.py", "C:x.py", "nope/x.py"])
def test_bad_paths_exit_2(repo, bad):
    assert run_cli("--paths", bad) == 2


def test_paths_override(repo, capsys):
    (repo / "src/other.py").write_text("def g(a):\n    return a > 0\n", encoding="utf-8")
    assert run_cli() == 0  # default selection: src/** = calc.py + other.py
    mj = repo / "specs/SPEC-001/verification/mutation.json"
    default_total = json.loads(mj.read_text("utf-8"))["total"]
    calc_n = len(generate_mutants((repo / "src/calc.py").read_text("utf-8")))
    other_n = len(generate_mutants((repo / "src/other.py").read_text("utf-8")))
    assert default_total == calc_n + other_n and other_n > 0
    mj.unlink()
    assert run_cli("--paths", "src/calc.py") == 0  # strict subset, includes an imported file
    data = json.loads(mj.read_text("utf-8"))
    assert data["total"] == calc_n < default_total
    assert all(m["file"] == "src/calc.py" for m in data["survived"])


def test_timeout_labelled(repo, monkeypatch, capsys):
    # Baseline passes quickly (no marker file); a mutant run sleeps past the timeout.
    probe = repo / "probe.py"
    probe.write_text(
        "import pathlib, time\n"
        "import src.calc  # canary run aborts here, before the marker is written\n"
        "m = pathlib.Path('ran-once')\n"
        "if m.exists():\n    time.sleep(30)\n"
        "m.write_text('x')\n", encoding="utf-8")
    set_cmd(repo, f'"{sys.executable}" probe.py')
    monkeypatch.setattr(mutate_mod, "MUTANT_TIMEOUT_S", 1.5)
    assert run_cli("--max", "1") == 0
    data = json.loads((repo / "specs/SPEC-001/verification/mutation.json").read_text("utf-8"))
    assert data["timeouts"] == 1 and data["killed"] == 1 and data["total"] == 1
    assert "timeout" in capsys.readouterr().out


def test_usage_errors(repo):
    assert main(["mutate"]) == 2
    assert run_cli("--max", "0") == 2
    assert run_cli("--bogus") == 2


def test_exact_file_manifest_matches(repo):
    b = repo / "specs/SPEC-001/Appendix-B-Feature-Spec.md"
    b.write_text(b.read_text("utf-8").replace("`src/**`", "`src/calc.py`"), "utf-8")
    assert run_cli() == 0


def test_canary_fails_when_tests_ignore_source(repo, capsys):
    set_cmd(repo, f'"{sys.executable}" -c "pass"')
    assert run_cli() == 2
    assert "does not exercise" in capsys.readouterr().err
    assert not (repo / "specs/SPEC-001/verification/mutation.json").exists()


def test_pythonpath_into_real_repo_is_rewritten(repo, monkeypatch):
    body = ["import calc", "try:", "    calc.divide(1, 0)", "except ValueError:", "    pass",
            "else:", "    raise SystemExit(1)", ""]
    (repo / "probe2.py").write_text(chr(10).join(body), encoding="utf-8")
    set_cmd(repo, f'"{sys.executable}" probe2.py')
    monkeypatch.setenv("PYTHONPATH", str(repo / "src"))
    assert run_cli() == 0
    data = json.loads((repo / "specs/SPEC-001/verification/mutation.json").read_text("utf-8"))
    assert data["killed"] >= 1
