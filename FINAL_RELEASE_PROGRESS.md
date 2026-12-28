# DriveGuard release progress

## Academic submission status

PR #46 and PR #55 are on main. The [submission checklist](FINAL_SUBMISSION_CHECKLIST.md) tracks asset verification and the [deliverable index](deliverables/README.md) gives access paths. The prior production acceptance criteria remain open. The project lead approved publishing an academic release with these documented gates open after mandatory artifacts are verified. All six subgroup MP4s are recorded in their midterm folders. The project lead approved using the SG6 clip as the working prototype demo and publishing [`v1.0-final`](https://github.com/Sananismm/CV_Drowsinees_Detection/releases/tag/v1.0-final) with that evidence. Issue #20 remains open.

## Historical prototype work log

The entries below describe the pre-merge development sequence and are retained as historical evidence. Statements about draft PR #46 and older CI refer to the recorded stage of work. See the [test report](docs/FINAL_TEST_REPORT.md) for the current status.


Status: INCOMPLETE — do not merge to main or tag as a release until the acceptance gates in the project brief are met.

## Latest eye-closure investigation
- Guided stationary camera diagnostics were repeated with operator-controlled closure markers at four processing sizes. The original fixed EAR threshold detected a sustained closure in one run, but missed marked closures in other runs. The runs were sequential and the operator labels are not independent ground truth, so they do not establish whether image size caused the differences or quantify accuracy. Reliable eye-closure detection remains a release blocker.
- A synthetic SG2–SG6 integration test confirms that a valid sustained CLOSED observation reaches the prolonged-closure decision and requests a buzzer, while face loss produces insufficient evidence and suppresses the request. This does not verify physical GPIO or solve inconsistent upstream classification.
- Added an experimental, explicitly activated calibration wizard. It requires separated training and holdout samples and rejects inadequate coverage, overlapping distributions and poor holdout results. The operator samples investigated so far did not justify activating a calibration; the baseline remains the default and neither mode is validated for driving use. Calibration is bound to camera and frame dimensions, and calibrated monitoring stops on camera disconnect.
- A camera diagnostic can collect numerical observations with explicit operator action, without recording video. Individual measurements are not included in this repository. Intermediate files previously kept in temporary storage are no longer present after the environment reset; their absence prevents further independent reanalysis of those runs.
- Current local regressions: 96 SG5 unittest cases, 144 application/SG1/SG4 pytest cases (plus 38 subtests), and 45 SG2 cases passed. The SG2 cases used a separately installed test-only PyTorch. The 1280×720 offscreen layout placed all controls inside the window; this geometry check is not a full visual acceptance test. CI must pass again for the new commit.
- An isolated Python 3.11/MediaPipe 1.4/Pillow 13 candidate passed dependency consistency, an audit at that time, and the SG5 and SG1/SG4/application tests; it is not the deployed environment and has not passed face-present or long-run acceptance. See `docs/SECURITY_AUDIT.md`.
- Issue #20 owner acceptance, reliable real-world detection, complete security remediation, sustained system testing, and physical LED/buzzer verification remain open. The physical hardware is currently unavailable. Keep PR #46 draft and main unchanged.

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

## Follow-up software work
- Added a separate delivery-watchdog polling thread and tested stale-data presentation. Added camera retry with a new pipeline/session after reconnect; automated disconnect and retry tests pass, physical unplug/reconnect remains unverified.
- Added bounded SQLite transition history, local event filtering and CSV/JSON exports; no images or landmarks are persisted. The database is limited to 100 sessions and 10,000 events. A hung-inference watchdog event is not yet persisted.
- Added explicitly labeled synthetic SG4/SG5 GUI replay, recorded-video labeling and pacing, and read-only platform diagnostics. Full analytics, settings, plots, GPIO, and physical alert behavior remain incomplete.
- Installed candidate requirements into a fresh isolated environment on the target: pip check passed. Re-running the setup script against that environment and a real X11 camera/history smoke test also passed. The default existing environment still needs repair or replacement; transitive dependencies are not locked.
- A 5-minute stability probe was run without storing frames/landmarks; this is not the requested 30-minute test.
- A five-minute real camera SG1–SG5 stability probe completed 5,987 frames without a reported exception, 19.96 capture-plus-processing FPS. It excluded GUI and physical alerts, and is shorter than the requested 30 minutes. See `docs/FINAL_BENCHMARK_RESULTS.md`.
- `pip-audit` reported 69 advisory entries across five distributions in the clean environment (including duplicate advisory entries): Pillow, protobuf, pytest, pip and setuptools. The available fix for protobuf conflicts with MediaPipe 0.10.18's `<5` constraint; the reported Pillow fix was not available for this Python environment. Release security gate remains open.
- The SG2 suite passed all 45 tests using CPU PyTorch in a separate test-only directory. Pip, setuptools and pytest were upgraded in the clean environment; `pip-audit` then reported 44 advisory entries across Pillow and protobuf. Neither reported fix is currently compatible/available in this target configuration. Security release gate remains open.
- A desktop launcher was installed for the prototype. Demo replay remains clearly labeled synthetic and does not save event history or operate GPIO.
- The setup script subsequently completed and passed `pip check` in the existing default environment as well as the separately created environment. Its full process from an empty environment has not yet been exercised end to end. The target has a user-local prototype desktop launcher.
- Operator-assisted physical USB unplug/reconnect: the runtime detected disconnection, reported stale delivery, retried, created a new session and returned to OK; clean stop succeeded. Several subsequent OK/insufficient-evidence transitions need investigation. This is one device/test, not complete recovery validation.
- Draft PR #46 triggered GitHub Actions. The first run failed because its headless runner lacked `libEGL.so.1` for Qt and the SG2 job omitted Matplotlib. The workflow was updated to install those dependencies; a subsequent run is required before claiming CI success.
- Focused Ruff correctness checks (`E9,F63,F7,F82`) passed locally for app and benchmark scripts; this is not a full style or security lint.
- GitHub Actions run 49621819155 passed both jobs at remote commit 855089ea7f47be4647ae960db7bcdd50e50da521. Later commits require their own checks.
- Isolated MediaPipe 1.4.0 ARM64 exploration: the existing model produced 478 landmarks on one saved example, the 96 SG5 and 128 SG1/SG4/application tests passed, and the package installed without protobuf. A 100-frame no-face live run averaged 17.82 FPS. It remains experimental, not the production default; face-present and long-run behavior require more evidence. Pillow 13 requires Python >=3.11 and is not compatible with the system's Python 3.10.
- A guided prolonged-eye-closure attempt returned only OPEN eye states and zero observed closure time; no threshold was altered. The intended prolonged-closure alert remains unverified and this observed failure is a release blocker.
- Added validated local camera settings (index, requested resolution, mesh overlay), recorded-video picker and return-to-camera controls; settings are persisted with owner-only file permissions. Advanced settings and playback controls remain incomplete. The 1280×720 simulation layout was inspected and adjusted to fit.
