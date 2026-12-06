#!/usr/bin/env bash
set -euo pipefail

# Runs one CL-SDD test suite using the command configured in cl-sdd.config.toml.
# Usage: ./scripts/run-suite.sh fast|integration|e2e
# Skips (exit 0) when the suite's directory holds no test files yet.
# Exit 5 from the suite command (pytest: no tests collected) is a notice and exits 0.

SUITE="${1:-}"
case "$SUITE" in
  fast|integration|e2e) DIR="tests/$SUITE" ;;
  *) echo "Usage: $0 fast|integration|e2e"; exit 1 ;;
esac

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -d "$DIR" ] || [ -z "$(find "$DIR" -type f ! -name '.gitkeep' -print -quit)" ]; then
  echo "No tests in $DIR yet — skipping the $SUITE suite."
  exit 0
fi

# Find a working Python (skips the Windows Store stub).
PY=""
for c in python3 python; do
  if "$c" -c "" >/dev/null 2>&1; then PY="$c"; break; fi
done
[ -n "$PY" ] || { echo "::error::No working Python interpreter found"; exit 1; }

# Read test_bed.<suite>_command from cl-sdd.config.toml.
CMD=$("$PY" -c 'import tomllib,sys;print(tomllib.load(open(sys.argv[1],"rb"))["test_bed"][sys.argv[2]+"_command"])' cl-sdd.config.toml "$SUITE" 2>/dev/null || true)
if [ -z "$CMD" ]; then
  echo "::error::test_bed.${SUITE}_command is not set in cl-sdd.config.toml"
  exit 1
fi

# Run pytest through the interpreter so it works even when pytest's script dir is not on PATH.
if [[ "$CMD" == pytest* ]]; then
  "$PY" -c "import pytest" 2>/dev/null || "$PY" -m pip install --quiet pytest
  CMD="\"$PY\" -m $CMD"
fi

echo "Running $SUITE suite: $CMD"
# Exit 5 is pytest's "no tests collected": reported, neither a pass nor a failure (as in
# `cl-sdd verify`). A runner that uses exit 5 for real failures would be misread here.
# errexit stays on inside the subshell (not in an || context), so `a; b` stops at a failing a.
set +e
( set -e; eval "$CMD" )
RC=$?
set -e
if [ "$RC" -eq 5 ]; then
  echo "::notice::$SUITE suite: no tests collected (exit 5) — not a pass."
  exit 0
fi
exit "$RC"
