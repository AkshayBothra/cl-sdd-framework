#!/usr/bin/env bash
set -euo pipefail

# Runs one CL-SDD test tier using the command configured in cl-sdd.config.yaml.
# Usage: ./scripts/run-tier.sh tier1|tier2|tier3
# Skips (exit 0) when the tier's directory holds no test files yet.

TIER="${1:-}"
case "$TIER" in
  tier1) DIR="tests/tier1-fast" ;;
  tier2) DIR="tests/tier2-integration" ;;
  tier3) DIR="tests/tier3-e2e" ;;
  *) echo "Usage: $0 tier1|tier2|tier3"; exit 1 ;;
esac

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -d "$DIR" ] || [ -z "$(find "$DIR" -type f ! -name '.gitkeep' -print -quit)" ]; then
  echo "No tests in $DIR yet — skipping $TIER."
  exit 0
fi

# Read test_bed.<tier>_command from the config (simple "key: value" line; no YAML parser needed).
CMD=$(sed -n "s/^[[:space:]]*${TIER}_command:[[:space:]]*[\"']\{0,1\}\([^\"'#]*\)[\"']\{0,1\}.*$/\1/p" cl-sdd.config.yaml | head -1)
CMD="${CMD%"${CMD##*[![:space:]]}"}"
if [ -z "$CMD" ]; then
  echo "::error::test_bed.${TIER}_command is not set in cl-sdd.config.yaml"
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

echo "Running $TIER: $CMD"
eval "$CMD"
