#!/usr/bin/env bash
set -euo pipefail

# CL-SDD v1.4 Drop-In Installer for Existing Repositories
# Usage: ./scripts/install-cl-sdd.sh /path/to/target-repo
# Never overwrites a file that already exists in the target.

TARGET_REPO="${1:-}"
if [ -z "$TARGET_REPO" ] || [ ! -d "$TARGET_REPO" ]; then
  echo "Usage: $0 /path/to/existing-git-repo"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_ROOT="$(dirname "$SCRIPT_DIR")"
TARGET_REPO="$(cd "$TARGET_REPO" && pwd)"

if [ "$TARGET_REPO" = "$SOURCE_ROOT" ]; then
  echo "Error: target is the CL-SDD source repository itself."
  exit 1
fi

echo "Installing CL-SDD v1.4 into: $TARGET_REPO"

SKIPPED=()
# Copy one file unless the target already has it.
copy_if_absent() {
  local src="$SOURCE_ROOT/$1" dst="$TARGET_REPO/$1"
  [ -f "$src" ] || return 0
  if [ -e "$dst" ]; then
    SKIPPED+=("$1")
  else
    mkdir -p "$(dirname "$dst")"
    cp "$src" "$dst"
  fi
}

for f in cl-sdd.config.toml CODEOWNERS rules/cl-sdd-rules.md scripts/cl-sdd \
         .github/workflows/cl-sdd-gates.yml \
         docs/adr/0001-adopt-cl-sdd-v1.3.md \
         docs/framework/closed-loop-spec-driven-development-framework-v1.3.md \
         docs/framework/closed-loop-spec-driven-development-framework-v1.3.docx \
         scripts/new-spec.sh scripts/run-suite.sh; do
  copy_if_absent "$f"
done
for f in "$SOURCE_ROOT"/.claude/commands/*.md "$SOURCE_ROOT"/docs/templates/*.md; do
  copy_if_absent "${f#"$SOURCE_ROOT/"}"
done

# The CLI package (no bytecode caches). Existing files are never overwritten.
while IFS= read -r f; do
  copy_if_absent "${f#"$SOURCE_ROOT/"}"
done < <(find "$SOURCE_ROOT/tools/cl_sdd" -type f -not -name '*.pyc' -not -path '*/__pycache__/*' | sort)

# Installed CLI differs from this source (e.g. an older install)? Say so; never overwrite it.
if ! diff -rq -x __pycache__ -x '*.pyc' "$SOURCE_ROOT/tools/cl_sdd" "$TARGET_REPO/tools/cl_sdd" >/dev/null 2>&1; then
  echo "Note: tools/cl_sdd in the target differs from this source and was not refreshed."
fi

# Generated rule files (CLAUDE.md, AGENTS.md, Cursor): produced by the installed CLI in a
# scratch dir, then copied only where absent. An existing adopter file is never written.
GEN=(CLAUDE.md AGENTS.md .cursor/rules/cl-sdd.mdc)
NEED_GEN=0
for g in "${GEN[@]}"; do
  if [ -e "$TARGET_REPO/$g" ]; then SKIPPED+=("$g"); else NEED_GEN=1; fi
done
if [ "$NEED_GEN" = 1 ]; then
  SCRATCH="$(mktemp -d)"
  trap 'rm -rf "$SCRATCH"' EXIT
  mkdir -p "$SCRATCH/rules"
  if ! cp "$TARGET_REPO/rules/cl-sdd-rules.md" "$SCRATCH/rules/"      || ! (cd "$SCRATCH" && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$TARGET_REPO/tools"            bash "$TARGET_REPO/scripts/cl-sdd" sync-rules >/dev/null); then
    echo "Error: could not generate the rule files; no existing file was touched." >&2
    exit 1
  fi
  for g in "${GEN[@]}"; do
    if [ ! -e "$TARGET_REPO/$g" ]; then
      mkdir -p "$TARGET_REPO/$(dirname "$g")"
      cp "$SCRATCH/$g" "$TARGET_REPO/$g"
    fi
  done
fi

# Empty working folders; .gitkeep lets git commit them.
for d in specs docs/behaviour tests/fast tests/integration tests/e2e; do
  mkdir -p "$TARGET_REPO/$d"
  [ -n "$(ls -A "$TARGET_REPO/$d")" ] || touch "$TARGET_REPO/$d/.gitkeep"
done

chmod +x "$TARGET_REPO/scripts/cl-sdd" "$TARGET_REPO/scripts/new-spec.sh" "$TARGET_REPO/scripts/run-suite.sh" 2>/dev/null || true

if [ ${#SKIPPED[@]} -gt 0 ]; then
  echo "Kept your existing versions of:"
  printf '  %s\n' "${SKIPPED[@]}"
  echo "Merge CL-SDD rules into them by hand (e.g. append CLAUDE.md content)."
fi

cat <<'EOF'
Done! Next steps:
  1. Edit cl-sdd.config.toml: project name, risk defaults and test_bed commands.
  2. Replace the placeholder teams in CODEOWNERS and enable branch protection.
  3. Run: ./scripts/new-spec.sh SPEC-001 "My First Feature" --tier 2 --type feature
  4. Commit the CL-SDD governance scaffold on a branch named chore/adopt-cl-sdd.
EOF
