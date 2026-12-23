"""Interactive, explicit calibration on fresh camera observations."""
import math
import time
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
from .eye_calibration import estimate

PHASES = [
    ('Position your face in the camera and get ready', 'prepare', 6),
    ('Keep your eyes OPEN. Avoid deliberate blinking.', 'train_open', 7),
    ('Prepare: hold SPACE as you close your eyes', 'prepare', 3),
    ('Close eyes for 4 seconds while holding SPACE, then reopen and release', 'train_closed', 8),
    ('Open your eyes and relax', 'prepare', 4),
    ('Keep your eyes OPEN for the independent check', 'validation_open', 7),
    ('Prepare for the independent closed-eye check', 'prepare', 3),
    ('Close eyes for 4 seconds while holding SPACE, then reopen and release', 'validation_closed', 8),
]


def phase_at(elapsed):
    start=0
    for text,label,duration in PHASES:
        if elapsed < start+duration: return text,label,elapsed-start,start+duration-elapsed
        start+=duration
    return 'Collection complete','complete',0,0


class CalibrationWizard(QDialog):
    def __init__(self, runtime, context, parent=None):
        super().__init__(parent); self.runtime=runtime; self.context=context; self.session_id=None; self.started=None; self.marker_closed=False
        self.candidate=None; self.last_frame=None; self.last_phase=None
        self.samples={name:[] for name in ('train_open','train_closed','validation_open','validation_closed')}
        self.totals={name:0 for name in self.samples}
        self.setWindowTitle('Eye calibration — experimental'); self.resize(650,320); self.setFocusPolicy(Qt.StrongFocus)
        layout=QVBoxLayout(self)
        self.prompt=QLabel('Calibration uses separate training and validation observations. No images are saved.'); self.prompt.setWordWrap(True);layout.addWidget(self.prompt)
        self.detail=QLabel('Press Start. During closed-eye prompts, hold SPACE for four seconds, count, then reopen and release.');self.detail.setWordWrap(True);layout.addWidget(self.detail)
        buttons=QHBoxLayout();layout.addLayout(buttons)
        self.start_button=QPushButton('Start calibration');self.start_button.clicked.connect(self.start);buttons.addWidget(self.start_button)
        self.apply_button=QPushButton('Apply calibration');self.apply_button.setEnabled(False);self.apply_button.clicked.connect(self.accept);buttons.addWidget(self.apply_button)
        cancel=QPushButton('Cancel');cancel.clicked.connect(self.reject);buttons.addWidget(cancel)
        self.timer=QTimer(self);self.timer.setInterval(125);self.timer.timeout.connect(self.tick)

    def start(self):
        if self.started is not None:return
        result,fault,stale=self.runtime.snapshot()
        if fault or stale or not result or result.get('face',{}).get('status') != 'OK' or not self.runtime.session_id:
            self.detail.setText('Wait for a fresh, visible face and then press Start.');return
        face=result['face']
        if (face.get('image_width'),face.get('image_height')) != (self.context['width'],self.context['height']):
            self.detail.setText('Camera frame size changed. Close and restart calibration.');return
        self.session_id=self.runtime.session_id
        self.started=time.monotonic();self.start_button.setEnabled(False);self.timer.start();self.setFocus()

    def keyPressEvent(self,event):
        if event.key()==Qt.Key_Space and not event.isAutoRepeat(): self.marker_closed=True
        else: super().keyPressEvent(event)

    def keyReleaseEvent(self,event):
        if event.key()==Qt.Key_Space and not event.isAutoRepeat(): self.marker_closed=False
        else: super().keyReleaseEvent(event)

    def focusOutEvent(self,event):
        self.marker_closed=False;super().focusOutEvent(event)

    def tick(self):
        text,label,phase_s,remaining=phase_at(time.monotonic()-self.started)
        self.prompt.setText(f'{text} ({remaining:.1f} s)' if label!='complete' else text)
        if label != self.last_phase:
            from PySide6.QtWidgets import QApplication
            QApplication.beep();self.last_phase=label
        if label == 'complete':
            self.timer.stop();self.finish();return
        if self.runtime.session_id != self.session_id:
            self.timer.stop(); self.prompt.setText('Calibration rejected: camera session changed.')
            self.detail.setText('Restart calibration after camera recovery.'); return
        if label not in self.samples or phase_s < .5 or remaining < .5:return
        expected_closed=label.endswith('closed')
        # The operator's explicit marker defines the labelled segment.
        if self.marker_closed != expected_closed:return
        self.totals[label]+=1
        if not self.isActiveWindow(): return
        result,fault,stale=self.runtime.snapshot()
        if fault or stale or not result:return
        face=result.get('face') or {}; eye=result.get('eye') or {}; fid=face.get('frame_id')
        if (face.get('image_width'),face.get('image_height')) != (self.context['width'],self.context['height']):
            self.timer.stop();self.prompt.setText('Calibration rejected: frame size changed.');return
        if fid == self.last_frame:return
        self.last_frame=fid
        ear=eye.get('ear'); quality=eye.get('quality') or {}
        if face.get('status')=='OK' and quality.get('geometry_valid') is True and isinstance(ear,(int,float)) and not isinstance(ear,bool) and math.isfinite(ear):
            self.samples[label].append(float(ear))
        self.detail.setText('Valid samples: ' + ' / '.join(str(len(self.samples[k])) for k in self.samples) + ' (training open / closed, check open / closed)')

    def done(self, result):
        self.timer.stop()
        super().done(result)

    def finish(self):
        try:
            self.candidate=estimate(self.samples['train_open'],self.samples['train_closed'],
                self.samples['validation_open'],self.samples['validation_closed'],
                open_total=self.totals['train_open'],closed_total=self.totals['train_closed'],
                validation_open_total=self.totals['validation_open'],validation_closed_total=self.totals['validation_closed'])
        except ValueError as exc:
            self.candidate=None;self.prompt.setText('Calibration rejected: '+str(exc))
            self.detail.setText('The baseline method remains active. Retry with a stable, unobstructed face and separate open/closed samples.')
            return
        self.prompt.setText('Holdout checks passed. Calibration remains experimental.')
        self.detail.setText(f'Closing threshold {self.candidate.close_threshold:.3f}; reopening threshold {self.candidate.reopen_threshold:.3f}. Apply only for this driver and camera setup.')
        self.apply_button.setEnabled(True);self.apply_button.setFocus()
