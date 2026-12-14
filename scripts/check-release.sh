#!/usr/bin/env bash
# Read the current source configuration; do not alter any files.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 app/portal_server.py --check
