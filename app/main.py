"""DriveGuard prototype dashboard. It is not a certified safety system."""
import argparse
import sys
import time
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from .runtime import Runtime
from .demo_runtime import DemoRuntime
from .services.history import History
from .services.diagnostics import snapshot as diagnostics_snapshot
from .services.settings import Settings, DEFAULT_PATH as SETTINGS_PATH, load as load_settings, save as save_settings
from .eye_calibration import load_bound_calibration, save_bound_calibration
from .calibration_wizard import CalibrationWizard

STYLE = '''
QWidget { background: #0b1320; color: #e7eef7; font-family: "DejaVu Sans"; font-size: 14px; }
QFrame#card { background: #131f2e; border: 1px solid #2a3a4b; border-radius: 12px; }
QLabel#title { font-size: 27px; font-weight: 700; color: #f4f8fd; }
QLabel#caption { color: #9aafc2; font-size: 12px; }
QLabel#state { font-size: 27px; font-weight: 700; }
QLabel#value { font-size: 21px; font-weight: 600; }
QPushButton { background: #244c59; border: 1px solid #3a737b; border-radius: 7px; padding: 9px 18px; }
QPushButton:hover { background: #316674; }
'''


def card(title):
    box = QFrame(); box.setObjectName('card')
    layout = QVBoxLayout(box); layout.setContentsMargins(16, 13, 16, 13)
    label = QLabel(title.upper()); label.setObjectName('caption'); layout.addWidget(label)
    value = QLabel('N/A'); value.setObjectName('value'); value.setWordWrap(True); layout.addWidget(value)
    return box, value


def fmt(value, digits=3):
    return 'N/A' if value is None else f'{value:.{digits}f}'


class HistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('DriveGuard — Event history')
        self.resize(1000, 560)
        layout = QVBoxLayout(self)
        note = QLabel('Transition history only. No video, images, or landmark histories are stored.')
        note.setWordWrap(True); layout.addWidget(note)
        row = QHBoxLayout(); layout.addLayout(row)
        self.search = QLineEdit(); self.search.setPlaceholderText('Filter visible events'); row.addWidget(self.search)
        self.summary = QLabel(); row.addWidget(self.summary)
        self.table = QTableWidget(0, 6); self.table.setHorizontalHeaderLabels(['Time', 'Session', 'State', 'Status', 'Score', 'Reason'])
        self.table.setSortingEnabled(True); layout.addWidget(self.table)
        buttons = QHBoxLayout(); layout.addLayout(buttons)
        for label, format in [('Export CSV', 'csv'), ('Export JSON', 'json')]:
            button = QPushButton(label); button.clicked.connect(lambda checked=False, f=format: self.export(f)); buttons.addWidget(button)
        refresh = QPushButton('Refresh'); refresh.clicked.connect(self.load); buttons.addWidget(refresh)
        self.search.textChanged.connect(self.filter_rows)
        self.load()

    def load(self):
        try:
            history = History()
            try: self.records = history.events()
            finally: history.close()
        except Exception as exc:
            QMessageBox.warning(self, 'History unavailable', str(exc)); return
        self.table.setSortingEnabled(False); self.table.setRowCount(len(self.records))
        for i, record in enumerate(self.records):
            vals = [time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(record['wall_time'])), record['session_id'][:8], record['state'] or 'N/A', record['status'], fmt(record['score']), record['reason'] or '']
            for j, val in enumerate(vals): self.table.setItem(i, j, QTableWidgetItem(val))
        self.table.setSortingEnabled(True); self.table.resizeColumnsToContents()
        warnings = sum(r['status'] == 'OK' and r['state'] == 'WARNING' for r in self.records)
        drowsy = sum(r['status'] == 'OK' and r['state'] == 'DROWSY' for r in self.records)
        self.summary.setText(f'{len(self.records)} events · {warnings} warning · {drowsy} drowsy')
        self.filter_rows(self.search.text())

    def filter_rows(self, query):
        query = query.casefold()
        for i in range(self.table.rowCount()):
            self.table.setRowHidden(i, bool(query) and not any(query in (self.table.item(i, j).text().casefold() if self.table.item(i, j) else '') for j in range(self.table.columnCount())))

    def export(self, format):
        path, _ = QFileDialog.getSaveFileName(self, 'Export event history', 'driveguard-events.' + format, format.upper() + ' (*.' + format + ')')
        if not path: return
        try:
            history = History()
            try: history.export(path, format)
            finally: history.close()
        except Exception as exc: QMessageBox.warning(self, 'Export failed', str(exc))


class SettingsDialog(QDialog):
    def __init__(self, current, parent=None):
        super().__init__(parent); self.setWindowTitle('Camera settings')
        layout = QFormLayout(self)
        self.camera = QSpinBox(); self.camera.setRange(0, 20); self.camera.setValue(current.camera)
        self.resolution = QComboBox(); self.resolution.addItems(['640 × 480', '1280 × 720', '1920 × 1080'])
        self.resolution.setCurrentIndex([(640, 480), (1280, 720), (1920, 1080)].index((current.width, current.height)))
        self.mesh = QCheckBox('Show facial landmarks'); self.mesh.setChecked(current.mesh)
        layout.addRow('Camera index', self.camera); layout.addRow('Requested resolution', self.resolution); layout.addRow('', self.mesh)
        note = QLabel('The camera may negotiate a different resolution. Changes restart the current session.')
        note.setWordWrap(True); layout.addRow(note)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject); layout.addRow(buttons)

    def values(self):
        width, height = [(640, 480), (1280, 720), (1920, 1080)][self.resolution.currentIndex()]
        return Settings(self.camera.value(), width, height, self.mesh.isChecked())


class Window(QMainWindow):
    def __init__(self, source=0):
        super().__init__()
        self.setWindowTitle('DriveGuard — Intelligent Driver Monitoring System')
        self.resize(1280, 720)
        self.source = source
        self.calibration = None
        self.calibration_context = None
        self.calibration_path = SETTINGS_PATH.parent / 'eye_calibration.json'
        self.settings_error = None
        try: self.settings = load_settings()
        except (OSError, ValueError, TypeError) as exc:
            self.settings = Settings(); self.settings_error = str(exc)
        self.runtime = self.make_runtime()
        self.stopped = False
        self.last_frame_id = None
        self.setStyleSheet(STYLE)
        root = QWidget(); self.setCentralWidget(root); outer = QVBoxLayout(root)
        outer.setContentsMargins(24, 18, 24, 18); outer.setSpacing(14)
        header = QHBoxLayout(); outer.addLayout(header)
        branding = QVBoxLayout(); header.addLayout(branding)
        title = QLabel('DRIVEGUARD'); title.setObjectName('title'); branding.addWidget(title)
        subtitle = QLabel('INTELLIGENT DRIVER MONITORING SYSTEM  /  ACADEMIC PROTOTYPE'); subtitle.setObjectName('caption'); branding.addWidget(subtitle)
        header.addStretch()
        self.system = QLabel('INITIALIZING'); self.system.setObjectName('caption'); header.addWidget(self.system)
        self.start_button = QPushButton('Start'); self.start_button.clicked.connect(self.start_monitoring); header.addWidget(self.start_button)
        self.stop_button = QPushButton('Stop'); self.stop_button.clicked.connect(self.stop_monitoring); header.addWidget(self.stop_button)
        reset = QPushButton('Reset session'); reset.clicked.connect(self.reset_session); header.addWidget(reset)
        history = QPushButton('Events'); history.clicked.connect(self.show_history); header.addWidget(history)
        diagnostics = QPushButton('Diagnostics'); diagnostics.clicked.connect(self.show_diagnostics); header.addWidget(diagnostics)
        fullscreen = QPushButton('Fullscreen'); fullscreen.clicked.connect(self.toggle_fullscreen); header.addWidget(fullscreen)
        controls = QHBoxLayout(); outer.addLayout(controls)
        options = QPushButton('Camera settings'); options.clicked.connect(self.show_settings); controls.addWidget(options)
        choose = QPushButton('Open video'); choose.clicked.connect(self.open_video); controls.addWidget(choose)
        camera = QPushButton('Use camera'); camera.clicked.connect(self.use_camera); controls.addWidget(camera)
        calibrate = QPushButton('Calibrate eyes'); calibrate.clicked.connect(self.calibrate_eyes); controls.addWidget(calibrate)
        use_calibration = QPushButton('Use saved calibration'); use_calibration.clicked.connect(self.activate_saved_calibration); controls.addWidget(use_calibration)
        reset_calibration = QPushButton('Reset calibration'); reset_calibration.clicked.connect(self.reset_calibration); controls.addWidget(reset_calibration)
        controls.addStretch()
        main = QHBoxLayout(); outer.addLayout(main, 1)
        video_card = QFrame(); video_card.setObjectName('card'); video_layout = QVBoxLayout(video_card)
        self.video_title = QLabel(); self.video_title.setObjectName('caption'); video_layout.addWidget(self.video_title); self.update_source_label()
        self.video = QLabel('Initializing camera and vision pipeline…'); self.video.setAlignment(Qt.AlignCenter); self.video.setMinimumSize(600, 300); video_layout.addWidget(self.video, 1)
        main.addWidget(video_card, 3)
        side = QVBoxLayout(); main.addLayout(side, 1)
        state_box, self.state = card('Driver status'); self.state.setObjectName('state'); side.addWidget(state_box)
        self.status = QLabel('WAITING FOR OBSERVATION'); self.status.setWordWrap(True); self.status.setObjectName('caption'); state_box.layout().addWidget(self.status)
        self.cards = {}
        for name in ('Evidence score', 'Face / eyes', 'Closure duration', 'Inference / FPS'):
            box, value = card(name); side.addWidget(box); self.cards[name] = value
            if name == 'Face / eyes': value.setStyleSheet('font-size: 17px;')
        grid = QGridLayout(); outer.addLayout(grid)
        for i, name in enumerate(('Left EAR', 'Right EAR', 'Mouth ratio', 'Closed-eye fraction', 'Long blinks', 'Yawns')):
            box, value = card(name); self.cards[name] = value; grid.addWidget(box, 0, i)
        self.footer = QLabel(); self.footer.setObjectName('caption'); outer.addWidget(self.footer); self.update_source_label()
        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(100)
        self.runtime.start()

    def make_runtime(self):
        if isinstance(self.source, tuple): return DemoRuntime(self.source[1])
        kwargs = {'width':self.settings.width, 'height':self.settings.height}
        if isinstance(self.source, int) and self.calibration is not None:
            kwargs.update(calibration=self.calibration, calibration_frame_size=(self.calibration_context['width'], self.calibration_context['height']))
        return Runtime(self.source, **kwargs)

    def update_source_label(self):
        self.video_title.setText('SIMULATION — NO CAMERA' if isinstance(self.source, tuple) else ('LIVE CAMERA' if isinstance(self.source, int) else 'RECORDED VIDEO'))
        if hasattr(self, 'footer'):
            if isinstance(self.source, tuple):
                self.footer.setText('SIMULATION — synthetic data, no camera or GPIO')
            elif self.calibration is not None and isinstance(self.source, int):
                self.footer.setText(f'EXPERIMENTAL calibrated EAR • close {self.calibration.close_threshold:.3f} / reopen {self.calibration.reopen_threshold:.3f} • GPIO unavailable')
            else:
                self.footer.setText('Baseline EAR 0.150 • CPU MediaPipe • GPIO unavailable')

    def change_source(self, source):
        self.stop_monitoring()
        if self.runtime.worker and self.runtime.worker.is_alive():
            self.status.setText('Cannot change source while the previous worker is stopping'); return
        if not isinstance(source, int) or (self.calibration_context and source != self.calibration_context['camera']):
            self.calibration = None; self.calibration_context = None
        self.source = source
        self.update_source_label()
        self.start_monitoring()

    def open_video(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open recorded video', '', 'Video files (*.mp4 *.avi *.mov *.mkv);;All files (*)')
        if path: self.change_source(path)

    def use_camera(self):
        self.change_source(self.settings.camera)

    def show_settings(self):
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec() != QDialog.Accepted: return
        settings = dialog.values()
        try: save_settings(settings)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, 'Settings not saved', str(exc)); return
        if (settings.camera,settings.width,settings.height)!=(self.settings.camera,self.settings.width,self.settings.height):
            self.calibration = None; self.calibration_context = None
        self.settings = settings; self.settings_error = None
        self.change_source(settings.camera if isinstance(self.source, int) else self.source)

    def current_calibration_context(self):
        if self.stopped or not isinstance(self.source, int):
            raise ValueError('Start live camera monitoring before calibrating.')
        result, fault, stale = self.runtime.snapshot()
        if fault or stale or not result or result['face']['status'] != 'OK':
            raise ValueError('A fresh, visible face is required for calibration.')
        face=result['face']
        return {'camera':self.source, 'width':face['image_width'], 'height':face['image_height'], 'long_side':256}

    def calibrate_eyes(self):
        try: context=self.current_calibration_context()
        except ValueError as exc:
            QMessageBox.warning(self, 'Calibration unavailable', str(exc)); return
        if self.calibration is not None:
            self.calibration=None; self.calibration_context=None; self.change_source(self.source)
        wizard=CalibrationWizard(self.runtime,context,self)
        if wizard.exec() != QDialog.Accepted or wizard.candidate is None: return
        try:
            if self.runtime.session_id != wizard.session_id or self.current_calibration_context() != context:
                raise ValueError('Camera session or frame size changed during calibration; retry.')
            save_bound_calibration(wizard.candidate,context,self.calibration_path)
        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.warning(self, 'Calibration not applied', str(exc)); return
        self.calibration=wizard.candidate; self.calibration_context=context
        self.change_source(self.source)

    def activate_saved_calibration(self):
        try:
            context=self.current_calibration_context()
            calibration=load_bound_calibration(self.calibration_path,context)
        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.warning(self, 'Saved calibration unavailable', str(exc)); return
        self.calibration=calibration; self.calibration_context=context
        self.change_source(self.source)

    def reset_calibration(self):
        try: self.calibration_path.unlink(missing_ok=True)
        except OSError as exc:
            QMessageBox.warning(self, 'Calibration could not be removed', str(exc)); return
        self.calibration=None; self.calibration_context=None
        if not self.stopped: self.change_source(self.source)
        else: self.update_source_label()

    def show_diagnostics(self):
        import json
        info = diagnostics_snapshot()
        QMessageBox.information(self, 'Hardware diagnostics', json.dumps(info, indent=2))

    def show_history(self):
        HistoryDialog(self).exec()

    def start_monitoring(self):
        if not self.stopped:
            return
        if self.runtime.worker and self.runtime.worker.is_alive():
            self.status.setText('Previous capture worker is still stopping')
            return
        self.runtime = self.make_runtime()
        self.last_frame_id = None
        self.stopped = False
        self.runtime.start()

    def stop_monitoring(self):
        self.stopped = True
        stopped = self.runtime.stop()
        self.system.setText('STOPPED' if stopped else 'STOPPING')
        self.state.setText('UNAVAILABLE')
        self.status.setText('Monitoring stopped' if stopped else 'Capture worker did not stop within timeout')
        self.video.clear(); self.video.setText('Monitoring stopped')
        for value in self.cards.values(): value.setText('N/A')

    def reset_session(self):
        self.stop_monitoring()
        self.start_monitoring()

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def refresh(self):
        import cv2
        if self.stopped:
            return
        result, fault, stale = self.runtime.snapshot()
        if fault or stale:
            self.system.setText('SENSOR FAULT' if fault else 'STALE DATA')
            self.state.setText('UNAVAILABLE'); self.state.setStyleSheet('color: #ff9b72')
            self.status.setText(fault or 'No recent decision received')
            for value in self.cards.values(): value.setText('N/A')
            self.video.clear()
            self.video.setText('Source unavailable\n' + fault if fault else 'Waiting for a fresh observation')
            self.last_frame_id = None
            return
        if not result:
            return
        self.system.setText('SIMULATION' if isinstance(self.source, tuple) else ('SETTINGS ERROR' if self.settings_error else ('HISTORY ERROR' if self.runtime.history_error else 'MONITORING')))
        face, eye, mouth = result['face'], result['eye'], result['mouth']
        decision, temporal = result['decision'], result['temporal'] or {}
        if decision and decision['status'] == 'OK':
            state = decision['driver_state']; self.state.setText(state)
            self.state.setStyleSheet('color: ' + {'NORMAL':'#67d6a0', 'WARNING':'#f3c266', 'DROWSY':'#ff7079'}[state])
            self.status.setText('OBSERVATION OK')
            self.cards['Evidence score'].setText(fmt(decision['smoothed_score']))
        else:
            self.state.setText('UNAVAILABLE'); self.state.setStyleSheet('color: #ff9b72')
            self.status.setText(decision['status'].replace('_', ' ') if decision else 'WAITING FOR OBSERVATION')
            self.cards['Evidence score'].setText('N/A')
        self.cards['Face / eyes'].setText(f"{face['status']} / {eye['eye_state']}")
        self.cards['Closure duration'].setText(fmt(eye.get('closure_duration_sec'), 2) + ' s' if eye.get('closure_duration_sec') is not None else 'N/A')
        self.cards['Inference / FPS'].setText('N/A' if face['inference_ms'] is None else fmt(face['inference_ms'], 1) + ' ms / ' + fmt(result.get('processed_fps'), 1) + ' fps')
        for key, val in [('Left EAR',eye.get('left_ear')),('Right EAR',eye.get('right_ear')),('Mouth ratio',mouth.get('mar')),('Closed-eye fraction',temporal.get('perclos')),('Long blinks',temporal.get('long_blinks')),('Yawns',temporal.get('yawn_count'))]:
            self.cards[key].setText(str(val) if val is not None and key in ('Long blinks', 'Yawns') else fmt(val))
        if face['frame_id'] != self.last_frame_id:
            frame = result['frame'].copy(); box = face.get('face_bbox_xyxy')
            if box: cv2.rectangle(frame, tuple(box[:2]), tuple(box[2:]), (130, 220, 100), 2)
            if self.settings.mesh and face.get('landmarks_xy_normalized'):
                h, w = frame.shape[:2]
                for x, y in face['landmarks_xy_normalized']:
                    cv2.circle(frame, (int(x * w), int(y * h)), 1, (80, 220, 160), -1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB); h, w, _ = rgb.shape
            image = QImage(rgb.data, w, h, rgb.strides[0], QImage.Format_RGB888).copy()
            self.video.setPixmap(QPixmap.fromImage(image).scaled(self.video.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.last_frame_id = face['frame_id']

    def closeEvent(self, event):
        self.timer.stop()
        if not self.runtime.stop():
            print('Warning: capture worker did not stop within timeout', file=sys.stderr)
        event.accept()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(); group.add_argument('--camera', type=int); group.add_argument('--video'); group.add_argument('--demo', choices=('alert', 'drowsy', 'face_lost', 'noisy', 'yawns_nods'))
    args = parser.parse_args(); app = QApplication(sys.argv)
    try: default_camera = load_settings().camera
    except (OSError, ValueError, TypeError): default_camera = 0
    source = ('demo', args.demo) if args.demo else (args.video if args.video else (args.camera if args.camera is not None else default_camera))
    window = Window(source); window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
