# module_3 – Yawn / Facial-Cue Detection (Stream B)

**Members:** Saad Ahmed Butt, Abdul Moeed

## Selected algorithms and reason
**Primary – MediaPipe FaceLandmarker + 3-gap MAR + hysteresis (0.50 start / 0.45 hold) + 1.5 s duration.**
Using three vertical gaps divided by mouth width is less sensitive to landmark jitter than one gap.
Hysteresis stops a real yawn from being split by small MAR dips. The 1.5 s rule rejects speech
and short mouth movements. It runs on CPU with no training, which suits Jetson deployment.

**Backup – single-gap MAR (landmarks 13/14) with a fixed N-frame persistence check.**
It is simpler and cheaper, and does not depend on tuning a hold threshold. It is less robust, so it is the fallback if the primary is too slow on Jetson.

## AI-generated / open-source code disclosure
| Item | Source |
|---|---|
| MediaPipe FaceLandmarker and `face_landmarker.task` model | Open source (Apache 2.0): https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker |
| OpenCV, NumPy, pandas | Open source |
| `yawn_simulation_eval.py`, `yawn_webcam_live.py`, `yawn_video_offline.py` | AI-assisted: written with help from Claude (Anthropic) and ChatGPT (OpenAI). Reviewed and tested by the team. |

## Contents
- `midterm/` – required midterm package (README, code, latency, demo video)
