# Final evaluation reference labels

These annotations were created by AI visual review of the five raw SG1 recordings. The annotator inspected the original video pixels without model predictions and checked the boxes overlaid on the source frames. The eye labels use a frame-by-frame visual review with brightness-adjusted crops. The annotations are provisional pending independent human review. The recordings were previously used for SG1 development and demos. Treat the results as a pilot on these recordings.

## Match labels to video and predictions

Use the original `driver_sample_01.mp4` through `driver_sample_05.mp4` in `module_1/data/videos/`. The [input manifest](input_manifest.csv) gives the source SHA-256, frame count, dimensions and rate for each clip. The package contains the manifest and labels. The team should use its copies of the recordings to run the comparison.

`video_id` is the original filename stem. Join on `(video_id, frame_id)`. For SG1 JSONL that has only `frame_id`, take `video_id` from the input clip or containing run folder. Frames start at zero for each video. The originals run at 25 FPS, so `timestamp_ms = frame_id × 40`. Use the original frame ID after any stride or re-sampling. Windows and intervals use inclusive start and end frame IDs. The end timestamp is the timestamp of the last included frame.

## SG1 face boxes

[Face-box CSVs](face_boxes/) have `frame_idx,x1,y1,x2,y2`. `frame_idx` matches SG1's `frame_id`. Each box is in original 1920×1080 pixel coordinates and encloses the primary driver's face from the upper forehead to the chin. The annotation excludes the passenger, hair outside the face, ears and neck. There are five approximately evenly spaced face boxes per clip. The additional row for `driver_sample_02`, frame `576`, has four blank coordinates because the decoded source frame is fully black. The set contains **25 face frames and one no-face frame**. Frames absent from the CSVs are unlabeled.

Use intersection over union (IoU) ≥ 0.50 for a match. On the existing SG1 predictions, every configuration matched all 25 boxes at that threshold and returned no face on the black frame. See the [SG1 box scores](sg1_box_scores.csv). Report the scores with the frame count and the annotation provenance. Landmark-coordinate accuracy requires point annotations.

Run the existing evaluator for one clip from the repository root.

```powershell
.\module_1\.venv\Scripts\python.exe .\module_1\scripts\evaluate_boxes.py --predictions .\module_1\results\midterm_demo\driver_sample_01\predictions_lower_resolution.jsonl --labels .\evaluation\final_clip_labels\face_boxes\driver_sample_01_boxes.csv
```

## SG2 eye state

[Frame labels](eye_state_frames.csv) cover all **375 consecutive frames** of `driver_sample_01` from frame `0` through `374`, a 15-second segment. The [interval file](eye_state_intervals.csv) records the same labels as five runs.

| Label | Visual rule | Frames |
| --- | --- | ---: |
| `OPEN` | The visible eyelid opening is clearly greater than a near-closed slit. A clearly visible eye can establish `OPEN` when the other eye is in shadow. | 341 |
| `CLOSED` | The visible eyelids appear shut or nearly shut. This is a visual judgment from the source pixels. | 19 |
| `UNKNOWN` | The eyelid opening is ambiguous near a transition. | 15 |

For frame classification, score predictions on the 360 `OPEN` and `CLOSED` reference frames. Report prediction coverage and any prediction marked `UNKNOWN` on those frames. The near-closed core spans frames `296`–`314`. The adjoining ambiguous intervals leave the precise closure onset and reopening uncertain. Use the core for overlap checks and preserve the boundary uncertainty in duration or latency comparisons.

## SG4 10-second PERCLOS

[Rolling reference values](perclos_10s.csv) contain 126 complete trailing windows on `driver_sample_01`. Each contains 250 consecutive source frames and advances by one frame. The first ends at frame `249`. Compare against the same source clip and final included frame.

`perclos_fraction = closed_frames / valid_frames`. Here `valid_frames = window_frames - unknown_frames`. The CSV gives fractions from 0 to 1. Multiply by 100 when comparing against percentage output. Use aligned full windows and the same validity and closure rules. The visual `CLOSED` label approximates near-total closure. It was assigned without a calibrated eyelid measurement. Every clip is shorter than 30 seconds, so the 30-second window needs longer continuous footage.

## SG5 and SG6

SG5 can run on the footage as a qualitative alert demonstration. These annotations cover driver-face location and visible eye state. `NORMAL`, `WARNING` and `DROWSY` scores on real video require an independent driver-state reference. SG6 can use the manifest and frame IDs to verify alignment across modules and replay the verified no-face example at frame `576` of `driver_sample_02`.
