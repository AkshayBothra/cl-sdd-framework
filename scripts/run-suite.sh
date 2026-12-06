#!/usr/bin/env bash
set -euo pipefail

# Runs one CL-SDD test suite using the command configured in cl-sdd.config.yaml.
# Usage: ./scripts/run-suite.sh fast|integration|e2e
# Skips (exit 0) when the suite's directory holds no test files yet.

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

# Read test_bed.<suite>_command from the config (simple "key: value" line; no YAML parser needed).
CMD=$(sed -n "s/^[[:space:]]*${SUITE}_command:[[:space:]]*[\"']\{0,1\}\([^\"'#]*\)[\"']\{0,1\}.*$/\1/p" cl-sdd.config.yaml | head -1)
CMD="${CMD%"${CMD##*[![:space:]]}"}"
if [ -z "$CMD" ]; then
  echo "::error::test_bed.${SUITE}_command is not set in cl-sdd.config.yaml"
  exit 1
fi

# Run pytest through the interpreter so it works even when pytest's script dir is not on PATH.
if [[ "$CMD" == pytest* ]]; then
  PY=""
  for c in python3 python; do
    if "$c" -c "" >/dev/null 2>&1; then PY="$c"; break; fi   # skips the Windows Store stub
  done
  [ -n "$PY" ] || { echo "::error::No working Python interpreter found"; exit 1; }
  "$PY" -c "import pytest" 2>/dev/null || "$PY" -m pip install --quiet pytest
  CMD="\"$PY\" -m $CMD"
fi

echo "Running $SUITE suite: $CMD"
eval "$CMD"
