#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
from pathlib import Path
import os
root = Path.cwd()
launcher = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) / 'applications/driveguard.desktop'
launcher.parent.mkdir(parents=True, exist_ok=True)
# Desktop Entry Exec arguments use double quotes and backslash escaping.
command = str(root / 'scripts/run_driveguard.sh').replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$')
content = '[Desktop Entry]\nType=Application\nName=DriveGuard Prototype\nComment=Academic driver monitoring prototype\nExec="' + command + '"\nTerminal=false\nCategories=Utility;\n'
launcher.write_text(content, encoding='utf-8')
launcher.chmod(0o644)
print('Installed', launcher)
PY
