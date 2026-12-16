"""Run the independent fallback on a saved video or camera."""
import argparse
import json
from pathlib import Path
import time
from fallback_detector import DnnDlib68Detector, draw_result
import cv2

def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--video', type=Path)
    source.add_argument('--camera', type=int)
    p.add_argument('--max-frames', type=int, default=0)
    p.add_argument('--headless', action='store_true')
    p.add_argument('--output-jsonl', type=Path)
    args = p.parse_args()
    if args.video and not args.video.is_file():
        p.error(f'Video not found: {args.video}')
    if args.max_frames < 0:
        p.error('--max-frames must be non-negative')
    if args.camera is not None and args.camera < 0:
        p.error('--camera must be non-negative')
    if args.camera is not None and args.headless and not args.max_frames:
        p.error('headless camera requires --max-frames')
    if args.output_jsonl and args.output_jsonl.exists():
        p.error('Choose a new output JSONL file; existing files are preserved')
    cap = cv2.VideoCapture(str(args.video) if args.video else args.camera)
    if not cap.isOpened():
        p.error('Could not open input')
    detector = None
    stream = None
    count = faces = 0
    started = time.monotonic()
    try:
        detector = DnnDlib68Detector()
        fps = cap.get(cv2.CAP_PROP_FPS) if args.video else 0
        fps = fps if fps > 0 else 25
        if args.output_jsonl:
            stream = args.output_jsonl.open('x', encoding='utf-8')
        while not args.max_frames or count < args.max_frames:
            ok, frame = cap.read()
            if not ok:
                if count:
                    break
                raise RuntimeError('Could not read first frame')
            stamp = round(count * 1000 / fps) if args.video else round((time.monotonic() - started) * 1000)
            result = detector.process(frame, count, stamp)
            faces += result['status'] == 'OK'
            count += 1
            if stream:
                stream.write(json.dumps(result, separators=(',', ':')) + '\n')
            if not args.headless:
                preview = draw_result(frame.copy(), result)
                h, w = preview.shape[:2]
                cv2.imshow('SG-1 independent fallback: OpenCV DNN + dlib 68', cv2.resize(preview, (min(w, 1280), round(h * min(w, 1280) / w))))
                if cv2.waitKey(max(1, round(1000 / fps)) if args.video else 1) & 255 in (27, ord('q'), ord('Q')):
                    break
        print(json.dumps({'processed': count, 'faces': faces, 'no_face': count - faces}))
    finally:
        cap.release()
        if detector:
            detector.close()
        if stream:
            stream.close()
        if not args.headless:
            cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
