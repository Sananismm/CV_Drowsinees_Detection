"""Explicit synthetic replay of maintained SG4/SG5; never uses camera or GPIO."""
import threading
import time
from pathlib import Path
from embedded_6.sg5_handoff.consume import DeliveryWatchdog
from module_5.midterm.demo import records
from module_5.midterm.engine import DecisionEngine
from module_5.midterm.sg4_bridge import iter_temporal
from .pipeline import ROOT


class DemoRuntime:
    def __init__(self, scenario, speed=4):
        if scenario not in ('alert', 'drowsy', 'face_lost', 'noisy', 'yawns_nods'):
            raise ValueError('Unknown demo scenario')
        if speed <= 0:
            raise ValueError('Demo speed must be positive')
        self.scenario, self.speed = scenario, speed
        self.stop_event = threading.Event(); self.lock = threading.Lock()
        self.watchdog = DeliveryWatchdog(1.0)
        self.worker = None; self.latest = None; self.fault = 'Initializing simulation'
        self.history_error = None

    def start(self):
        self.stop_event.clear()
        self.worker = threading.Thread(target=self._run, name='driveguard-demo', daemon=True)
        self.worker.start()

    def _run(self):
        import numpy as np
        import cv2
        engine = DecisionEngine(session_id='simulation-' + self.scenario)
        source = ROOT / 'interfaces/mocks' / (self.scenario + '.jsonl')
        started = time.monotonic()
        try:
            for index, vector in enumerate(iter_temporal(records(source), annotate_eye_valid=True)):
                delay = vector['time_s'] / self.speed - (time.monotonic() - started)
                if delay > 0 and self.stop_event.wait(delay): return
                if self.stop_event.is_set(): return
                decision = engine.step(vector)
                image = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(image, 'SIMULATION', (150, 235), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (160, 180, 190), 2, cv2.LINE_AA)
                cv2.putText(image, 'Synthetic cues - no camera', (160, 275), cv2.FONT_HERSHEY_SIMPLEX, .6, (120, 140, 155), 1, cv2.LINE_AA)
                result = {'face': {'frame_id': index, 'status': 'SIMULATED', 'inference_ms': None, 'face_bbox_xyxy': None},
                          'eye': {'eye_state': 'UNKNOWN', 'ear': None, 'left_ear': None, 'right_ear': None, 'closure_duration_sec': None},
                          'mouth': {'mar': None}, 'temporal': vector, 'decision': decision, 'frame': image}
                with self.lock:
                    self.latest = result; self.fault = None
                    self.watchdog.observe(decision)
            with self.lock: self.fault = 'Simulation complete'
        except Exception as exc:
            with self.lock: self.fault = f'Simulation error: {exc}'

    def snapshot(self):
        with self.lock:
            return self.latest, self.fault, self.watchdog.poll()

    def stop(self, timeout=3):
        self.stop_event.set()
        if self.worker: self.worker.join(timeout)
        return not (self.worker and self.worker.is_alive())
