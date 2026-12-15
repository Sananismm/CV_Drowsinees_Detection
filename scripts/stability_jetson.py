#!/usr/bin/env python3
"""Run a bounded live stability probe without saving frames or landmarks."""
import argparse
import json
import os
import resource
import signal
import statistics
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
from app.pipeline import Pipeline

stop = False

def interrupt(*args):
    global stop
    stop = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=int, default=1800)
    parser.add_argument('--camera', type=int, default=0)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.seconds < 1: parser.error('seconds must be positive')
    signal.signal(signal.SIGINT, interrupt); signal.signal(signal.SIGTERM, interrupt)
    pipeline = Pipeline('module_1/models/face_landmarker.task')
    camera = cv2.VideoCapture(args.camera)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640); camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    origin = time.monotonic(); cpu = time.process_time(); frames = 0; total_ms = 0; max_ms = 0
    start_rss = int(Path('/proc/self/statm').read_text().split()[1]) * os.sysconf('SC_PAGE_SIZE')
    error = None
    try:
        if not camera.isOpened(): raise RuntimeError('Camera could not be opened')
        while not stop and time.monotonic() - origin < args.seconds:
            ok, frame = camera.read(); captured = time.monotonic()
            if not ok: raise RuntimeError('Camera read failed')
            result = pipeline.process(frame, frames, round((captured-origin)*1000))
            latency = result['face']['inference_ms']; total_ms += latency; max_ms = max(max_ms, latency)
            frames += 1
    except Exception as exc:
        error = f'{type(exc).__name__}: {exc}'
    finally:
        camera.release(); pipeline.close()
    elapsed = time.monotonic() - origin
    data = {'requested_seconds': args.seconds, 'elapsed_seconds': elapsed, 'frames': frames,
            'fps_including_capture': frames/elapsed if elapsed else None,
            'mean_sg1_ms': total_ms/frames if frames else None, 'max_sg1_ms': max_ms if frames else None,
            'process_cpu_seconds': time.process_time()-cpu,
            'initial_rss_bytes': start_rss, 'final_rss_bytes': int(Path('/proc/self/statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE'),
            'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'error': error, 'interrupted': stop,
            'scope': 'Live capture and SG1-SG5 inference; no GUI or physical alert; no frames or landmarks saved. RSS includes Python and native libraries.'}
    Path(args.output).write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps(data, indent=2), flush=True)
    return 1 if error else 0

if __name__ == '__main__': raise SystemExit(main())
