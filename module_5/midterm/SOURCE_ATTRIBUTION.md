# SG5 source attribution and AI disclosure

Required by the post-midterm advisory: every use of AI-generated code and
every open-source source is named here.

## AI tools used

| When | Tool | Used for | Files |
| --- | --- | --- | --- |
| Week 5 (Oct 2026) | ChatGPT (OpenAI), Claude (Anthropic) | Code assistance: drafting, debugging and explaining the A/B/C decision methods, synthetic-data generator and plots | `module_5/SG5_drowsiness_decision/` |
| Midterm integration (Oct 2026) | ChatGPT (OpenAI), Claude (Anthropic) | Code assistance: decision engine, subgroup adapters, evaluation, tests and documentation | `module_5/midterm/` |
| Post-midterm package (Nov 2026) | Claude (Anthropic) | Planning the submission, drafting this package's documentation, the `code/` entry-point wrappers and the replay visualisation in the demo video | `module_5/midterm/code/`, `README_mid_evaluation.md` header, `demo_link.md`, this file, the submission section of `module_5/README.md` |

All AI-assisted output was reviewed, run and tested by the subgroup members
(Rafed Aftab, Filza Umar), who are responsible for it.

## Team code reused by SG5

| Component | Owner | Used as |
| --- | --- | --- |
| SG1 face landmark extraction (`module_1/`) | SG1 | Landmark input for the pipeline |
| SG2 EAR eye-state method (`module_2/`) | SG2 | Eye open/closed state |
| SG3 mouth geometry and yawn thresholds (`module_3/`) | SG3 | Reused inside SG5's causal `sg3_adapter.py`, pending owner review |
| SG4 `TemporalEngine`, branch `saman` (`module_4/`) | SG4 | Temporal PERCLOS / closure / blink / yawn measurements |
| SG6 handoff consumer (`embedded_6/sg5_handoff/`) | SG6 / SG5 | Validates SG5 output and maps it to alert requests |

Pinned revisions are recorded in [`integration/sg5_midterm_sources.json`](../../integration/sg5_midterm_sources.json).

## Open-source software, models and methods

| Source | Licence | Use in SG5 |
| --- | --- | --- |
| [Google MediaPipe Face Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker) | Apache 2.0 | Pretrained face landmarks (via SG1) |
| [OpenCV](https://opencv.org/) | Apache 2.0 | Video I/O and annotation |
| [NumPy](https://numpy.org/), [SciPy](https://scipy.org/), [Matplotlib](https://matplotlib.org/), [PyYAML](https://pyyaml.org/), [jsonschema](https://python-jsonschema.readthedocs.io/) | BSD / MIT / PSF-style | Numerics, plots, SG4 config, contract validation |
| Soukupová & Čech, "Real-Time Eye Blink Detection using Facial Landmarks", CVWW 2016 | Paper | Eye aspect ratio (EAR) definition used by SG2 |
| [e-candeloro/Driver-State-Detection](https://github.com/e-candeloro/Driver-State-Detection) | MIT | Design reference for time-based PERCLOS / closure logic (method C idea); no code copied |
| [akshaybahadur21/Drowsiness_Detection](https://github.com/akshaybahadur21/Drowsiness_Detection) | MIT | Design reference for a simple EAR + threshold rule (method A idea); no code copied |

<!-- TODO: confirm "no code copied" for both GitHub references; if any code was copied, name the file. -->
