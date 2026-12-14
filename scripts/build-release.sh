#!/usr/bin/env bash
# Build ONLY the tested v1.1 release from student-edited source files.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
printf '%s\n' '[BUILD] Validate source before packaging ...'
bash "$ROOT/scripts/check-release.sh"
printf '\n%s\n' '[BUILD] All checks passed. Packaging v1.1 ...'
mkdir -p "$ROOT/releases"
STAGE="$(mktemp -d "${TMPDIR:-/tmp}/phase0-v11-stage.XXXXXX")"
TMP_PACKAGE="$(mktemp "$ROOT/releases/.course-portal-v1.1.XXXXXX")"
cleanup() { rm -rf -- "$STAGE"; rm -f -- "$TMP_PACKAGE"; }
trap cleanup EXIT
mkdir -p "$STAGE/app" "$STAGE/config"
cp "$ROOT/app/portal_server.py" "$STAGE/app/portal_server.py"
cp "$ROOT/config/portal.yaml" "$STAGE/config/portal.yaml"
cp "$ROOT/config/lessons.yaml" "$STAGE/config/lessons.yaml"
printf '%s\n' 'v1.1' > "$STAGE/VERSION"
tar -czf "$TMP_PACKAGE" -C "$STAGE" VERSION app config
mv -f -- "$TMP_PACKAGE" "$ROOT/releases/course-portal-v1.1.tar.gz"
printf '%s\n' '[PASS] Release package created: releases/course-portal-v1.1.tar.gz'
printf '%s\n' '[INFO] This is a local classroom artifact, not a Docker image.'
