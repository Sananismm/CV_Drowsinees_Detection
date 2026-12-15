#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
.venv-driveguard/bin/python embedded_6/sg5_handoff/check_platform.py "$@"
