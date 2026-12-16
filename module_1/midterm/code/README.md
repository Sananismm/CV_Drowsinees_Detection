# Executable SG-1 submission

Open PowerShell at the **repository root**. The primary entry point delegates to the maintained `module_1/scripts/live_demo.py`; it does not duplicate detector logic. Clone the complete repository rather than downloading this directory alone. Python 3.12 is recommended for the recorded Windows setup.

```powershell
py -3.12 -m venv module_1\.venv
.\module_1\.venv\Scripts\python.exe -m pip install -r module_1\midterm\code\requirements.txt
.\module_1\.venv\Scripts\python.exe module_1\scripts\download_model.py
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\run.py --camera 0
```

If the environment already exists, reuse it and begin at the run command. Q/Esc exits. This preview saves no footage.

```powershell
# Real downloaded input; select a file actually present on your machine.
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\run.py --video "$env:USERPROFILE\Downloads\P10427801_na.mp4" --preset lower_resolution
# Noninteractive processing check; no camera required.
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\run.py --video "$env:USERPROFILE\Downloads\P10427801_na.mp4" --headless --max-frames 100
# Same-model alternative: more input pixels.
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\run.py --video "$env:USERPROFILE\Downloads\P10427801_na.mp4" --preset baseline
```

## Independent OpenCV DNN + dlib backup

The published fallback includes executable source and downloads model weights separately. It requires OpenCV/NumPy from the primary environment. The pinned `dlib-bin` wheel is a third-party Windows binary (CPython 3.12 Windows x64), installed locally under `fallback/deps`; it is not the official dlib source distribution and is not the Jetson deployment route. Other platforms need an appropriate reviewed dlib installation.

```powershell
.\module_1\.venv\Scripts\python.exe -m pip install --target module_1\midterm\code\fallback\deps --no-deps -r module_1\midterm\code\fallback\requirements-fallback.txt
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\fallback\download_models.py
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\fallback\demo.py --video "$env:USERPROFILE\Downloads\P10427801_na.mp4"
# Optional real-input check that writes a new prediction stream.
.\module_1\.venv\Scripts\python.exe module_1\midterm\code\fallback\demo.py --video "$env:USERPROFILE\Downloads\P10427801_na.mp4" --headless --max-frames 100 --output-jsonl "$env:TEMP\sg1_fallback_fresh.jsonl"
```

Choose a new JSONL filename if it exists. The backup emits 68-point `sg1.dlib68.v1` output; it cannot be passed directly to consumers of the 478-point MediaPipe topology. Models/binaries are excluded from Git. `download_models.py` records source URLs, sizes and observed hashes; upstream asset availability is external to this repository.

## Benchmark and evaluation commands

For all three primary configurations, model setup and full-run aggregation use the existing [documented procedure](../../docs/MIDTERM_REAL_VIDEO_RESULTS.md). Example from the repository root, using a **new** output directory:

```powershell
.\module_1\.venv\Scripts\python.exe module_1\scripts\run_experiment.py --input "$env:USERPROFILE\Downloads\P10427801_na.mp4" --output-dir module_1\results\submission_fresh
.\module_1\.venv\Scripts\python.exe module_1\scripts\verify_experiment.py module_1\results\submission_fresh
```

Full-frame predictions must be scored against the label CSV for the same hash-matched clip. The old 100-frame demos do not span the full annotation set. Example for renamed `driver_sample_01`, using a full prediction file produced for that input:

```powershell
.\module_1\.venv\Scripts\python.exe module_1\scripts\evaluate_boxes.py --predictions 'C:\path\to\full\predictions_lower_resolution.jsonl' --labels evaluation\final_clip_labels\face_boxes\driver_sample_01_boxes.csv
```

To run canonical SG1 tests, install `module_1/requirements-dev.txt` in the chosen environment, then run `python -m pytest module_1/tests -q`. Tests establish software behavior, not independent dataset accuracy.
