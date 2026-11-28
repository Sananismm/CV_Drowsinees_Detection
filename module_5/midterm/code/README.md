# SG5 executable code

Entry points for the SG5 drowsiness decision module, in the layout the
post-midterm advisory asks for. Each `run_*.py` is a thin wrapper: the
implementation lives one level up in `module_5/midterm/` so the existing
package imports, tests and viva commands keep working unchanged.

| Script | Runs | Needs |
| --- | --- | --- |
| `run_demo.py` | Real SG4 `TemporalEngine` on a scripted scenario → SG5 decisions → SG6 stream | numpy, PyYAML, jsonschema |
| `run_pipeline.py` | SG1 landmarks → SG2 EAR → SG3 adapter → SG4 → SG5 on a saved video or camera | full `requirements.txt` + SG1 model |
| `run_evaluate.py` | A / B / C controlled comparison on the two labelled synthetic drives | numpy, matplotlib |
| `run_tests.py` | The 99-test SG5 regression suite | numpy, PyYAML, jsonschema |
| `benchmark.py` | SG5, SG4+SG5 and per-stage pipeline latency plus detection delay → `results/latency/latency.json` (see [../latency.md](../latency.md)) | stdlib; numpy, PyYAML, jsonschema for the SG4 part |

## Setup (Windows, Python 3.11, from the repository root)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r module_5/midterm/code/requirements.txt
.\.venv\Scripts\python.exe module_1/scripts/download_model.py
```

The model download is only needed for `run_pipeline.py`. Nothing is trained.

## Run commands

Run from the repository root so the relative output paths below land in the
repository.

```powershell
# 1. Deterministic integration demo (no camera, no model)
.\.venv\Scripts\python.exe module_5/midterm/code/run_demo.py --scenario drowsy --output module_5/midterm/results/demo_drowsy
.\.venv\Scripts\python.exe embedded_6/sg5_handoff/consume.py --input module_5/midterm/results/demo_drowsy/sg6_stream.jsonl --events-only

# Other scenarios: alert, face_lost, noisy, yawns_nods
.\.venv\Scripts\python.exe module_5/midterm/code/run_demo.py --scenario face_lost --output module_5/midterm/results/demo_face_lost

# 2. Full vision pipeline on a saved video (add --show for a preview window)
.\.venv\Scripts\python.exe module_5/midterm/code/run_pipeline.py --video module_1/data/videos/driver_sample_01.mp4 --output module_5/midterm/results/video01 --annotated

# 3. Optional live camera (operator must choose this explicitly)
.\.venv\Scripts\python.exe module_5/midterm/code/run_pipeline.py --camera 0 --show --output module_5/midterm/results/camera_demo

# 4. Controlled comparison of methods A, B, C with plots
.\.venv\Scripts\python.exe module_5/midterm/code/run_evaluate.py --plot

# 5. Regression tests
.\.venv\Scripts\python.exe module_5/midterm/code/run_tests.py

# 6. Latency and detection delay (run step 2 first to include pipeline stages)
.\.venv\Scripts\python.exe module_5/midterm/code/benchmark.py
```

The original module commands (`python -m module_5.midterm.demo ...`) in
[`../README.md`](../README.md) and [`../scripts.md`](../scripts.md) still work.

## Selected algorithms

- **Primary: robust method C.** Weighted evidence from PERCLOS, ongoing eye
  closure, long blinks and yawns, with exponential smoothing, entry/exit
  hysteresis, time-based confirmation and a prolonged eye-closure override.
- **Backup: method A.** Transparent fixed thresholds on the same SG4 fields.

See [`../../README.md`](../../README.md) for the reason for this choice.
