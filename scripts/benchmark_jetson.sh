#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
venv=${DRIVEGUARD_VENV:-.venv-driveguard}
exec "$venv/bin/python" scripts/benchmark_jetson.py "$@"
