#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -x .venv-driveguard/bin/python ]]; then echo 'Run ./scripts/setup_jetson.sh first.' >&2; exit 1; fi
qt_lib="$PWD/.venv-driveguard/local-qt/usr/lib/aarch64-linux-gnu"
if [[ -d "$qt_lib" ]]; then export LD_LIBRARY_PATH="$qt_lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"; fi
exec .venv-driveguard/bin/python -m app.main "$@"
