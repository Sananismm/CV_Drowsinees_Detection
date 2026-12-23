"""SG-3 offline yawn detection on a video file (final Week-8 pipeline).

MAR = mean of 3 vertical lip gaps / mouth width (MediaPipe FaceLandmarker).
Yawn rule: MAR >= START_THRESHOLD to start, mouth stays open while
MAR >= HOLD_THRESHOLD, open for >= YAWN_DURATION seconds.
Also measures per-frame latency and FPS and writes latency_measured.md.

Run:  python yawn_video_offline.py input.mp4 [--out out.mp4] [--csv out.csv]
"""
import argparse
import math
import os
import time
import urllib.request

import cv2
import mediapipe as mp
import numpy as np
import pandas as pd
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

START_THRESHOLD = 0.50
HOLD_THRESHOLD = 0.45
YAWN_DURATION = 1.5
MODEL_PATH = "face_landmarker.task"
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/face_landmarker/"
             "face_landmarker/float16/1/face_landmarker.task")


def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def calculate_mar(lm):
    width = distance(lm[61], lm[291])
    if width < 1e-6:
        return np.nan
    gaps = [distance(lm[13], lm[14]), distance(lm[82], lm[87]),
            distance(lm[312], lm[317])]
    return sum(gaps) / (3 * width)


def find_yawn_events(mar, fps, start_thr=START_THRESHOLD,
                     hold_thr=HOLD_THRESHOLD, min_dur=YAWN_DURATION):
    """Return list of (start_idx, end_idx) mouth openings that qualify as yawns."""
    active = np.isfinite(mar) & (mar >= hold_thr)
    events, start = [], None
    for i in range(len(active) + 1):
        is_open = active[i] if i < len(active) else False
        if is_open and start is None:
            start = i
        elif not is_open and start is not None:
            end = i - 1
            dur = (end - start + 1) / fps
            if dur >= min_dur and np.nanmax(mar[start:end + 1]) >= start_thr:
                events.append((start, end))
            start = None
    return events


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", default="yawn_output.mp4")
    ap.add_argument("--csv", default="yawn_results.csv")
    ap.add_argument("--latency-md", default="latency_measured.md")
    args = ap.parse_args()

    if not os.path.exists(MODEL_PATH):
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    detector = vision.FaceLandmarker.create_from_options(
        vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO, num_faces=1))

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit("Could not open video")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not np.isfinite(fps) or fps <= 0:
        fps = 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # Pass 1: landmarks -> MAR per frame, time each frame
    frames_mar, infer_ms, total_ms = [], [], []
    wall0 = time.perf_counter()
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t0 = time.perf_counter()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts = int(len(frames_mar) * 1000 / fps)
        t1 = time.perf_counter()
        res = detector.detect_for_video(img, ts)
        t2 = time.perf_counter()
        mar = np.nan
        if res.face_landmarks:
            mar = calculate_mar(res.face_landmarks[0])
        t3 = time.perf_counter()
        frames_mar.append(mar)
        infer_ms.append((t2 - t1) * 1000)
        total_ms.append((t3 - t0) * 1000)
    wall = time.perf_counter() - wall0
    cap.release()
    detector.close()

    mar = np.array(frames_mar)
    events = find_yawn_events(mar, fps)
    confirm_off = int(np.ceil(YAWN_DURATION * fps)) - 1

    # Pass 2: annotate video
    cap = cv2.VideoCapture(args.video)
    out = cv2.VideoWriter(args.out, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    rows, count = [], 0
    for i in range(len(mar)):
        ok, frame = cap.read()
        if not ok:
            break
        if any(i == s + confirm_off for s, _ in events):
            count += 1
        is_yawn = any(s + confirm_off <= i <= e for s, e in events)
        opening = np.isfinite(mar[i]) and mar[i] >= HOLD_THRESHOLD
        status, color = (("YAWN DETECTED", (0, 0, 255)) if is_yawn else
                         ("Checking open mouth", (0, 255, 255)) if opening else
                         ("No yawn", (0, 255, 0)))
        txt = f"MAR: {mar[i]:.3f}" if np.isfinite(mar[i]) else "MAR: N/A"
        cv2.putText(frame, txt, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        cv2.putText(frame, status, (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(frame, f"Yawn Count: {count}", (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        out.write(frame)
        rows.append({"frame": i, "time_seconds": round(i / fps, 3), "MAR": mar[i],
                     "yawn_detected": int(is_yawn), "yawn_count": count})
    cap.release()
    out.release()
    pd.DataFrame(rows).to_csv(args.csv, index=False)

    t = np.array(total_ms)
    inf = np.array(infer_ms)
    md = f"""# Measured latency (this machine)

Video: {os.path.basename(args.video)} ({w}x{h}, {len(mar)} frames, {fps:.1f} FPS source)

| Metric | Value |
|---|---|
| Landmark inference (detect_for_video), mean | {inf.mean():.2f} ms |
| Per-frame total (convert + inference + MAR), mean | {t.mean():.2f} ms |
| Per-frame total, median / p95 | {np.median(t):.2f} / {np.percentile(t, 95):.2f} ms |
| Processing FPS (1 / mean total) | {1000 / t.mean():.1f} FPS |
| Wall-clock FPS (incl. video decode) | {len(mar) / wall:.1f} FPS |
| Yawn events found | {len(events)} |
"""
    open(args.latency_md, "w").write(md)
    print(md)
    for n, (s, e) in enumerate(events, 1):
        print(f"Yawn {n}: {s / fps:.2f}s to {e / fps:.2f}s")


if __name__ == "__main__":
    main()
