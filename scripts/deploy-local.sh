#!/usr/bin/env bash
# Deploy an existing versioned artifact into an isolated local session.
# The server stays in the terminal until Ctrl+C or a simulated crash.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-}"
case "$VERSION" in
  v1.0|v1.1|v1.2) ;;
  *) printf '%s\n' 'Usage: bash scripts/deploy-local.sh v1.0|v1.1|v1.2' >&2; exit 2 ;;
esac
PACKAGE="$ROOT/releases/course-portal-$VERSION.tar.gz"
if [[ ! -f "$PACKAGE" ]]; then
  printf '[ERROR] Package is missing: releases/course-portal-%s.tar.gz\n' "$VERSION" >&2
  if [[ "$VERSION" == v1.1 ]]; then
    printf '%s\n' '[HINT] First repair the regression, then run bash scripts/build-release.sh' >&2
  fi
  exit 1
fi
mkdir -p "$ROOT/deployments"
SESSION="$(mktemp -d "$ROOT/deployments/$VERSION-session-XXXXXX")"
tar -xzf "$PACKAGE" -C "$SESSION"
for file in VERSION app/portal_server.py config/portal.yaml config/lessons.yaml; do
  if [[ ! -f "$SESSION/$file" ]]; then
    printf '[ERROR] Package is incomplete; missing %s\n' "$file" >&2
    exit 1
  fi
done
if [[ "$(cat "$SESSION/VERSION")" != "$VERSION" ]]; then
  printf '%s\n' '[ERROR] Package VERSION does not match requested release.' >&2
  exit 1
fi
printf '[DEPLOY] Starting tested package %s in a separate local folder.\n' "$VERSION"
printf '[DEPLOY] Release files: %s\n' "$SESSION"
printf '%s\n' '[DEPLOY] Open http://127.0.0.1:8082 INSIDE Lubuntu.'
printf '%s\n' '[DEPLOY] Keep this terminal open. Stop normally with Ctrl+C.'
exec python3 -u "$SESSION/app/portal_server.py" --serve
