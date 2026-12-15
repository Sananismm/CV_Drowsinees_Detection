"""Background inference with a latest-value mailbox and independent watchdog."""
import threading
import time
import traceback
from pathlib import Path
from embedded_6.sg5_handoff.consume import DeliveryWatchdog
from .pipeline import Pipeline, ROOT


class Runtime:
    def __init__(self, source=0, model=None):
        self.source = source
        self.model = Path(model or ROOT / 'module_1/models/face_landmarker.task')
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.fault = 'Initializing'
        self.watchdog = DeliveryWatchdog(timeout_s=1.0)
        self.worker = None

    def start(self):
        if self.worker and self.worker.is_alive():
            raise RuntimeError('Runtime is already running')
        self.stop_event.clear()
        self.worker = threading.Thread(target=self._run, name='driveguard-inference', daemon=True)
        self.worker.start()

    def _run(self):
        import cv2
        capture = pipeline = None
        try:
            pipeline = Pipeline(self.model)
            capture = cv2.VideoCapture(self.source)
            if not capture.isOpened():
                raise RuntimeError('Cannot open camera or video source')
            live = isinstance(self.source, int)
            if live:
                capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            fps = capture.get(cv2.CAP_PROP_FPS)
            if not live and fps <= 0:
                raise RuntimeError('Video FPS unavailable; cannot establish timestamps')
            origin = time.monotonic()
            frame_id = 0
            while not self.stop_event.is_set():
                ok, frame = capture.read()
                acquired = time.monotonic()
                if not ok or frame is None:
                    raise RuntimeError('Camera disconnected or video ended')
                source_ms = round((acquired - origin) * 1000) if live else round(frame_id * 1000 / fps)
                result = pipeline.process(frame, frame_id, source_ms)
                result['frame'] = frame
                result['acquired_at'] = acquired
                result['completed_at'] = time.monotonic()
                with self.lock:
                    self.latest = result
                    if result['decision_updated']:
                        self.watchdog.observe(result['decision'], now_s=result['completed_at'])
                    self.fault = None
                frame_id += 1
        except Exception as exc:
            with self.lock:
                self.fault = f'{type(exc).__name__}: {exc}'
            traceback.print_exc()
        finally:
            if capture is not None:
                capture.release()
            if pipeline is not None:
                pipeline.close()

    def snapshot(self):
        # GUI timer calls this independent of camera and inference progress.
        with self.lock:
            stale = self.watchdog.poll()
            return self.latest, self.fault, stale

    def stop(self, timeout=3):
        self.stop_event.set()
        if self.worker:
            self.worker.join(timeout)
            return not self.worker.is_alive()
        return True
