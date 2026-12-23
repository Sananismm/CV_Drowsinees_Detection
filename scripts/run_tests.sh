#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
venv=${DRIVEGUARD_VENV:-.venv-driveguard}
export QT_QPA_PLATFORM=${QT_QPA_PLATFORM:-offscreen}
"$venv/bin/python" -m unittest discover -s module_5/midterm/tests -q
"$venv/bin/python" -m pytest module_1/tests module_4/tests tests -q
"$venv/bin/python" "module_3/SG3 Project/scripts/sg3_interface_test.py"
if "$venv/bin/python" -c 'import torch' >/dev/null 2>&1; then
  "$venv/bin/python" -m pytest module_2/tests -q
else
  echo 'SG2 PyTorch-dependent tests SKIPPED: install torch in a separate test environment.'
fi
