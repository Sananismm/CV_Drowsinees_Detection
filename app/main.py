"""DriveGuard prototype dashboard. It is not a certified safety system."""
import argparse
import sys
import time
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
from .runtime import Runtime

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


class Window(QMainWindow):
    def __init__(self, source=0):
        super().__init__()
        self.setWindowTitle('DriveGuard — Intelligent Driver Monitoring System')
        self.resize(1280, 720)
        self.source = source
        self.runtime = Runtime(source)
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
        fullscreen = QPushButton('Fullscreen'); fullscreen.clicked.connect(self.toggle_fullscreen); header.addWidget(fullscreen)
        main = QHBoxLayout(); outer.addLayout(main, 1)
        video_card = QFrame(); video_card.setObjectName('card'); video_layout = QVBoxLayout(video_card)
        video_title = QLabel('LIVE MONITOR'); video_title.setObjectName('caption'); video_layout.addWidget(video_title)
        self.video = QLabel('Initializing camera and vision pipeline…'); self.video.setAlignment(Qt.AlignCenter); self.video.setMinimumSize(600, 350); video_layout.addWidget(self.video, 1)
        main.addWidget(video_card, 3)
        side = QVBoxLayout(); main.addLayout(side, 1)
        state_box, self.state = card('Driver status'); self.state.setObjectName('state'); side.addWidget(state_box)
        self.status = QLabel('WAITING FOR OBSERVATION'); self.status.setWordWrap(True); self.status.setObjectName('caption'); state_box.layout().addWidget(self.status)
        self.cards = {}
        for name in ('Evidence score', 'Face / eyes', 'Closure duration', 'Inference'):
            box, value = card(name); side.addWidget(box); self.cards[name] = value
        grid = QGridLayout(); outer.addLayout(grid)
        for i, name in enumerate(('Left EAR', 'Right EAR', 'Mouth ratio', 'Closed-eye fraction', 'Long blinks', 'Yawns')):
            box, value = card(name); self.cards[name] = value; grid.addWidget(box, 0, i)
        footer = QLabel('CPU MediaPipe • Values are engineering observations, not medical measurements • GPIO unavailable'); footer.setObjectName('caption'); outer.addWidget(footer)
        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(100)
        self.runtime.start()

    def start_monitoring(self):
        if not self.stopped:
            return
        if self.runtime.worker and self.runtime.worker.is_alive():
            self.status.setText('Previous capture worker is still stopping')
            return
        self.runtime = Runtime(self.source)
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
            if fault: self.video.setText('Source unavailable\n' + fault)
            return
        if not result:
            return
        self.system.setText('MONITORING')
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
        self.cards['Inference'].setText(fmt(face['inference_ms'], 1) + ' ms')
        for key, val in [('Left EAR',eye.get('left_ear')),('Right EAR',eye.get('right_ear')),('Mouth ratio',mouth.get('mar')),('Closed-eye fraction',temporal.get('perclos')),('Long blinks',temporal.get('long_blinks')),('Yawns',temporal.get('yawn_count'))]:
            self.cards[key].setText(fmt(val))
        if face['frame_id'] != self.last_frame_id:
            frame = result['frame'].copy(); box = face.get('face_bbox_xyxy')
            if box: cv2.rectangle(frame, tuple(box[:2]), tuple(box[2:]), (130, 220, 100), 2)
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
    group = parser.add_mutually_exclusive_group(); group.add_argument('--camera', type=int, default=0); group.add_argument('--video')
    args = parser.parse_args(); app = QApplication(sys.argv)
    window = Window(args.video if args.video else args.camera); window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
