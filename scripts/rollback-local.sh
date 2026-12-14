#!/usr/bin/env bash
# Recover using the exact v1.1 artifact created after passing all checks.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ ! -f "$ROOT/releases/course-portal-v1.1.tar.gz" ]]; then
  printf '%s\n' '[ERROR] No known-good v1.1 package. Build and verify v1.1 first.' >&2
  exit 1
fi
printf '%s\n' '[ROLLBACK] Restoring the previously tested v1.1 release.'
printf '%s\n' '[ROLLBACK] Do not rebuild from the broken v1.2 candidate.'
exec bash "$ROOT/scripts/deploy-local.sh" v1.1
