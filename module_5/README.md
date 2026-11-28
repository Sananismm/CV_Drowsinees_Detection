# SG5 Drowsiness Decision and Alert Logic

**Team G1-D2** · **Rafed Aftab 457967** · **Filza Umar 464340**

SG5 converts SG4 temporal eye and yawn measurements into `NORMAL`, `WARNING` or
`DROWSY`, then supplies explicit, status-aware requests for SG6. It does not
train a model. The midterm package connects the available SG1, SG2, SG3 and SG4
work instead of substituting generated predictions for upstream processing.

## Start here

- [Midterm setup and integration](midterm/README.md)
- [Commands to run in the viva](midterm/scripts.md)
- [Explanation and examiner questions](midterm/VIVA_GUIDE.md)
- [Midterm evidence report](midterm/report/SG5_Midterm_Report.pdf)
- [SG6 consumer and hardware handoff](../embedded_6/sg5_handoff/README.md)

Run commands from the **repository root**, not this module folder. The midterm
README contains the reproducible setup and the short offline demonstration.

## Two deliberately separate implementations

| Folder | Role |
| --- | --- |
| `SG5_drowsiness_decision/` | Preserved Week 5 A, B and C comparison, its original synthetic drives and recorded outputs. |
| `midterm/` | Deployable decision core, real subgroup adapters, headless evaluation, replay/video runners, regression tests and the report. |

The primary midterm method is robust C: weighted evidence with smoothing,
hysteresis, validated timing and an eye-closure override. A remains the simple
backup. C is not the accuracy winner; its use is a provisional engineering
choice, with the measured trade-offs documented in the report.

The new `sg5.sg6.v2` status contract is **proposed for review**, not silently
declared an approved replacement for V1. The exact legacy SG6 three-field
payload is available only for usable observations. SG3 geometry and the native
hard-state availability adapter also require the relevant owners' acceptance.
Jetson deployment, GPIO operation and real-driver accuracy are not established
by the PC demonstrations.

## Post-midterm submission

Where each item of the post-midterm advisory lives:

| Advisory item | Location |
| --- | --- |
| Primary and backup algorithm with reason | [Selected algorithms](#selected-algorithms-and-reason) below |
| README presented at the midterm evaluation | [midterm/README_mid_evaluation.md](midterm/README_mid_evaluation.md) |
| Executable code, run commands, packages | [midterm/code/](midterm/code/README.md), [requirements.txt](midterm/code/requirements.txt) |
| Latency / FPS | [midterm/latency.md](midterm/latency.md): about 23 ms per frame for the whole pipeline on a Ryzen 5 4500U laptop (≈ 43 FPS), under 0.1 ms for SG5, and 1.3 s from microsleep onset to DROWSY |
| Demo video | [midterm/demo_link.md](midterm/demo_link.md) |
| AI-generated and open-source code | [midterm/SOURCE_ATTRIBUTION.md](midterm/SOURCE_ATTRIBUTION.md), summarised below |
| Project board | [Team project board](https://github.com/users/Sananismm/projects/2) |

### Selected algorithms and reason

| Role | Method | Reason |
| --- | --- | --- |
| Primary | Robust C: weighted PERCLOS, eye-closure, long-blink and yawn evidence with smoothing, hysteresis and an eye-closure override | Detected both labelled drowsy episodes, uses real time instead of frame counts, and handles face loss and stale input explicitly instead of guessing a state |
| Backup | A: fixed thresholds on the same SG4 fields | Simplest rule to explain and verify; also detected both episodes, so it is a safe fallback if C misbehaves on the Jetson |

B had the highest sample accuracy (75.2%) but missed one of the two drowsy
episodes, which is the failure that matters for a driver, so it was not selected.

The thresholds of both C and A are anchored to drowsiness physiology
(PERCLOS 0.075 / 0.15, long blinks ≥ 0.5 s, microsleep override 1.5 s, yawning
never enough on its own). Reasons and sources: [midterm/DECISION_RATIONALE.md](midterm/DECISION_RATIONALE.md).

### AI-generated and open-source code

- **AI tools:** ChatGPT (OpenAI) and Claude (Anthropic) were used for code assistance. All AI-assisted code was reviewed, run and tested by the subgroup members. The table in [SOURCE_ATTRIBUTION.md](midterm/SOURCE_ATTRIBUTION.md#ai-tools-used) lists which files each tool helped with.
- **Open source:** MediaPipe Face Landmarker (Apache 2.0), OpenCV, NumPy, SciPy, Matplotlib, PyYAML, jsonschema; EAR from Soukupová & Čech (CVWW 2016); design references [e-candeloro/Driver-State-Detection](https://github.com/e-candeloro/Driver-State-Detection) and [akshaybahadur21/Drowsiness_Detection](https://github.com/akshaybahadur21/Drowsiness_Detection) (both MIT).
