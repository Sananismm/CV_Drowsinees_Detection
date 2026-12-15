#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec .venv-driveguard/bin/python scripts/benchmark_jetson.py "$@"
