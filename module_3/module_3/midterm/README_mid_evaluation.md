# SG-3 Midterm Evaluation – Yawn / Facial-Cue Detection

Updated submission recording: [SG3_Demo_Final.mp4](SG3_Demo_Final.mp4). Recorded driver footage with mouth geometry and yawn events. 577 frames, 23.08 s.

**Course:** CS-477 Computer Vision – SEECS CV Face-Off 2026
**Stream B:** Driver Drowsiness Monitoring System
**Subgroup:** SG-3  |  **Members:** Saad Ahmed Butt, Abdul Moeed

## 1. What SG-3 does
Detects yawning as a drowsiness cue from a driver's face video. The output of this
module is a per-frame Mouth Aspect Ratio (MAR), a yawn flag and a yawn count, passed to
the integration stage (see the V1 output schema in `code/yawn_simulation_eval.py`).

## 2. Algorithm shown in the evaluation
1. MediaPipe FaceLandmarker (Tasks API, `VIDEO` mode, 1 face) gives 478 face landmarks.
2. MAR = mean of three vertical lip gaps / mouth width
   - width: landmarks 61 – 291
   - gaps: 13–14, 82–87, 312–317
3. Yawn state machine (hysteresis + duration):
   - opening starts when `MAR >= 0.50` (START_THRESHOLD)
   - stays open while `MAR >= 0.45` (HOLD_THRESHOLD); closes only after a 0.20 s gap (live version)
   - a yawn is confirmed when the mouth stays open for `>= 1.5 s`; each yawn is counted once.

**Primary:** 3-gap MAR + start/hold thresholds + 1.5 s duration.
**Backup:** single-gap MAR (landmarks 13/14) + fixed N-frame persistence (Week 8 first version,
threshold 0.25, 10 frames). Reason for choice: see `../README.md`.

## 3. Experiments (summary)
| Stage | What was done | Finding |
|---|---|---|
| Week 5 (simulation) | Synthetic MAR, 4 threshold/persistence configs | 10-frame window removes speech spikes (0 FP) but loses yawn frames (recall 0.80); 15-frame at 0.60 is too strict (recall 0.52) |
| Week 8 (real video) | Real face landmarks on recorded video, MAR plot, hold-threshold sweep (0.45 / 0.43 / 0.40) | Single-gap MAR is noisy; 3-gap MAR with hysteresis keeps a yawn as one continuous event |
| Live demo | Laptop webcam, on-screen MAR, status and yawn count (`yawn_webcam_live.py`) | Shown in `demo_video.mp4`; speech/hand-over-mouth cases need discussion |

## 4. How to run
```bash
cd code
pip install -r requirements.txt
python yawn_webcam_live.py                 # live webcam, press Q to quit (Windows, uses CAP_DSHOW)
python yawn_video_offline.py input.mp4     # offline video + latency measurement
python yawn_simulation_eval.py             # Week-5 simulated threshold experiment
```
The `face_landmarker.task` model downloads automatically on first run.

## 5. Latency / FPS
See `latency.md`.

## 6. AI-generated / open-source code
See the disclosure table in `../README.md`.

## 7. Demo video
`demo_video.mp4` – live yawn detection on a laptop webcam (about 27 s).
