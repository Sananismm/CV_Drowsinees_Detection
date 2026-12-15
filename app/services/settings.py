"""Validated, locally persisted camera preferences."""
import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_PATH = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'driveguard' / 'settings.json'


@dataclass(frozen=True)
class Settings:
    camera: int = 0
    width: int = 640
    height: int = 480
    mesh: bool = False

    def __post_init__(self):
        if type(self.camera) is not int or not 0 <= self.camera <= 20:
            raise ValueError('camera index must be an integer between 0 and 20')
        if (self.width, self.height) not in ((640, 480), (1280, 720), (1920, 1080)):
            raise ValueError('unsupported camera resolution')
        if type(self.mesh) is not bool:
            raise ValueError('mesh must be a boolean')


def load(path=DEFAULT_PATH):
    path = Path(path)
    if not path.exists(): return Settings()
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) != {'camera', 'width', 'height', 'mesh'}:
        raise ValueError('settings file has unknown or missing fields')
    return Settings(**data)


def save(settings, path=DEFAULT_PATH):
    if not isinstance(settings, Settings): raise TypeError('expected Settings')
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temp = tempfile.mkstemp(prefix='.settings-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(asdict(settings), stream, indent=2); stream.write('\n')
        os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)
