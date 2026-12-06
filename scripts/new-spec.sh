#!/usr/bin/env bash
set -euo pipefail

# Scaffolds a complete CL-SDD v1.3 spec folder from docs/templates/
# Usage: ./scripts/new-spec.sh SPEC-001 "Feature Title" --tier "Tier 2" --type "New Feature"

SPEC_ID="${1:-}"
TITLE="${2:-}"
TIER="Tier 2 (Standard)"
WORK_TYPE="New Feature"

if [ -z "$SPEC_ID" ] || [ -z "$TITLE" ]; then
  echo "Usage: $0 SPEC-### "Short Outcome Title" [--tier "Tier 1|Tier 2|Tier 3"] [--type "New Feature|Enhancement|Legacy Characterization|Security Containment or CVE|Defect or Hotfix"]"
  exit 1
fi

shift 2
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tier) TIER="$2"; shift 2 ;;
    --type) WORK_TYPE="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
TARGET_DIR="$ROOT_DIR/specs/$SPEC_ID"

if [ -d "$TARGET_DIR" ]; then
  echo "Error: $TARGET_DIR already exists."
  exit 1
fi

mkdir -p "$TARGET_DIR"
TODAY=$(date +%Y-%m-%d)

for tmpl in "$ROOT_DIR/docs/templates/"*.md; do
  fname=$(basename "$tmpl")
  sed -e "s/{{SPEC_ID}}/$SPEC_ID/g"       -e "s/{{TITLE}}/$TITLE/g"       -e "s/{{DATE}}/$TODAY/g"       -e "s/{{RISK_TIER}}/$TIER/g"       -e "s/{{WORK_TYPE}}/$WORK_TYPE/g"       "$tmpl" > "$TARGET_DIR/$fname"
done

echo "Scaffolded $TARGET_DIR (Risk: $TIER | Type: $WORK_TYPE)"
