#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec ./scripts/run_driveguard.sh --demo "${1:-drowsy}"
