#!/usr/bin/env python3
"""Short camera benchmark; stores aggregate timings only, never frames or landmarks."""
import argparse
import json
import math
import statistics
import time
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
from app.pipeline import Pipeline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--camera', type=int, default=0)
    parser.add_argument('--frames', type=int, default=100)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.frames < 1: parser.error('--frames must be positive')
    pipeline = Pipeline('module_1/models/face_landmarker.task')
    capture = cv2.VideoCapture(args.camera)
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640); capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    inference, end_to_end, faces = [], [], 0
    origin = time.monotonic()
    try:
        if not capture.isOpened(): raise RuntimeError('camera could not be opened')
        for i in range(args.frames):
            ok, frame = capture.read(); acquired = time.monotonic()
            if not ok or frame is None: raise RuntimeError(f'capture failed at frame {i}')
            result = pipeline.process(frame, i, round((acquired - origin) * 1000))
            inference.append(result['face']['inference_ms'])
            end_to_end.append((time.monotonic() - acquired) * 1000)
            faces += result['face']['status'] == 'OK'
        elapsed = time.monotonic() - origin
        sorted_times = sorted(inference)
        data = {'frames': len(inference), 'face_present_frames': faces, 'resolution': [frame.shape[1], frame.shape[0]],
                'elapsed_seconds': elapsed, 'capture_and_processing_fps': len(inference) / elapsed,
                'mean_sg1_ms': statistics.mean(inference), 'median_sg1_ms': statistics.median(inference),
                'p95_sg1_ms': sorted_times[math.ceil(.95 * len(sorted_times))-1],
                'mean_acquisition_return_to_decision_ms': statistics.mean(end_to_end),
                'scope': 'Live camera; acquisition-return to pipeline completion excludes camera exposure, display, and hardware alert. No accuracy measurement.',
                'frames_or_landmarks_saved': False}
        Path(args.output).write_text(json.dumps(data, indent=2) + '\n')
        print(json.dumps(data, indent=2))
    finally:
        capture.release(); pipeline.close()


if __name__ == '__main__': main()
