# CS-477 SG-1 Face and Landmark Detection

**Students:** Muhammad Bilal Maqbool (470990) , Muhammad Sharjeel Hanif (455543) 
**Project stream:** B - Driver Drowsiness Monitoring
**Sub-group:** SG-1 - Driver Face and Landmark Detection

This folder contains the runnable SG-1 module, its Week 5 experiment evidence and its midterm hardening work. It compares MediaPipe Face Landmarker configurations on the *same video frames*, writes validated detection/landmark outputs, records latency and coverage, and can calculate box agreement against reference boxes.

For a complete explanation with system diagrams, frame-processing flow, normalization, interface, metric definitions, results, and limitations, start with [`docs/SG1_DEEP_DIVE.md`](docs/SG1_DEEP_DIVE.md). The hands-on presentation/demo script is [`docs/SG1_DEMO_AND_EXPLANATION.md`](docs/SG1_DEMO_AND_EXPLANATION.md), and the course-rubric audit is [`docs/SG1_EVALUATION_CHECKLIST.md`](docs/SG1_EVALUATION_CHECKLIST.md).

For the current midterm rerun, use [`docs/MIDTERM_DEMO.md`](docs/MIDTERM_DEMO.md), [`docs/MIDTERM_REAL_VIDEO_RESULTS.md`](docs/MIDTERM_REAL_VIDEO_RESULTS.md), and [`docs/MIDTERM_PRESENTATION.md`](docs/MIDTERM_PRESENTATION.md).

For a live on-screen preview, open [`SG1-Live-Demo.code-workspace`](SG1-Live-Demo.code-workspace) in VS Code and select **SG-1: Live webcam** or **SG-1: Downloaded video fallback** in Run and Debug. The setup, double-click launchers, and troubleshooting steps are in [`docs/VSCODE_LIVE_DEMO.md`](docs/VSCODE_LIVE_DEMO.md).

## Documentation map

Start with [`docs/README.md`](docs/README.md). It links the technical specifications, real execution flow, concise methodology, draft interface contract, integration handoff, test plan, status, decisions, and team dependencies.

Important current state:

- The verified local environment uses Python 3.12.14, MediaPipe 0.10.35, OpenCV 4.11.0.86, and NumPy 1.26.4.
- `requirements-lock.txt` records the exact working package set.
- The V1 interface in `docs/INTERFACE_CONTRACT.md` is still a draft.
- SG-2 and SG-3 must accept the contract before it is called frozen.
- The 192 px configuration remains provisional until broader and Jetson testing.
- The detector, runtime validator, JSON Schema and tracked fixtures now implement the same V1 field set.
- The local automated suite passed 60 tests on 2026-10-27, including live-preview, evaluator input validation and pooled-summary checks. Check the current branch's CI status after any later change.

## Video dataset: NITYMED

The driver videos used in the SG-1 experiments come from **NITYMED (Night-Time Yawning–Microsleep–Eyeblink–Driver Distraction)**.

- **Original source and access instructions:** [ESDA Lab NITYMED dataset page](https://datasets.esdalab.ece.uop.gr/). Use **Access Dataset** and select the **FULL** files to match our 1920 × 1080 inputs.
- **Alternative access:** [NITYMED on Kaggle, published by Nikos Petrellis](https://www.kaggle.com/datasets/nikospetrellis/nitymed). Check the downloaded resolution and file hashes before treating another copy as the same input.
- **Local provenance check:** the retained download metadata for `P10427801_na.mp4` and `P1043061_na.mp4` identifies the official `datasets.esdalab.ece.uop.gr` download service as their source.

### Exact SG-1 evaluation subset

We processed the following five MP4 clips at **1920 × 1080, 25 FPS**, totalling **2,932 frames** (approximately 117.3 seconds):

| Video | Frames |
|---|---:|
| `P10427801_na.mp4` | 600 |
| `P1043061_na.mp4` | 720 |
| `P1043079_na.mp4` | 577 |
| `P1043080_na.mp4` | 560 |
| `P1043128_na.mp4` | 475 |

The [input manifest](results/midterm_real_20261027/input_manifest.csv) records the exact file hashes, dimensions and frame counts. The [complete-video report](docs/MIDTERM_REAL_VIDEO_RESULTS.md) describes the comparison procedure. These clips are a small subset of NITYMED, not the full dataset.

### Credibility and appropriate interpretation

NITYMED has identifiable academic provenance: the original dataset page is hosted on the University of the Peloponnese's ESDA Lab domain and names researcher Nikos Petrellis. Independent published driver-monitoring studies use it, including [Florez et al., Applied Sciences (2023)](https://www.mdpi.com/2076-3417/13/13/7849) and [Florez et al., Sensors (2024)](https://www.mdpi.com/1424-8220/24/19/6261). Its in-car nighttime footage is relevant to our intended operating conditions. This supports its use for an academic prototype and preliminary comparison.

Dataset credibility does not establish our model's accuracy. Our five clips cover limited conditions, neighbouring frames are correlated, and the experiment does not establish generalization to new drivers, daytime scenes, cameras or deployment hardware. Our SG-1 copy has no independently verified landmark-point ground truth. The existing 20 face-box references are AI-assisted estimates awaiting independent human review. Face-return coverage and FPS therefore establish observed availability and speed; they do not validate landmark accuracy or drowsiness classification.

The original dataset page lists Creative Commons Attribution and requests citation of the associated research. Follow its current attribution and access terms when using the data, and verify redistribution terms before republishing footage. Cite the dataset and the selected research directly in the report rather than treating a Kaggle mirror as the original source.


## Headline results

| Configuration | Coverage | Mean inference | End-to-end desktop FPS | 20-frame box F1 |
|---|---:|---:|---:|---:|
| Baseline, 256 px / 0.50 | 99.966% | 8.249 ms | 77.081 | 0.85 |
| Lower thresholds, 256 px / 0.35 | 99.966% | 8.132 ms | 78.362 | 0.85 |
| Lower resolution, 192 px / 0.50 | 99.966% | 6.274 ms | 92.193 | 0.85 |

These historical results cover five mostly nighttime clips (2,932 frames) and 20 provisional boxes estimated by an AI assistant and not independently reviewed. Face coverage is returned-face availability; it does not verify the correct driver or landmark accuracy. The 192 px setting is a provisional speed candidate, not a final accuracy or Jetson decision. The current midterm rerun and its separate timing protocol are documented in [`docs/MIDTERM_REAL_VIDEO_RESULTS.md`](docs/MIDTERM_REAL_VIDEO_RESULTS.md). Keep source videos, annotated face videos, and model binaries local.

## Visual input/output example

Each panel below shows an input frame from a sample driver-facing clip with the **MediaPipe output overlaid**: the green rectangle is the landmark-derived face ROI and the yellow dots are the predicted facial landmarks. This is a qualitative demonstration of what SG-1 emits, not the manual ground-truth label. The frame is both the input image and the annotated output view; the full original video is not included.

![SG-1 sample inputs with MediaPipe face-box and landmark outputs overlaid](results/downloaded_samples/qualitative_review.png)

See [`docs/INPUT_OUTPUT_EXAMPLE.md`](docs/INPUT_OUTPUT_EXAMPLE.md) for exactly what is being shown and how to reproduce it locally. The video frames contain visible people and this repository is public; do not add additional source footage or face overlays without confirming permission to publish them.

## SG-1 processing idea and algorithm choices

| Stage | What the code does | Method / tool |
|---|---|---|
| Read frame | Reads each sampled video frame and its timestamp. | OpenCV `VideoCapture` |
| Resize | Scales the frame to the selected long-side resolution while preserving aspect ratio. | OpenCV `resize`, area interpolation |
| Detect face and landmarks | Runs the same pretrained face detector and landmark model for all variants. | MediaPipe Face Landmarker; one primary driver face |
| Build face ROI | Uses min/max landmark coordinates to create a face bounding rectangle. | NumPy; box is landmark-derived |
| Preserve interface | Emits frame ID, timestamp, dimensions, box, normalized landmark points and status. | JSON Lines; stable SG-1 output schema |
| Compare settings | Runs baseline, threshold and input-resolution variants over the same video. | Controlled parameter study |
| Measure speed and coverage | Calculates face coverage, latency percentiles, approximate inference FPS and end-to-end throughput. | Python timing + CSV summary |
| Score box agreement | Matches predicted face rectangles with reference boxes using IoU >= 0.50. | Provisional precision, recall, F1 and paired overlap mismatches |

**Week 5 alternatives:** baseline 256 px / 0.50 thresholds; lower acceptance thresholds 0.35 at 256 px; and lower input resolution 192 px / 0.50 thresholds. This provides one baseline plus two meaningful alternatives while keeping the model, clip and frame sampling fixed. A later study can add a different detector, but its outputs should be compared using the same labeled frames and interface.

## What the Week 5 experiment compares

`configs/experiment.json` defines three configurations using the same MediaPipe model:

1. Baseline: 256 px input, 0.50 face/presence/tracking thresholds.
2. Lower threshold: 256 px input, 0.35 thresholds. This tests whether a lower acceptance threshold improves coverage at the cost of false detections.
3. Lower resolution: 192 px input, 0.50 thresholds. This tests the speed/reliability trade-off.

These are controlled configuration comparisons, not three separate trained models. All configurations process the same source clip. Change/add a configuration in the JSON file for a different threshold or resolution study.

## Setup (Windows PowerShell)

Open PowerShell in this folder and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe scripts\download_model.py
```

The lock file includes the schema-test dependency and was used for the 2026-10-27 Windows validation. To use the shorter `python` commands below, activate the environment with `.\.venv\Scripts\Activate.ps1`, or replace `python` with `.\.venv\Scripts\python.exe`.

If PowerShell blocks virtual-environment activation, run the environment's Python directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe scripts\download_model.py
.\.venv\Scripts\python.exe scripts\verify_setup.py --smoke-model
```

Python 3.12 is used in the recorded Windows runs. If the `py` launcher does not find Python, use the full path to a Python 3.12 interpreter to create `.venv`, or install Python 3.12 first. If the project `.venv` is already set up, use its `Scripts\python.exe` directly without activation. Desktop wheels are not necessarily compatible with Jetson ARM64.

## Capture a test clip from your camera

If you do not already have an approved driver-facing clip, record a short clip (for example, 30 seconds) with your webcam or the group's camera:

```powershell
python scripts\capture_video.py --camera 0 --duration 30 --output data\videos\driver_sample.mp4
```

Keep the same recorded clip for every configuration. Include consented examples with the face near/far, looking slightly left/right, glasses if available, and partial occlusion. Do not put personal footage in a public repository.

The complete local run is then:

```powershell
python scripts\run_experiment.py --input data\videos\driver_sample.mp4 --save-video
```

## Run the experiment

Place an approved driver-facing video in `data/videos/` (this directory is ignored by Git), then run:

```powershell
python scripts\run_experiment.py --input data\videos\your_clip.mp4
```

To also create annotated videos:

```powershell
python scripts\run_experiment.py --input data\videos\your_clip.mp4 --save-video
```

Results go to `results/<clip-name>/`:

- `comparison.csv`: one row per configuration, with frames, face coverage, mean/p95 inference latency, approximate processed FPS, and landmark jitter proxy.
- `predictions_<config>.jsonl`: per-frame SG-1 outputs (face box, normalized landmarks, timestamps and status).
- `failures_<config>.csv`: frames where no face was returned, for targeted failure review.
- `annotated_<config>.mp4`: optional visualization.
- `run_metadata.json`: source, frame size/rate, configuration and model details.

`face_coverage` is the share of processed frames in which the model returned a face. It is a useful reliability indicator, but **it is not precision or recall**. The jitter figure measures normalized face-center changes across adjacent detected frames; actual driver movement contributes to it, so interpret it as a stability proxy rather than landmark accuracy. Generated per-frame landmark JSONL and videos are excluded from Git; aggregate comparison/box metrics can be committed after checking that they contain no private paths or personal data.

## Precision / recall with labeled face boxes

For detection accuracy, annotate frames from the same video. Create a CSV with one row per sampled frame:

```csv
frame_idx,x1,y1,x2,y2
0,410,88,832,612
30,415,91,830,610
60,420,94,828,606
```

Coordinates are pixel values in the original video frame. Use an empty box row such as `30,,,,` when no face should be visible. The evaluator uses one primary driver face per frame and IoU matching (default 0.5). Annotate a representative mix of near/far, head pose, glasses, occlusion, and lighting. A spreadsheet or CVAT/Label Studio export can be converted to this format.

Run:

```powershell
python scripts\evaluate_boxes.py --predictions results\your_clip\predictions_baseline.jsonl --labels data\labels\your_clip_boxes.csv
```

Repeat for each predictions file and compare precision, recall, F1, false positives and missed faces. Do not compare accuracy from differently sampled frames.

## SG-1 output interface

Each JSONL line contains a result for one frame. This abbreviated illustration shows only two points; it is not a valid 478-point fixture. Use [`../interfaces/examples/sg1_v1_ok.json`](../interfaces/examples/sg1_v1_ok.json) for a complete valid record:

```json
{
  "schema_version": "sg1.v1",
  "frame_id": 0,
  "timestamp_ms": 0,
  "image_width": 1280,
  "image_height": 720,
  "status": "OK",
  "face_bbox_xyxy": [410, 88, 832, 612],
  "landmarks_xy_normalized": [[0.42, 0.25], [0.43, 0.24]],
  "landmark_count": 478,
  "landmark_topology": "mediapipe_face_landmarker_478",
  "detection_confidence": null,
  "config_name": "baseline",
  "inference_ms": 6.27
}
```

MediaPipe's Face Landmarker task returns landmarks, but its high-level result does not expose a per-face detection confidence. The configured confidence values are minimum acceptance thresholds, not observed scores. Therefore `detection_confidence` is `null`; downstream SG-2/SG-3 must not interpret the threshold as a measured confidence. Missing-face outputs use `status: NO_FACE`, a null box, and an empty landmark list. The interface retains frame IDs/timestamps for downstream synchronization.

The normative draft is [`docs/INTERFACE_CONTRACT.md`](docs/INTERFACE_CONTRACT.md). The machine schema and fixtures are documented in [`../interfaces/README.md`](../interfaces/README.md). Validate a saved JSON or JSONL stream with `scripts/validate_output.py`.

## Week 5 decision record

The historical comparison is recorded in `docs/WEEK5_EXPERIMENT_RECORD.md`; its 20 AI-assisted reference boxes and review limitations are described in `docs/MANUAL_ANNOTATION_PROTOCOL.md`. The primary and backup configuration rationale is in `docs/MIDTERM_METHOD_DECISION.md`. The 192 px recommendation is provisional: it performed similarly against this small reference set and was faster on this desktop, but broader accuracy remains unverified.

The historical 100-frame presentation explanation is in `docs/SG1_DEMO_AND_EXPLANATION.md`; its private video outputs are not distributed. A reproducible generated fallback is documented in `docs/MIDTERM_DEMO.md`, with its non-sensitive aggregate table under `results/midterm_demo/comparison.csv`. The official SG-1 criterion/rubric status is in `docs/SG1_EVALUATION_CHECKLIST.md`.

To repeat the comparison on the same local downloads in PowerShell:

```powershell
Get-ChildItem "$env:USERPROFILE\Downloads\P104*_na.mp4" | ForEach-Object {
    python scripts\run_experiment.py `
      --input $_.FullName `
      --output-dir "results\downloaded_samples\$($_.BaseName)"
}
```

## Current limitations

- Only one primary face is configured (`num_faces=1`), as expected for a driver camera.
- Landmarks are returned in normalized coordinates; the face box is the enclosing rectangle of those landmarks, not an independent detector box.
- Current box precision/recall/F1 are agreement against only 20 AI-assisted, independently unreviewed face-box estimates; no landmark positions or no-face negatives were labeled.
- The single-face output can select a passenger or other face; frame coverage does not prove correct driver selection.
- Desktop results do not establish Jetson speed. Repeat the same experiment on Jetson and record its power mode, JetPack version and `tegrastats` observations before claiming embedded performance.
- The model is a general face landmark model, not a safety-certified driver-monitoring component.

## Source and license

The implementation uses Google's MediaPipe Face Landmarker task and its published model bundle. Review MediaPipe's current model card and license before redistribution or public demonstrations. The official Python guide is linked from the course report/README references.

Official references: [MediaPipe Face Landmarker Python guide](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/python), [MediaPipe Face Landmarker model overview](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker), [NVIDIA Jetson Orin Nano JetPack setup](https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/latest/setup_jetpack.html), and [NVIDIA tegrastats guide](https://docs.nvidia.com/jetson/archives/r36.4.3/DeveloperGuide/AT/JetsonLinuxDevelopmentTools.html).
