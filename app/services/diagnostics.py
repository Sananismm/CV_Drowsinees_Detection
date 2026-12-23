"""Read-only, best-effort platform diagnostics; unavailable readings stay null."""
import os
import platform
import subprocess
from pathlib import Path


def _read(path):
    try: return Path(path).read_text(errors='replace').replace('\0', '').strip()
    except (OSError, TypeError): return None


def snapshot():
    model = _read('/proc/device-tree/model')
    release = _read('/etc/nv_tegra_release')
    memory = _read('/proc/meminfo')
    mem = {}
    if memory:
        for line in memory.splitlines():
            key, _, value = line.partition(':')
            if key in ('MemTotal', 'MemAvailable'): mem[key] = value.strip()
    temperatures = {}
    for zone in Path('/sys/class/thermal').glob('thermal_zone*'):
        label, raw = _read(zone / 'type'), _read(zone / 'temp')
        try:
            if label and raw is not None: temperatures[label] = float(raw) / 1000
        except ValueError: pass
    try:
        power = subprocess.run(['nvpmodel', '-q'], text=True, capture_output=True, timeout=2, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError): power = None
    return {'device': model, 'l4t': release, 'platform': platform.platform(),
            'python': platform.python_version(), 'memory': mem, 'temperatures_c': temperatures,
            'power_mode': power, 'gpio': 'Unavailable — not configured or physically verified'}
