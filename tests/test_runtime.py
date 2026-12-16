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


def test_camera_open_failure_retries_without_busy_loop(monkeypatch):
    import time
    import cv2
    calls = []
    class ClosedCapture:
        def __init__(self, source): calls.append(time.monotonic())
        def isOpened(self): return False
        def release(self): pass
    monkeypatch.setattr(cv2, 'VideoCapture', ClosedCapture)
    runtime = Runtime(0)
    runtime.start()
    time.sleep(1.3)
    assert runtime.stop()
    assert len(calls) == 2
    assert calls[1] - calls[0] >= 0.9
    assert 'retrying' in runtime.snapshot()[1]


def test_watchdog_thread_survives_no_input():
    import time
    runtime = Runtime()
    runtime.monitor = __import__('threading').Thread(target=runtime._watch)
    runtime.monitor.start()
    time.sleep(0.2)
    assert runtime.delivery_fault is True
    assert runtime.stop()


def test_disconnect_reopens_with_fresh_pipeline(monkeypatch):
    import threading
    import cv2
    import app.runtime as module
    reopened = threading.Event()
    sessions = []
    class Capture:
        instances = 0
        def __init__(self, source):
            Capture.instances += 1
            self.number = Capture.instances
            self.reads = 0
        def isOpened(self): return True
        def set(self, *args): pass
        def get(self, *args): return 30
        def read(self):
            import time
            self.reads += 1
            if self.number == 1 and self.reads > 1: return False, None
            if self.number > 1: reopened.set(); time.sleep(.02)
            return True, object()
        def release(self): pass
    class FakePipeline:
        def __init__(self, model, session): sessions.append(session)
        def process(self, frame, frame_id, timestamp_ms):
            return {'decision': None, 'decision_updated': False}
        def close(self): pass
    class FakeHistory:
        def start(self, *args): pass
        def record(self, *args): pass
        def finish(self, *args): pass
        def close(self): pass
    monkeypatch.setattr(cv2, 'VideoCapture', Capture)
    monkeypatch.setattr(module, 'Pipeline', FakePipeline)
    monkeypatch.setattr(module, 'History', FakeHistory)
    runtime = module.Runtime(0); runtime.start()
    try: assert reopened.wait(5)
    finally: assert runtime.stop()
    assert len(sessions) >= 2 and sessions[0] != sessions[1]


def test_disconnect_stops_calibrated_monitoring(monkeypatch):
    import threading
    import cv2
    import app.runtime as module
    finished = threading.Event()
    opened = []
    class Capture:
        def __init__(self, source): opened.append(source)
        def isOpened(self): return True
        def set(self, *args): pass
        def get(self, *args): return 30
        def read(self): return False, None
        def release(self): finished.set()
    class FakePipeline:
        def __init__(self, model, session, eye_calibration): pass
        def close(self): pass
    class FakeHistory:
        def start(self, *args): pass
        def record(self, *args): pass
        def finish(self, *args): pass
        def close(self): pass
    monkeypatch.setattr(cv2, 'VideoCapture', Capture)
    monkeypatch.setattr(module, 'Pipeline', FakePipeline)
    monkeypatch.setattr(module, 'History', FakeHistory)
    runtime = module.Runtime(0, calibration=object(), calibration_frame_size=(640, 480))
    runtime.start()
    try:
        assert finished.wait(5)
        runtime.worker.join(2)
        assert not runtime.worker.is_alive()
        assert 'calibrated monitoring stopped' in runtime.snapshot()[1]
        assert opened == [0]
    finally:
        assert runtime.stop()


def test_watchdog_detects_stall_without_gui_polling():
    import threading
    import time
    runtime = Runtime()
    packet = {'schema_version': 'sg5.sg6.v2', 'time_s': 1., 'session_id': 's',
              'driver_state': 'NORMAL', 'alert': False, 'alert_level': 0,
              'score': 0., 'smoothed_score': 0., 'quality': 1., 'status': 'OK',
              'reason': 'observed', 'transition': False, 'alert_event': False,
              'config_id': 'test'}
    runtime.watchdog.observe(packet)
    runtime.monitor = threading.Thread(target=runtime._watch); runtime.monitor.start()
    try:
        time.sleep(1.3)
        assert runtime.delivery_fault
        assert runtime.snapshot()[2]['status'] == 'STALE'
    finally: assert runtime.stop()
