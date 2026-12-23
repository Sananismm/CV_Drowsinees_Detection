"""Background capture and inference with independently polled delivery watchdog."""
import threading
import time
import traceback
import uuid
from collections import deque
from pathlib import Path
from embedded_6.sg5_handoff.consume import DeliveryWatchdog
from .pipeline import Pipeline, ROOT
from .services.history import History


class CaptureUnavailable(Exception):
    pass


class Runtime:
    def __init__(self, source=0, model=None, *, width=640, height=480, calibration=None, calibration_frame_size=None):
        self.source = source
        self.width, self.height = width, height
        self.calibration = calibration
        self.calibration_frame_size = calibration_frame_size
        self.model = Path(model or ROOT / 'module_1/models/face_landmarker.task')
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.fault = 'Initializing'
        self.watchdog = DeliveryWatchdog(timeout_s=1.0)
        self.worker = self.monitor = None
        self.delivery_fault = True
        self.history_error = None
        self.session_id = None

    def start(self):
        if self.worker and self.worker.is_alive():
            raise RuntimeError('Runtime is already running')
        self.stop_event.clear()
        self.monitor = threading.Thread(target=self._watch, name='driveguard-watchdog', daemon=True)
        self.monitor.start()
        self.worker = threading.Thread(target=self._run, name='driveguard-inference', daemon=True)
        self.worker.start()

    def _fault(self, message):
        with self.lock:
            self.fault = message
            self.latest = None
            self.delivery_fault = True

    def _run(self):
        import cv2
        live = isinstance(self.source, int)
        while not self.stop_event.is_set():
            capture = pipeline = history = None
            session_id = uuid.uuid4().hex
            retry = False
            try:
                capture = cv2.VideoCapture(self.source)
                if not capture.isOpened():
                    raise CaptureUnavailable('Cannot open camera; retrying' if live else 'Cannot open video')
                if live:
                    capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
                    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
                fps = capture.get(cv2.CAP_PROP_FPS)
                if not live and fps <= 0:
                    raise RuntimeError('Video FPS unavailable; cannot establish timestamps')
                if self.calibration is None:
                    pipeline = Pipeline(self.model, session=session_id)
                else:
                    pipeline = Pipeline(self.model, session=session_id, eye_calibration=self.calibration)
                self.session_id = session_id
                try:
                    history = History()
                    history.start(session_id, 'camera' if live else 'video')
                    self.history_error = None
                except Exception as exc:
                    self.history_error = f'{type(exc).__name__}: {exc}'
                    if history is not None: history.close()
                    history = None
                with self.lock:
                    self.watchdog = DeliveryWatchdog(timeout_s=1.0)
                    self.delivery_fault = True
                origin = time.monotonic()
                frame_id = 0
                last_event = None
                completions = deque(maxlen=60)
                while not self.stop_event.is_set():
                    ok, frame = capture.read()
                    acquired = time.monotonic()
                    if not ok or frame is None:
                        if live and self.calibration is not None:
                            self._fault('Camera disconnected; calibrated monitoring stopped. Restart and verify the driver before reusing calibration.')
                        else:
                            self._fault('Camera disconnected; retrying' if live else 'Video ended')
                        if history:
                            try: history.record(session_id, {'status': 'STALE', 'reason': self.fault})
                            except Exception as exc: self.history_error = f'{type(exc).__name__}: {exc}'
                        retry = live and self.calibration is None
                        break
                    if self.calibration is not None and (frame.shape[1], frame.shape[0]) != self.calibration_frame_size:
                        raise RuntimeError('Camera resolution changed; calibrated eye mode cannot be trusted')
                    source_ms = round((acquired - origin) * 1000) if live else round(frame_id * 1000 / fps)
                    if not live:
                        delay = frame_id / fps - (time.monotonic() - origin)
                        if delay > 0 and self.stop_event.wait(delay): break
                    result = pipeline.process(frame, frame_id, source_ms)
                    decision = result['decision']
                    if history and result['decision_updated']:
                        key = (decision['driver_state'], decision['status'])
                        if key != last_event or decision['alert_event']:
                            try:
                                history.record(session_id, decision)
                                last_event = key
                            except Exception as exc:
                                self.history_error = f'{type(exc).__name__}: {exc}'
                                history.close(); history = None
                    result['frame'] = frame
                    result['acquired_at'] = acquired
                    result['completed_at'] = time.monotonic()
                    completions.append(result['completed_at'])
                    elapsed = completions[-1] - completions[0]
                    result['processed_fps'] = (len(completions) - 1) / elapsed if len(completions) > 1 and elapsed > 0 else None
                    with self.lock:
                        self.latest = result
                        if result['decision_updated']:
                            self.watchdog.observe(decision, now_s=result['completed_at'])
                        self.fault = None
                    frame_id += 1
            except CaptureUnavailable as exc:
                self._fault(str(exc))
                retry = live
            except Exception as exc:
                self._fault(f'{type(exc).__name__}: {exc}')
                traceback.print_exc()
            finally:
                if capture is not None: capture.release()
                if pipeline is not None: pipeline.close()
                if history is not None:
                    try: history.finish(session_id)
                    finally: history.close()
            if not retry or self.stop_event.wait(1.0):
                break

    def _watch(self):
        while not self.stop_event.wait(0.1):
            with self.lock:
                self.delivery_fault = self.watchdog.poll() is not None

    def snapshot(self):
        with self.lock:
            stale = self.watchdog.poll() if self.delivery_fault else None
            return self.latest, self.fault, stale

    def stop(self, timeout=3):
        self.stop_event.set()
        if self.worker: self.worker.join(timeout)
        if self.monitor: self.monitor.join(timeout)
        return not ((self.worker and self.worker.is_alive()) or (self.monitor and self.monitor.is_alive()))
