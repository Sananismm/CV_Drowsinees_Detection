"""Independent OpenCV SSD ResNet-10 + dlib 68-landmark inference."""
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'deps'))
import cv2
import dlib
import numpy as np

class DnnDlib68Detector:
    """One highest-confidence face per frame, without a driver identity claim.

    Coordinates and topology are explicitly different from MediaPipe's 478 mesh.
    The face box is the SSD detector box, clamped to the original frame; x2/y2
    are exclusive. Landmark positions are retained (not silently clipped).
    """
    def __init__(self, model_dir=ROOT / 'models', threshold=0.5):
        if not 0 < threshold <= 1:
            raise ValueError('threshold must be in (0,1]')
        model_dir = Path(model_dir)
        paths = [model_dir / name for name in ('deploy.prototxt', 'res10_300x300_ssd_iter_140000.caffemodel', 'shape_predictor_68_face_landmarks.dat')]
        for path in paths:
            if not path.is_file():
                raise FileNotFoundError(f'Missing model: {path}. Run download_models.py first.')
        self.threshold = float(threshold)
        self.net = cv2.dnn.readNetFromCaffe(str(paths[0]), str(paths[1]))
        self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
        self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
        self.predictor = dlib.shape_predictor(str(paths[2]))

    def close(self):
        self.net = None
        self.predictor = None

    def process(self, frame_bgr, frame_id, timestamp_ms):
        started = time.perf_counter()
        if not isinstance(frame_bgr, np.ndarray) or frame_bgr.dtype != np.uint8 or frame_bgr.ndim != 3 or frame_bgr.shape[2] != 3 or frame_bgr.size == 0:
            raise ValueError('frame_bgr must be a non-empty uint8 HxWx3 image')
        if not isinstance(frame_id, int) or isinstance(frame_id, bool) or frame_id < 0:
            raise ValueError('frame_id must be a non-negative integer')
        h, w = frame_bgr.shape[:2]
        blob = cv2.dnn.blobFromImage(frame_bgr, 1.0, (300, 300), (104.0, 177.0, 123.0), swapRB=False, crop=False)
        self.net.setInput(blob)
        detections = self.net.forward().reshape(-1, 7)
        candidates = []
        for detection in detections:
            score = float(detection[2])
            if not np.isfinite(detection).all() or score < self.threshold:
                continue
            raw = detection[3:7] * np.array([w, h, w, h], dtype=np.float32)
            x1 = max(0, min(w, int(np.floor(raw[0]))))
            y1 = max(0, min(h, int(np.floor(raw[1]))))
            x2 = max(0, min(w, int(np.ceil(raw[2]))))
            y2 = max(0, min(h, int(np.ceil(raw[3]))))
            if x2 > x1 and y2 > y1:
                candidates.append((score, [x1, y1, x2, y2]))
        output = {
            'schema_version': 'sg1.dlib68.v1',
            'frame_id': int(frame_id), 'timestamp_ms': int(timestamp_ms),
            'image_width': w, 'image_height': h,
            'config_name': 'opencv_dnn_dlib68',
            'landmark_topology': 'dlib_ibug_68_zero_based',
            'status': 'NO_FACE', 'face_bbox_xyxy': None,
            'landmarks_xy_normalized': [], 'landmark_count': 0,
            'detection_confidence': None, 'landmark_confidence': None,
        }
        if candidates:
            score, box = max(candidates, key=lambda item: item[0])
            x1, y1, x2, y2 = box
            gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
            shape = self.predictor(gray, dlib.rectangle(x1, y1, x2 - 1, y2 - 1))
            coords = [[round(shape.part(i).x / w, 6), round(shape.part(i).y / h, 6)] for i in range(shape.num_parts)]
            if shape.num_parts != 68:
                raise RuntimeError(f'Expected 68 points, got {shape.num_parts}')
            output.update(status='OK', face_bbox_xyxy=box, landmarks_xy_normalized=coords, landmark_count=68, detection_confidence=score)
        output['inference_ms'] = (time.perf_counter() - started) * 1000
        return output

def draw_result(frame, result):
    box = result['face_bbox_xyxy']
    if box is not None:
        x1, y1, x2, y2 = box
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 150, 20), 3)
        h, w = frame.shape[:2]
        for index, (x, y) in enumerate(result['landmarks_xy_normalized']):
            px, py = int(x * w), int(y * h)
            cv2.circle(frame, (px, py), 3, (60, 230, 120), -1)
            if result['landmark_count'] == 68:
                cv2.putText(frame, str(index), (px + 3, py - 3), cv2.FONT_HERSHEY_SIMPLEX, .27, (255, 255, 255), 1, cv2.LINE_AA)
        label = f"OpenCV DNN + dlib | {result['landmark_count']} points | SSD {result['detection_confidence']:.3f}"
    else:
        label = 'NO_FACE | no landmarks emitted'
    cv2.putText(frame, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, .85, (255, 255, 255), 2, cv2.LINE_AA)
    return frame
