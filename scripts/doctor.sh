#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
venv=${DRIVEGUARD_VENV:-.venv-driveguard}
"$venv/bin/python" embedded_6/sg5_handoff/check_platform.py "$@"
