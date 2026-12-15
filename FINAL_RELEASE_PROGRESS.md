# DriveGuard release progress

Status: INCOMPLETE — do not merge to main or tag as a release until the acceptance gates in the project brief are met.

## Verified discovery
- Remote main fetched at a6f2e78571c3ae0e36f994a9c0c09de67f9bbda6; development branch `release/driveguard-v1` created. Existing subgroup history preserved.
- Target reports NVIDIA Jetson Orin Nano Engineering Reference Developer Kit Super, ARM64, Ubuntu 22.04.5, L4T R36.4.7, Python 3.10.12, 7.4 GiB reported RAM, MAXN_SUPER. Exact 8 GB SKU is not independently established.
- Official MediaPipe 0.10.18 ARM64 wheel imports in isolated `.venv-driveguard` with system OpenCV 4.5.4; full dependency consistency and inference remain separate checks.
- Official Face Landmarker model downloaded and verified against SG1's pinned SHA-256 `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff`.
- A4tech camera 0 delivered five discarded physical frames at 1920×1080; this was capture-only, not pipeline or driver validation.
- Issue #20 remains open; SG3, SG4 and SG6 owner acceptance and physical hardware evidence remain required.
- Initial SG5 suite: 96 tests, 1 failure and 15 errors due to absent `jsonschema`; rerun after dependency installation is required.

## Outstanding release gates
- Full runtime, GUI, hardware and safety behavior, tests, actual face inference, benchmarks, installation reproducibility, security review, and documentation remain incomplete.
- GPIO wiring and physical buzzer/LED are unverified; do not actuate.
- Live operator acceptance and long stability test pending. No evidence of real-world detection accuracy.
- Never interpret synthetic replay as live hardware evidence; do not merge to main or tag while mandatory gates remain open.

## Development and verification update
- Added an initial `app` composition that reuses maintained SG1/SG2/SG3/SG4/SG5 and SG6 watchdog logic, plus a PySide dashboard. This is incomplete and not a production release.
- Qt offscreen and X11 launch operated with live no-face camera output. Fixed a Qt/Matplotlib initialization conflict and used an Ubuntu `libxcb-cursor0` package extracted into the virtual environment; no system package was installed.
- Regression results: SG5 96 passed; SG4 54 passed; SG1 60 passed; new runtime checks 3 passed. SG2 selected tests: 28 passed and 1 failed because optional PyTorch is missing; full SG2 collection blocked on the same dependency.
- 100-frame no-face camera benchmark: 20.10 capture-plus-processing FPS, mean SG1 12.31 ms, P95 17.27 ms; no accuracy or face-present inference claim. See `docs/FINAL_BENCHMARK_RESULTS.md`.
- Remaining: operator face-present acceptance, GPIO and alerts, recovery, logging, analytics, settings and exports, complete UI, clean install/dependency verification, long stability, security and release audits, CI and owner acceptance. Main and release tag must remain untouched until gates pass.
- A 30-second operator run observed 478 landmarks on all 579 frames, OPEN and CLOSED eye states, and SG3 mouth-opening events; SG5 remained NORMAL/OK. A follow-up observed no-face/insufficient evidence but not prolonged closure or recovery to OK. Actions were not independently timed/labelled; do not infer accuracy. Physical alert verification remains open.
- X11 GUI smoke test stopped and restarted the camera worker successfully and returned to monitoring. One short cycle is not a stability test. A preliminary CI workflow was added but has not run on GitHub.
