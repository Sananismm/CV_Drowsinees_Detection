#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "$(uname -m)" != aarch64 || ! -r /etc/nv_tegra_release ]]; then
  echo 'Expected an ARM64 NVIDIA Jetson with L4T.' >&2; exit 1
fi
python3 -m venv .venv-driveguard
.venv-driveguard/bin/python -m pip install -r requirements-jetson.txt
# Qt 6 may require this library even on a stock Jetson desktop. Extract the
# Ubuntu repository package locally rather than changing system packages.
if ! ldconfig -p | grep -q 'libxcb-cursor.so.0'; then
  temp_dir=$(mktemp -d)
  trap 'rm -rf "$temp_dir"' EXIT
  (cd "$temp_dir" && apt-get download libxcb-cursor0)
  dpkg-deb -x "$temp_dir"/libxcb-cursor0_*.deb "$PWD/.venv-driveguard/local-qt"
fi
.venv-driveguard/bin/python module_1/scripts/download_model.py
.venv-driveguard/bin/python -m pip check
.venv-driveguard/bin/python -c 'import cv2, mediapipe, yaml, jsonschema; from PySide6 import QtWidgets; print("Imports OK", cv2.__version__, mediapipe.__version__)'
./scripts/doctor.sh
