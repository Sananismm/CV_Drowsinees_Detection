#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
.venv-driveguard/bin/python -m unittest discover -s module_5/midterm/tests -q
.venv-driveguard/bin/python -m pytest module_1/tests module_4/tests tests -q
