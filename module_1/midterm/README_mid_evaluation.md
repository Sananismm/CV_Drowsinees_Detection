# SG-1 midterm submission record

Updated 16 December 2026. Group 1 — Driver Drowsiness Monitoring; SG-1 — Driver Face & Landmark Detection. Members: Muhammad Bilal Maqbool (470990), Sharjeel Hanif (455543).

This record packages existing demonstrated work in the requested submission format. The existing implementation, measurements, status files and project-board states are preserved. It was assembled after the midterm; it is not represented as an unchanged copy of the README shown to the examiner. Historical working explanations remain in [MIDTERM_PRESENTATION](../docs/MIDTERM_PRESENTATION.md) and [MIDTERM_REAL_VIDEO_RESULTS](../docs/MIDTERM_REAL_VIDEO_RESULTS.md).

## Submission map

| Required item | Evidence and current status |
|---|---|
| Subgroup folder/branch | `module_1/` on `sg1`; executable primary and independent backup below |
| Primary and backup selection | Algorithm rationale below; [matched measurements](../results/fallback_20261028/aggregate_comparison.csv) |
| Project board with owners/status/blockers | [Existing team board](https://github.com/users/Sananismm/projects/2); [existing task register](../docs/TASKS.md). Task states and owners are preserved by this packaging update |
| `midterm/README_mid_evaluation.md` | This submission record; historical presentation provenance disclosed above |
| Executable code, commands, packages | [code/README.md](code/README.md), [run.py](code/run.py), [requirements.txt](code/requirements.txt), [backup source](code/fallback/) |
| Measured latency/FPS | [latency.md](latency.md), with dated runs and timing boundaries |
| Short demonstration video | [demo_video.mp4](demo_video.mp4), [provenance and reproduction](demo_link.md). Edited from retained October annotated outputs; exact correspondence to a video shown during assessment is not independently recorded |
| AI/open-source disclosure | [ATTRIBUTION.md](ATTRIBUTION.md); disclosure also in the module README |
| Demo email | [Prepared submission instructions](EMAIL_SUBMISSION.md). Sending/delivery has not been verified; no email was sent by this update |

## Module role and algorithm

```mermaid
flowchart LR
    A[Camera or decoded BGR video frame] --> B[Resize with preserved aspect ratio]
    B --> C[Convert BGR to RGB]
    C --> D[MediaPipe Face Landmarker: VIDEO mode]
    D --> E{Face landmarks returned?}
    E -->|Yes| F[478 normalized x/y points and pixel bounding box]
    E -->|No| G[NO_FACE: null box and empty points]
    F --> H[Validated SG1 V1 packet: frame ID and timestamp]
    G --> H
    H --> I[SG2 eye processing and SG3 mouth processing]
```

Primary: **pretrained MediaPipe Tasks Face Landmarker**, single-face VIDEO mode, desktop `lower_resolution` preset: long side 192 pixels, detection/presence/tracking thresholds all 0.50. It supplies the eye and mouth geometry required downstream, supports temporal tracking and has lower measured desktop cost than our independent backup. We do not train the pretrained neural models ourselves. The chosen setting remains provisional for unseen conditions; the newer integrated Jetson composition uses 256 pixels and must not be called a validation of the 192-pixel setting.

Configuration comparison: 256/0.50 baseline, 256/0.35 lower threshold, 192/0.50 lower resolution. The threshold experiment changes all three confidence settings together. These are three configurations of one model, not three independently developed algorithms. A threshold is an acceptance setting, not the measured confidence of each returned landmark; the primary API exposes no per-face detector confidence in our result, so that field is null.

Same-model operational alternative: 256/0.50. It provides more input pixels but is not an independently validated robustness fix.

Independent backup: **OpenCV DNN SSD ResNet-10 face detector + dlib 68-point ensemble-of-regression-trees predictor**. BGR input becomes a 300×300 DNN blob with mean subtraction; the highest-confidence valid face above 0.50 is passed to the grayscale dlib predictor. It removes dependence on the MediaPipe model but was slower and returned fewer faces in the matched desktop run. Its source, downloader and demo are now in [code/fallback](code/fallback/). It is a separately invoked alternative, not automatic failover. A `dlib_ibug_68_zero_based` result is not interchangeable with MediaPipe's 478-point topology: downstream eye/mouth indices require an adapter and owner acceptance.

## Input/output V1

Input: nonempty BGR `HxWx3` frame, monotonically ordered source frame ID and timestamp in milliseconds. Normalization uses original frame dimensions: pixel x = normalized x × width; pixel y = normalized y × height. This preserves coordinate meaning across input sizes; it does not improve accuracy by itself.

Primary output fields include `schema_version`, `frame_id`, `timestamp_ms`, image dimensions, `landmark_topology`, `status`, `face_bbox_xyxy`, `landmarks_xy_normalized`, `landmark_count`, `config_name`, `detection_confidence` and `inference_ms`. `OK` contains 478 points; `NO_FACE` contains null box, zero count and empty points. The bounding box is derived from landmark extrema. [Contract](../docs/INTERFACE_CONTRACT.md), [schema](../../interfaces/sg1_v1.schema.json), [real/no-face fixtures](../../interfaces/examples/), and [canonical code](../scripts/sg1_detector.py) define the exact fields. MediaPipe-required monotonic timestamps may be advanced by 1 ms when duplicate source timestamps occur.

SG-1 produces face geometry. Eye closure, yawn classification and driver-state decisions belong to the downstream subgroups. Geometry availability does not establish correct eye state or drowsiness.

## Dataset and validation scope

Source: [NITYMED official academic page](https://datasets.esdalab.ece.uop.gr/), submitted by Nikos Petrellis. The source describes nighttime dashboard recordings in moving cars and permits research use with attribution/citation. Our subset is five 1920×1080, 25 FPS clips totalling 2,932 frames, not the entire dataset. [Original-name manifest](../results/midterm_real_20261027/input_manifest.csv) and [renamed-clip manifest](../../evaluation/final_clip_labels/input_manifest.csv) record file hashes. Match by SHA-256, not assumed filename order.

The [current reference package](../../evaluation/final_clip_labels/README.md) contains 25 face-present frames and one black/no-face frame. At IoU >= 0.50, committed scores report 25 true positives and no false positives/negatives for each configuration. These boxes were made by AI visual review, await independent human review and use footage already seen during development. This is **provisional pilot box agreement**, not independently validated 100% detector accuracy. The older 20-reference experiment reported F1 0.85 against a different provisional set; the new value does not establish an algorithm improvement.

No independently reviewed landmark-point ground truth, held-out driver evaluation or physiological drowsiness validation is claimed. Face-return coverage and FPS measure availability and speed. SG-1 needs face/landmark visual references; EEG/EOG/PVT would address downstream driver-state validation rather than face coordinates.

Next validation: two human reviewers inspect original pixels before predictions; document corrections/disagreements; freeze configuration and add previously unused difficult-condition clips with face and no-face examples; evaluate bounding boxes and separately measure selected eye/mouth landmark error normalized by a stated face-size measure. Keep uncertain/occluded points explicit.

## Demonstrated failures and limitations

- All primary configurations returned `NO_FACE` on the source's entirely black frame, `P1043079_na`, frame 576 (renamed `driver_sample_02`). That is appropriate handling of unusable input, not a visible-face miss.
- The independent backup additionally missed visible upward-head frames 218 and 219 of `P10427801_na`; retained failure observations require human confirmation.
- In five-image artificial perturbation checks, both methods returned faces on 5/5 original images, 0/5 after brightness ×0.10, 0/5 after face-box blackout, and 1/5 after 101×101 Gaussian blur. These are small synthetic failure probes, not population robustness estimates. [Stress evidence](../results/fallback_20261028/stress_summary.csv).
- One selected face is not proof of driver identity: passenger selection, occlusion, extreme pose, unseen lighting and precise eyelid/mouth localization require further checks.
- Later system eye-closure failures do not alone locate the fault in SG1 versus SG2; inspect geometry and classification together. This package does not claim the integrated alert problem is resolved.

## Reproducibility and acceptance

Run commands and package versions are in [code/README.md](code/README.md). Historical SG1 tests numbered 60; current main CI also exercises the shared canonical SG1 code, but does not independently validate these annotations. See [latency.md](latency.md) for exact timing scope. Interface-owner acceptance, human label review and rehearsal are pending rather than implied by implementation or passing tests.

AI assistance: OpenAI ChatGPT/Codex was used to generate/edit implementation, tests, documents and provisional visual annotations. MediaPipe, OpenCV, dlib, their pretrained assets and third-party binary provenance are disclosed in [ATTRIBUTION.md](ATTRIBUTION.md). The members must review the code and be able to explain it; no claim of wholly original pretrained algorithms or independent human annotation is made.
