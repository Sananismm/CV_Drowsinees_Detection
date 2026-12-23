"""One-session composition of the maintained SG1–SG5 implementations."""
import json
import os
import sys
from pathlib import Path

# MediaPipe imports matplotlib; do not initialize a GUI backend on the worker.
os.environ.setdefault('MPLBACKEND', 'Agg')

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'module_1' / 'scripts'))


class Pipeline:
    def __init__(self, model, session='driveguard', *, long_side=256, eye_calibration=None):
        from sg1_detector import DetectorConfig, SG1FaceLandmarkDetector
        from module_2.processor import SG2Processor
        from module_5.midterm.sg3_adapter import YawnAdapter
        from module_5.midterm.sg4_bridge import SG4Bridge
        from module_5.midterm.engine import DecisionEngine, CONFIGURATIONS
        from module_1.scripts.download_model import verify_model
        if not verify_model(Path(model)):
            raise ValueError('Face Landmarker model missing or checksum invalid; run module_1/scripts/download_model.py')
        if type(long_side) is not int or not 128 <= long_side <= 1024:
            raise ValueError('landmark input long side must be an integer between 128 and 1024')
        eye_config=json.loads((ROOT / 'module_2/final_method.json').read_text())['selected']
        if eye_calibration is None:
            self.eyes = SG2Processor(method_config=eye_config)
        else:
            from .eye_calibration import CalibratedClassifier
            eye_config=dict(eye_config, name='EAR_calibrated_v1')
            self.eyes = SG2Processor(method_config=eye_config, threshold=eye_calibration.close_threshold,
                                      classification_filter=CalibratedClassifier(eye_calibration))
        self.mouth = YawnAdapter()
        self.temporal = SG4Bridge()
        self.decision = DecisionEngine(CONFIGURATIONS['stable_c'], session_id=session)
        self.detector = SG1FaceLandmarkDetector(Path(model), DetectorConfig('driveguard', long_side, .5, .5, .5))
        self.last_decision = None
        self.last_vector = None

    def process(self, frame, frame_id, timestamp_ms):
        from module_2.adapters import to_sg4
        from module_5.midterm.sg4_bridge import synchronized_frame
        sg1 = self.detector.process(frame, frame_id, timestamp_ms)
        eye, _, _ = self.eyes.process(sg1, frame, frame_id=frame_id, timestamp_sec=sg1['timestamp_ms'] / 1000)
        cue = to_sg4(eye)
        mouth = self.mouth.step(sg1)
        vector = self.temporal.push(synchronized_frame(sg1, cue, mouth))
        if vector is not None:
            self.last_vector = vector
            self.last_decision = self.decision.step(vector)
        return dict(face=sg1, eye=cue, mouth=mouth, temporal=self.last_vector, decision=self.last_decision, decision_updated=vector is not None)

    def close(self):
        try:
            self.eyes.flush()
        finally:
            self.detector.close()
