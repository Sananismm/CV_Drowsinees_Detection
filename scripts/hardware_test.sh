#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo 'Read-only platform check. GPIO outputs are unavailable and will not be driven.'
exec ./scripts/doctor.sh "$@"
