#!/usr/bin/env bash
set -euo pipefail

# Scaffolds a complete CL-SDD v1.3 spec folder from docs/templates/
# Usage: ./scripts/new-spec.sh SPEC-001 "Feature Title" [--tier 1|2|3] [--type feature|enhancement|legacy|security|defect]

usage() {
  cat <<'EOF'
Usage: ./scripts/new-spec.sh SPEC-### "Short Outcome Title" [--tier 1|2|3] [--type TYPE]

  --tier  1 | 2 | 3            (or "Tier 1" etc.)                 default: 2
  --type  feature | enhancement | legacy | security | defect
          (or the full name, e.g. "Legacy Characterization")     default: feature
EOF
  exit 1
}

SPEC_ID="${1:-}"
TITLE="${2:-}"
TIER_IN="2"
TYPE_IN="feature"

if [ -z "$SPEC_ID" ] || [ -z "$TITLE" ]; then usage; fi
if ! [[ "$SPEC_ID" =~ ^(SPEC|SEC-HOTFIX)-[0-9]+$ ]]; then
  echo "Error: spec ID must look like SPEC-001 or SEC-HOTFIX-001 (got: $SPEC_ID)"
  exit 1
fi

shift 2
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tier) [ $# -ge 2 ] || usage; TIER_IN="$2"; shift 2 ;;
    --type) [ $# -ge 2 ] || usage; TYPE_IN="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; usage ;;
  esac
done

case "$(echo "$TIER_IN" | tr '[:upper:]' '[:lower:]' | sed 's/^tier[ -]*//')" in
  1) TIER="Tier 1 (Regulated / High Blast Radius)" ;;
  2) TIER="Tier 2 (Standard Business Logic)" ;;
  3) TIER="Tier 3 (Low Risk / Reversible)" ;;
  *) echo "Error: --tier must be 1, 2 or 3 (got: $TIER_IN)"; exit 1 ;;
esac

case "$(echo "$TYPE_IN" | tr '[:upper:]' '[:lower:]')" in
  feature|"new feature")                                WORK_TYPE="New Feature" ;;
  enhancement)                                          WORK_TYPE="Enhancement" ;;
  legacy|"legacy characterization")                     WORK_TYPE="Legacy Characterization" ;;
  security|cve|"security containment / cve"|"security containment or cve") WORK_TYPE="Security Containment / CVE" ;;
  defect|hotfix|"defect or hotfix"|"defect / hotfix")   WORK_TYPE="Defect or Hotfix" ;;
  *) echo "Error: unknown --type: $TYPE_IN"; usage ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
TARGET_DIR="$ROOT_DIR/specs/$SPEC_ID"

if [ -d "$TARGET_DIR" ]; then
  echo "Error: $TARGET_DIR already exists."
  exit 1
fi

# Escape a value for use as a sed replacement (handles / & \ and |).
sed_escape() { printf '%s' "$1" | sed -e 's/[\/&|\\]/\\&/g'; }

mkdir -p "$TARGET_DIR"
# Remove the half-built folder if anything below fails.
trap 'rm -rf "$TARGET_DIR"; echo "Scaffold failed; removed $TARGET_DIR" >&2' ERR

TODAY=$(date +%Y-%m-%d)
E_ID=$(sed_escape "$SPEC_ID"); E_TITLE=$(sed_escape "$TITLE")
E_TIER=$(sed_escape "$TIER"); E_TYPE=$(sed_escape "$WORK_TYPE")

for tmpl in "$ROOT_DIR/docs/templates/"*.md; do
  fname=$(basename "$tmpl")
  sed -e "s/{{SPEC_ID}}/$E_ID/g" \
      -e "s/{{TITLE}}/$E_TITLE/g" \
      -e "s/{{DATE}}/$TODAY/g" \
      -e "s/{{RISK_TIER}}/$E_TIER/g" \
      -e "s/{{WORK_TYPE}}/$E_TYPE/g" \
      "$tmpl" > "$TARGET_DIR/$fname"
done

trap - ERR
echo "Scaffolded $TARGET_DIR (Risk: $TIER | Type: $WORK_TYPE)"
