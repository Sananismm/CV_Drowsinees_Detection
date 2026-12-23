#!/usr/bin/env python3
"""Guided eye diagnostic using production SG1–SG5. No images are saved.

Numerical output is optional and must be outside the repository. Screen prompts
are approximate operator markers; the operator must actually follow them.
"""
import argparse
import csv
import os
import sys
import threading
import time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import cv2
# OpenCV wheels may export their own incompatible Qt plugin directory.
if 'cv2/qt/plugins' in os.environ.get('QT_QPA_PLATFORM_PLUGIN_PATH', ''):
    os.environ.pop('QT_QPA_PLATFORM_PLUGIN_PATH', None)
    os.environ.pop('QT_QPA_FONTDIR', None)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
from app.pipeline import Pipeline
from module_2.eye_analysis import LEFT_EYE, RIGHT_EYE

# Timings identify instructions, not independent ground truth. Keep setup and
# recovery intervals separate from labelled open/closed observations.
PHASES = [
    ('Prepare: center your face; keep your eyes open', 'prepare', 7),
    ('Look at the camera normally with eyes OPEN', 'open', 6),
    ('Blink naturally while looking at the camera', 'blink', 5),
    ('Get ready to close both eyes', 'prepare', 3),
    ('CLOSE for 2 seconds, count, then OPEN', 'closed_2a', 4),
    ('OPEN your eyes', 'open', 5),
    ('Get ready to close both eyes', 'prepare', 3),
    ('CLOSE for 3 seconds, count, then OPEN', 'closed_3a', 5),
    ('OPEN your eyes', 'open', 5),
    ('Get ready to close both eyes again', 'prepare', 3),
    ('CLOSE for 3 seconds, count, then OPEN', 'closed_3b', 5),
    ('OPEN your eyes', 'open', 5),
    ('Look slightly left and right', 'head_turn', 4),
    ('Look slightly downward', 'head_down', 3),
    ('Move your face completely out of view', 'face_away', 4),
    ('Return to the camera; eyes open', 'return', 6),
]


def phase_at(t):
    elapsed = 0.0
    for text, label, duration in PHASES:
        if t < elapsed + duration:
            return text, label, t - elapsed, elapsed + duration - t
        elapsed += duration
    return 'Sequence complete', 'complete', 0.0, 0.0


class Graph(QWidget):
    def __init__(self):
        super().__init__(); self.values = deque(maxlen=200); self.setMinimumHeight(110)

    def add(self, t, ear):
        self.values.append((t, ear)); self.update()

    def paintEvent(self, event):
        painter = QPainter(self); painter.fillRect(self.rect(), QColor('#101e2d'))
        w, h = self.width(), self.height(); threshold = .15; y_max = .5
        y = int(h - min(threshold, y_max) / y_max * (h - 20) - 10)
        painter.setPen(QPen(QColor('#f4bc58'), 1, Qt.DashLine)); painter.drawLine(0, y, w, y)
        painter.drawText(8, max(14, y - 3), 'EAR threshold 0.15')
        if len(self.values) < 2: return
        tmax = self.values[-1][0]; tmin = max(0., tmax - 10.)
        painter.setPen(QPen(QColor('#5ad0c8'), 2)); prev = None
        for t, ear in self.values:
            if t < tmin or ear is None:
                prev = None; continue
            x = int((t-tmin)/10 * max(1, w-1)); y = int(h - min(max(ear, 0), y_max)/y_max*(h-20)-10)
            if prev is not None: painter.drawLine(prev[0], prev[1], x, y)
            prev = (x, y)


class EyeDiagnostic(QMainWindow):
    def __init__(self, camera, long_side, csv_path):
        super().__init__(); self.camera = camera; self.long_side = long_side; self.csv_path = csv_path
        self.lock = threading.Lock(); self.stop_event = threading.Event(); self.started = threading.Event()
        self.latest = None; self.error = None; self.finished = False; self.rows = []
        self.origin = None; self.last_id = -1; self.last_phase = None; self.marker_active = False; self.marker_closed = False; self.worker = threading.Thread(target=self.run_capture, daemon=True)
        self.setWindowTitle('DriveGuard eye diagnostic — stationary operator test'); self.resize(1280, 760)
        self.setStyleSheet('QWidget {background:#101926;color:#edf4fa;font: 16px sans-serif;} QPushButton {background:#285768;padding:12px;}')
        root=QWidget(); self.setCentralWidget(root); layout=QVBoxLayout(root)
        self.prompt=QLabel('Initializing camera and model…'); self.prompt.setStyleSheet('font-size:24px;font-weight:bold;color:#ffe49a'); layout.addWidget(self.prompt)
        row=QHBoxLayout(); layout.addLayout(row,1)
        self.video=QLabel('Camera initializing'); self.video.setAlignment(Qt.AlignCenter); self.video.setMinimumSize(640,360); row.addWidget(self.video,3)
        self.metrics=QLabel('Waiting for frames'); self.metrics.setAlignment(Qt.AlignTop); self.metrics.setWordWrap(True); row.addWidget(self.metrics,2)
        self.graph=Graph(); layout.addWidget(self.graph)
        self.button=QPushButton('Start guided sequence when ready'); self.button.setEnabled(False); self.button.clicked.connect(self.start_sequence); layout.addWidget(self.button)
        self.marker_hint=QLabel('Optional: hold SPACE only while both eyes are closed; release when open. Keep this window focused.')
        layout.addWidget(self.marker_hint)
        self.setFocusPolicy(Qt.StrongFocus)
        self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(80); self.worker.start()

    def start_sequence(self):
        if self.started.is_set(): return
        self.origin = time.monotonic(); self.started.set(); self.button.setEnabled(False); self.setFocus()

    def run_capture(self):
        cap = pipeline = None
        try:
            pipeline = Pipeline(ROOT / 'module_1/models/face_landmarker.task', session='eye-diagnostic', long_side=self.long_side)
            cap = cv2.VideoCapture(self.camera)
            if not cap.isOpened(): raise RuntimeError('Could not open camera')
            cap.set(cv2.CAP_PROP_FRAME_WIDTH,640); cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
            origin=time.monotonic(); previous=None; frame_id=0; session_started=False
            while not self.stop_event.is_set():
                ok, frame=cap.read(); acquired=time.monotonic()
                if not ok or frame is None: raise RuntimeError('Camera read failed')
                if self.started.is_set() and not session_started:
                    # Discard pre-start SG2/SG4/SG5 state and restart the detector.
                    pipeline.close()
                    pipeline = Pipeline(ROOT / 'module_1/models/face_landmarker.task', session='eye-diagnostic', long_side=self.long_side)
                    origin=time.monotonic(); previous=None; frame_id=0; session_started=True
                    with self.lock: self.latest=None
                    continue
                result=pipeline.process(frame, frame_id, round((acquired-origin)*1000))
                result['frame']=frame; result['host_time']=acquired
                result['fps']=None if previous is None or acquired<=previous else 1/(acquired-previous)
                previous=acquired
                if self.started.is_set():
                    elapsed=acquired-self.origin
                    _,label,phase_s,_=phase_at(elapsed)
                    eye=result['eye']; face=result['face']; d=result['decision'] or {}; v=result['temporal'] or {}
                    box=face.get('face_bbox_xyxy')
                    self.rows.append({'elapsed_s':round(elapsed,3),'phase':label,'phase_s':round(phase_s,3),
                        'manual_marker':('closed' if self.marker_closed else 'open') if self.marker_active else 'unmarked',
                        'face_status':face['status'],'eye_valid':eye['eye_valid'],'left_ear':eye.get('left_ear'),
                        'right_ear':eye.get('right_ear'),'ear':eye.get('ear'),'threshold':.15,
                        'raw_eye_state':eye['ear_eye_state'],'filtered_eye_state':eye['eye_state'],
                        'closure_s':eye.get('closure_duration_sec'),'face_width':box[2]-box[0] if box else None,
                        'face_height':box[3]-box[1] if box else None,'width':frame.shape[1], 'height':frame.shape[0],
                        'model_long_side':self.long_side,'sg4_closure_s':v.get('eye_closure_s'),
                        'decision_state':d.get('driver_state'),'decision_status':d.get('status'),
                        'decision_reason':d.get('reason'),'inference_ms':face['inference_ms']})
                    if label == 'complete': self.finished = True; self.stop_event.set()
                with self.lock: self.latest=result
                frame_id+=1
        except Exception as exc:
            self.error=f'{type(exc).__name__}: {exc}'
        finally:
            if cap is not None: cap.release()
            if pipeline is not None: pipeline.close()

    def refresh(self):
        if self.error:
            self.prompt.setText('Diagnostic stopped: ' + self.error); return
        with self.lock: result=self.latest
        if result is None: return
        if not self.started.is_set():
            self.prompt.setText('Camera ready. Sit stationary in view, then press Start. No video is saved.')
            self.button.setEnabled(True)
        else:
            text,label,_,remaining=phase_at(time.monotonic()-self.origin)
            self.prompt.setText(f'{text}  •  {remaining:.1f} s' if label!='complete' else text)
            if label != self.last_phase:
                QApplication.beep(); self.last_phase = label
        face,eye=result['face'],result['eye']; d=result['decision'] or {}; vector=result['temporal'] or {}
        frame=result['frame'].copy(); box=face.get('face_bbox_xyxy'); h,w=frame.shape[:2]
        if box: cv2.rectangle(frame,tuple(box[:2]),tuple(box[2:]),(90,220,130),2)
        points=face.get('landmarks_xy_normalized',[])
        if len(points)==478:
            for indices in (LEFT_EYE,RIGHT_EYE):
                for idx in indices:
                    x,y=points[idx]; xy=(int(x*w),int(y*h)); cv2.circle(frame,xy,3,(70,210,255),-1)
                    cv2.putText(frame,str(idx),(xy[0]+2,xy[1]-3),cv2.FONT_HERSHEY_SIMPLEX,.3,(255,255,255),1,cv2.LINE_AA)
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB); image=QImage(rgb.data,w,h,rgb.strides[0],QImage.Format_RGB888).copy()
        self.video.setPixmap(QPixmap.fromImage(image).scaled(self.video.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation))
        def fmt(v): return 'N/A' if v is None else f'{v:.3f}'
        self.metrics.setText(f"Left EAR: {fmt(eye.get('left_ear'))}\nRight EAR: {fmt(eye.get('right_ear'))}\nCombined EAR: {fmt(eye.get('ear'))}\nThreshold: 0.150\nRaw: {eye['ear_eye_state']}\nFiltered: {eye['eye_state']}\nEye valid: {eye['eye_valid']}\nClosure: {fmt(eye.get('closure_duration_sec'))} s\nFace: {face['status']}\nFace box: {box}\nCamera: {w}×{h}\nModel long side: {self.long_side}\nFPS (instantaneous): {fmt(result['fps'])}\nSG4 closure: {fmt(vector.get('eye_closure_s'))} s\nDecision: {d.get('driver_state','N/A')} / {d.get('status','N/A')}\nReason: {d.get('reason','N/A')}")
        if result['face']['frame_id'] != self.last_id:
            self.graph.add(result['host_time']-(self.origin if self.origin else result['host_time']), eye.get('ear')); self.last_id=result['face']['frame_id']
        if self.finished:
            self.timer.stop()
            try:
                self.write_output()
                self.prompt.setText('Sequence complete. No video was saved.' + (' Numerical output saved locally.' if self.csv_path else ''))
                print('DIAGNOSTIC_COMPLETE',flush=True)
            except (OSError, ValueError) as exc:
                self.prompt.setText('Sequence complete, but numerical output could not be saved: ' + str(exc))
                print('OUTPUT_ERROR', exc, file=sys.stderr, flush=True)

    def write_output(self):
        if not self.csv_path or not self.rows: return
        path=Path(self.csv_path).expanduser().resolve()
        if path.is_relative_to(ROOT): raise ValueError('Numerical operator measurements must be outside the repository')
        path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(self.rows[0]));writer.writeheader();writer.writerows(self.rows)
        print('Numerical measurements:',path, 'rows:',len(self.rows),flush=True)

    def keyPressEvent(self,event):
        if event.key() == Qt.Key_Space and not event.isAutoRepeat() and self.started.is_set():
            self.marker_active = True; self.marker_closed = True
            self.marker_hint.setText('Manual marker: CLOSED — release SPACE when your eyes reopen')
        else: super().keyPressEvent(event)

    def keyReleaseEvent(self,event):
        if event.key() == Qt.Key_Space and not event.isAutoRepeat():
            self.marker_closed = False
            self.marker_hint.setText('Manual marker: OPEN — hold SPACE only while eyes are closed')
        else: super().keyReleaseEvent(event)

    def focusOutEvent(self,event):
        self.marker_active = False; self.marker_closed = False
        super().focusOutEvent(event)

    def closeEvent(self,event):
        self.stop_event.set(); self.worker.join(3)
        if self.started.is_set() and not self.finished:
            try: self.write_output()
            except (OSError,ValueError) as exc: print('Could not save diagnostic:',exc,file=sys.stderr)
        event.accept()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--camera',type=int,default=0); parser.add_argument('--long-side',type=int,choices=(256,320,480,640),default=256)
    parser.add_argument('--csv',help='Optional private numeric output outside the repository; file must not already exist')
    args=parser.parse_args()
    if args.csv and Path(args.csv).expanduser().resolve().is_relative_to(ROOT): parser.error('CSV must be outside the repository')
    app=QApplication(sys.argv); window=EyeDiagnostic(args.camera,args.long_side,args.csv); window.show(); return app.exec()

if __name__ == '__main__': raise SystemExit(main())
