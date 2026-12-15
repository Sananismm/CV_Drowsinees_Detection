from pathlib import Path
import pytest
from app.pipeline import Pipeline
from app.runtime import Runtime


def test_model_checksum_is_required(tmp_path):
    model = tmp_path / 'bad.task'
    model.write_bytes(b'not a model')
    with pytest.raises(ValueError, match='checksum'):
        Pipeline(model)


def test_watchdog_fault_is_visible_before_first_packet():
    runtime = Runtime()
    latest, fault, stale = runtime.snapshot()
    assert latest is None
    assert fault == 'Initializing'
    assert stale['status'] == 'STALE'
    assert stale['sensor_fault'] is True
    assert stale['buzzer_requested'] is False


def test_stop_without_start_is_safe():
    assert Runtime().stop()
