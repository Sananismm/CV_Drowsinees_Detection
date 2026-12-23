# Known limitations

- Academic prototype, not a certified safety product; no independent real-world accuracy evaluation.
- No physical GPIO, LED, buzzer, alert delivery or safe pin state is implemented or verified. SG6 owner acceptance remains open.
- Camera reconnection and stale display have automated simulation tests and one physical unplug/reconnect test. That test showed intermittent OK/insufficient-evidence transitions after reconnection; a blocked-driver shutdown test and wider reliability evaluation remain open.
- History contains transitions, not complete time-series analytics; independent watchdog stalls are not yet written to history. Charts, full analytics, advanced alert settings and video playback controls are not implemented; camera index, requested resolution and mesh visibility are persisted.
- GUI demo runs deterministic synthetic SG4 cues; it is not camera or accuracy evidence. Source-video playback has no seek/pause controls.
- SG3 thresholds, SG4 availability bridge and SG6 handoff need owner review. The hard-state closed-eye fraction is not independently validated P80.
- Full SG2 PyTorch-dependent tests passed in a separate test-only environment; PyTorch is not installed as a production EAR dependency. [Main CI at the PR #55 merge](https://github.com/Sananismm/CV_Drowsinees_Detection/actions/runs/51332686651) passed. Current run links and evidence scope are in the [test report](FINAL_TEST_REPORT.md).
- GPU delegate, power consumption, physical alert latency and long-run operation remain unverified.
- In a guided stationary prolonged-eye-closure attempt, the system reported only OPEN eye states and no closure alert. The observed failure needs investigation before release; no threshold was changed to hide it.
