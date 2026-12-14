#!/usr/bin/env bash
# Verify classroom prerequisites; safe on repeated runs. No sudo or downloads.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
printf '%s\n' '[SETUP] Checking Phase 0 Lesson 7 lab ...'
for tool in python3 tar mktemp cp mkdir; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    printf '[ERROR] Missing tool: %s. Ask the instructor for help.\n' "$tool" >&2
    exit 1
  fi
done
for file in app/portal_server.py config/portal.yaml config/lessons.yaml; do
  if [[ ! -f "$ROOT/$file" ]]; then
    printf '[ERROR] Missing project file: %s\n' "$file" >&2
    exit 1
  fi
done
mkdir -p "$ROOT/deployments"
for version in v1.0 v1.2; do
  if [[ ! -f "$ROOT/releases/course-portal-$version.tar.gz" ]]; then
    printf '[ERROR] Prepared %s release package is missing. Re-extract the complete lab ZIP.\n' "$version" >&2
    exit 1
  fi
done
printf '%s\n' '[PASS] Python 3 and release tools are available.'
printf '%s\n' '[PASS] Prepared v1.0 and v1.2 release packages are available.'
printf '%s\n' '[PASS] Working directory is ready. Existing work has not been overwritten.'
printf '\n%s\n' 'NEXT: python3 app/portal_server.py --serve'
printf '%s\n' 'Open http://127.0.0.1:8082 in the browser inside Lubuntu. Ctrl+C stops the server.'
