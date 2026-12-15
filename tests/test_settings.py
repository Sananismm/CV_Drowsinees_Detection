import json
import pytest
from app.services.settings import Settings, load, save


def test_settings_persist_and_validate(tmp_path):
    path = tmp_path / 'settings.json'
    expected = Settings(camera=2, width=1280, height=720, mesh=True)
    save(expected, path)
    assert load(path) == expected
    assert path.stat().st_mode & 0o077 == 0
    with pytest.raises(ValueError): Settings(camera=-1)
    with pytest.raises(ValueError): Settings(width=123, height=456)
    path.write_text(json.dumps({'camera': 0}))
    with pytest.raises(ValueError): load(path)
