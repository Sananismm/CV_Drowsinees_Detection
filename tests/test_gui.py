import os
import pytest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWidgets import QApplication
from app.services.history import History
import app.main as gui


def test_history_dialog_filters_real_events(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    path = tmp_path / 'history.sqlite3'
    store = History(path); store.start('one', 'camera')
    store.record('one', {'status': 'OK', 'driver_state': 'NORMAL', 'reason': 'sample', 'time_s': 1, 'smoothed_score': .1})
    store.close()
    monkeypatch.setattr(gui, 'History', lambda: History(path))
    dialog = gui.HistoryDialog()
    assert dialog.table.rowCount() == 1
    dialog.search.setText('missing')
    assert dialog.table.isRowHidden(0)
    dialog.search.setText('normal')
    assert not dialog.table.isRowHidden(0)
    dialog.close()


def test_stale_result_is_not_displayed_as_normal(monkeypatch):
    app = QApplication.instance() or QApplication([])
    class FakeRuntime:
        def __init__(self, source, **kwargs): self.worker = None; self.history_error = None
        def start(self): pass
        def stop(self): return True
        def snapshot(self): return None, None, {'status': 'STALE'}
    monkeypatch.setattr(gui, 'Runtime', FakeRuntime)
    window = gui.Window()
    window.refresh()
    assert window.state.text() == 'UNAVAILABLE'
    assert window.system.text() == 'STALE DATA'
    window.close()


def test_settings_dialog_and_source_change(monkeypatch):
    app = QApplication.instance() or QApplication([])
    settings = gui.Settings(camera=2, width=1280, height=720, mesh=True)
    dialog = gui.SettingsDialog(settings)
    assert dialog.values() == settings
    dialog.close()
    class FakeRuntime:
        def __init__(self, source, **kwargs): self.worker = None; self.history_error = None
        def start(self): pass
        def stop(self): return True
        def snapshot(self): return None, 'Initializing', {'status': 'STALE'}
    monkeypatch.setattr(gui, 'Runtime', FakeRuntime)
    monkeypatch.setattr(gui, 'load_settings', lambda: settings)
    window = gui.Window(0)
    window.change_source('/tmp/video.mp4')
    assert window.video_title.text() == 'RECORDED VIDEO'
    window.use_camera()
    assert window.source == 2 and window.video_title.text() == 'LIVE CAMERA'
    window.close()


def test_calibration_rejects_camera_session_change_before_apply(monkeypatch):
    app = QApplication.instance() or QApplication([])
    warnings = []
    class FakeRuntime:
        def __init__(self, source, **kwargs):
            self.worker = None; self.history_error = None; self.session_id = 'new-session'
        def start(self): pass
        def stop(self): return True
        def snapshot(self):
            return {'face': {'status': 'OK', 'image_width': 640, 'image_height': 480}}, None, None
    class FakeWizard:
        def __init__(self, runtime, context, parent):
            self.session_id = 'old-session'; self.candidate = object()
        def exec(self): return gui.QDialog.Accepted
    monkeypatch.setattr(gui, 'Runtime', FakeRuntime)
    monkeypatch.setattr(gui, 'CalibrationWizard', FakeWizard)
    monkeypatch.setattr(gui.QMessageBox, 'warning', lambda *args: warnings.append(args[2]))
    monkeypatch.setattr(gui, 'save_bound_calibration', lambda *args: pytest.fail('must not save'))
    window = gui.Window(0)
    window.calibrate_eyes()
    assert warnings and 'session' in warnings[0]
    assert window.calibration is None
    window.close()
