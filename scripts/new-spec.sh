#!/usr/bin/env bash
set -euo pipefail
exec "$(dirname "$0")/cl-sdd" new-spec "$@"
