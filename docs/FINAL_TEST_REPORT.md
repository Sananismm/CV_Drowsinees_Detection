# Preliminary test report

## Submission verification

- [Main regression run 51332686651](https://github.com/Sananismm/CV_Drowsinees_Detection/actions/runs/51332686651) passed both jobs on `59061bcfe24c588a764fbf8a38e474a44c5ceaac` after PR #55. The [submission pull request run](https://github.com/Sananismm/CV_Drowsinees_Detection/actions/runs/51342347544) also passed both jobs with 96 SG5, 145 SG1/SG4/application and 45 SG2 checks, plus four SG3 fixture checks and 38 subtests. The [main merge run](https://github.com/Sananismm/CV_Drowsinees_Detection/actions/runs/51342634672) tracks the same checks on the merged tree.
- On the Windows audit host, verified the pinned model and processed 150 recorded frames with actual SG1–SG5 modules and SG6 request validation. SG1 returned OK for all 150 frames; SG2 returned OPEN on all; 60 decision packets passed the SG6 consumer. No yawn was emitted in this slice. This proves recorded-input interoperability, with no ground-truth accuracy or physical alert measurement.
- An extended Windows recorded-input pass processed all five repository clips, 2,932 frames in total. SG2 emitted 2,290 OPEN, 641 CLOSED and one UNKNOWN observation. The SG3 adapter emitted 11 mouth-opening events. The SG6 consumer accepted 1,173 decision packets (457 NORMAL, 716 WARNING, zero buzzer requests). These are unlabelled model outputs. The offscreen Qt dashboard separately reached NORMAL and closed cleanly in both recorded and synthetic modes. The first cold-start smoke exceeded a 12-second wait; a second run with MediaPipe already imported completed.
- Local SG5 unit tests passed all 96 cases and the standalone SG3 fixture runner passed all four cases. The complete local pytest run returned 187 passed and three failed. The three Windows failures were POSIX file-mode assertions that failed because Windows does not expose Unix owner-only permissions through `st_mode`. The Linux workflow retains these assertions; no test was disabled. Historical target, simulated, and local recorded results are distinct.
- Fresh Jetson access and an end-to-end recording were unavailable during this audit. Live eye classification, GPIO, longer stability and subgroup ownership acceptance remain open.

## Historical target log

Executed on target Jetson, 15 December 2026:

- SG5 midterm `unittest`: **96 passed**, including decision, contract, SG3 adapter and golden-stream tests.
- SG4 `pytest`: **54 passed**.
- SG1 `pytest`: **60 passed**.
- New runtime checks: **3 passed**.
- SG2 selected tests: **28 passed, 1 failed** because its mocking setup imports optional `torch`, which is not installed. Full SG2 collection also stopped on missing `torch`; no CNN results are claimed.
- Deterministic `face_lost` replay produced 900 SG6 packets and returned to OK after loss. It uses mock input and is not physical evidence.
- Model checksum verified and MediaPipe CPU inference executed on real camera frames. A 100-frame run had zero face-present frames; actual facial landmarks and operator behavior remain unverified.
- Qt offscreen test and X11 (`xcb`) launch ran the live pipeline and displayed `INSUFFICIENT EVIDENCE` with no face. GUI navigation, long operation, disconnection/recovery and interactive acceptance remain unverified.
- No GPIO pin was driven. LED, buzzer, physical alert timing and safe hardware shutdown are blocked on wiring and acceptance.
- Setup from a clean environment, dependency consistency, CI, complete security review and full test matrix remain unverified. `pip check` on the working environment reports missing MediaPipe distribution dependencies; inference paths tested above did execute.

Counts refer to separate test invocations, not the entire repository. Earlier SG5 failures due to missing `jsonschema` were resolved by installing the dependency and rerunning the entire suite.

## Live operator exercise

A 30.01-second stationary operator exercise processed 579 camera frames. All 579 reported 478 landmarks; both OPEN and CLOSED eye states and four SG3 confirmed mouth-opening events were observed. The SG5 decision remained NORMAL/OK throughout. The actions were not independently timed or labelled, so this does not establish correct event correspondence or sensitivity. A subsequent 20-second follow-up saw 388 NO_FACE and 10 face-present frames, with SG5 remaining INSUFFICIENT_EVIDENCE; no sustained closure or recovery to OK was observed. Face-loss handling was exercised, but prolonged-closure override, reliable recovery and end-to-end alert acceptance remain unverified. Neither run saved video or landmark histories.
- A subsequent X11 GUI run stopped the camera worker and restarted it; the UI returned to monitoring with an observed NORMAL state. This is one short stop/restart smoke test, not a repeated-launch or long-duration test.

## Follow-up verification

The candidate requirements were installed in a new isolated target environment and `pip check` passed. Re-running the setup script on that environment and a real X11 camera/history smoke test passed. The clean-environment SG5 suite passed 96 tests; SG1, SG4 and then-current app tests passed 125 tests together. Additional app tests cover history retention/exports, a separately polled watchdog, stale display, camera-open retry, synthetic disconnect/reconnect, and synthetic replay. The tests simulate disconnect; physical unplug/reconnect remains open. Setup in the original system-site-packages environment and a fully fresh execution of the setup script remain unverified.

With the optional CPU PyTorch 2.5.1 installed in a separate test-only directory, all 45 SG2 tests passed; PyTorch was not added to the production EAR requirements. A preliminary `pip-audit` remains non-clean; see [security audit](SECURITY_AUDIT.md).

A 40-second operator-assisted USB unplug/reconnect test on the target observed an initial OK session, a camera-disconnected fault, subsequent stale delivery, retry attempts, and a fresh session returning to OK after reconnection. The worker stopped cleanly. Observation status also alternated between OK and INSUFFICIENT_EVIDENCE several times after recovery; this needs further investigation and does not establish robust recovery across devices or all camera faults. No video or landmark history was saved.

GitHub Actions run 49621819155 passed both regression and SG2 jobs on commit `855089ea7f47be4647ae960db7bcdd50e50da521`; later commits require their own checks. An isolated MediaPipe 1.4.0 experiment also passed 96 SG5 and 128 SG1/SG4/application tests and produced 478 landmarks on one saved image; it has not been promoted to the production environment.

A further guided stationary prolonged-eye-closure attempt produced only OPEN eye states and a maximum observed closure duration of zero. It did not verify the intended override or alert, and is an unresolved detection failure; no threshold was altered. Basic persisted camera index, requested resolution, mesh display and source-switch controls have automated tests. A 1280×720 offscreen simulation layout was visually inspected after reducing clipping; this is not a complete accessibility or responsive-layout audit.
