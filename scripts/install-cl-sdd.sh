#!/usr/bin/env bash
set -euo pipefail

# CL-SDD v1.3 Drop-In Installer for Existing Repositories
# Usage: ./scripts/install-cl-sdd.sh /path/to/target-repo

TARGET_REPO="${1:-}"
if [ -z "$TARGET_REPO" ] || [ ! -d "$TARGET_REPO" ]; then
  echo "Usage: $0 /path/to/existing-git-repo"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_ROOT="$(dirname "$SCRIPT_DIR")"

echo "Installing CL-SDD v1.3 into: $TARGET_REPO"

mkdir -p "$TARGET_REPO/.claude/commands"          "$TARGET_REPO/.cursor/rules"          "$TARGET_REPO/.github/workflows"          "$TARGET_REPO/docs/framework"          "$TARGET_REPO/docs/adr"          "$TARGET_REPO/docs/templates"          "$TARGET_REPO/scripts"          "$TARGET_REPO/specs"          "$TARGET_REPO/tests/tier1-fast"          "$TARGET_REPO/tests/tier2-integration"          "$TARGET_REPO/tests/tier3-e2e"

cp -n "$SOURCE_ROOT/CLAUDE.md" "$TARGET_REPO/CLAUDE.md" || true
cp -n "$SOURCE_ROOT/AGENTS.md" "$TARGET_REPO/AGENTS.md" || true
cp -n "$SOURCE_ROOT/cl-sdd.config.yaml" "$TARGET_REPO/cl-sdd.config.yaml" || true
cp -n "$SOURCE_ROOT/CODEOWNERS" "$TARGET_REPO/CODEOWNERS" || true
cp -rn "$SOURCE_ROOT/.claude/commands/"* "$TARGET_REPO/.claude/commands/"
cp -rn "$SOURCE_ROOT/.cursor/rules/"* "$TARGET_REPO/.cursor/rules/"
cp -n "$SOURCE_ROOT/.github/workflows/cl-sdd-gates.yml" "$TARGET_REPO/.github/workflows/cl-sdd-gates.yml" || true
cp -rn "$SOURCE_ROOT/docs/templates/"* "$TARGET_REPO/docs/templates/"
cp -n "$SOURCE_ROOT/docs/adr/0001-adopt-cl-sdd-v1.3.md" "$TARGET_REPO/docs/adr/" || true
cp -n "$SOURCE_ROOT/scripts/new-spec.sh" "$TARGET_REPO/scripts/new-spec.sh" || true
chmod +x "$TARGET_REPO/scripts/new-spec.sh"

if [ -f "$SOURCE_ROOT/docs/framework/closed-loop-spec-driven-development-framework-v1.3.docx" ]; then
  cp -n "$SOURCE_ROOT/docs/framework/closed-loop-spec-driven-development-framework-v1.3.docx" "$TARGET_REPO/docs/framework/" || true
fi

echo "Done! Next steps in $TARGET_REPO:"
echo "  1. Review cl-sdd.config.yaml and customize test commands & risk defaults."
echo "  2. Run ./scripts/new-spec.sh SPEC-001 "My First Feature" --tier 2 --type feature"
echo "  3. Commit the CL-SDD governance scaffold."
