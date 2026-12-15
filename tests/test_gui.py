import os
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
