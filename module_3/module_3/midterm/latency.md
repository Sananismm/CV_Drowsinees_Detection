# SG-3 Latency / FPS (share with other subgroups)

Measured with `code/yawn_video_offline.py` on `CV_video_2.mp4` (640x480, 565 frames, 20 FPS source).
Machine: HP laptop, Intel Core CPU, Windows 11, **CPU only** (TensorFlow Lite XNNPACK delegate, no GPU).

| Metric | Value |
|---|---|
| Landmark inference (MediaPipe FaceLandmarker), mean | 6.60 ms |
| Per-frame total (colour convert + inference + MAR), mean | 6.76 ms |
| Per-frame total, median / p95 | 6.72 / 7.00 ms |
| Processing FPS (1 / mean total) | 147.9 FPS |
| Wall-clock FPS (including video decode) | 143.7 FPS |
| Yawn events found in test video | 5 |
| Jetson (Stage 2) | not yet measured |

## Notes for integration
- The yawn logic itself (threshold + duration check) costs about 0.0001 ms per frame, so almost all time is landmark inference.
- A yawn is confirmed only after the mouth stays open for **1.5 s**; this delay is by design and separate from compute latency.
- Yawns detected at: 1.05–3.65 s, 5.90–8.60 s, 10.00–13.15 s, 14.40–17.10 s, 18.75–21.45 s.
- Numbers are for an offline video loop; live webcam FPS is capped by the camera (about 20–30 FPS).
