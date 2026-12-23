# SG6 — Embedded deployment and integration

The current deployment path is [DriveGuard Qt and runtime](../app/) using the [Jetson setup](../docs/JETSON_DEPLOYMENT_GUIDE.md). Install with `./scripts/setup_jetson.sh`, launch with `./scripts/run_driveguard.sh --camera 0`, and run `./scripts/run_tests.sh` from the root.

The [SG5-to-SG6 contract](sg5_handoff/README.md) and [consumer](sg5_handoff/consume.py) convert usable decisions into software alert requests and surface stale/fault states. The prototype watchdog, retry, fresh-session recovery, diagnostics and SQLite transition history live in [the app](../app/). The target reports and benchmarks are [here](../docs/FINAL_TEST_REPORT.md) and [here](../docs/FINAL_BENCHMARK_RESULTS.md). GPIO output, LED/buzzer timing, longer target stability and owner acceptance remain open.

The [historical Haar/YuNet result](BENCHMARK_RESULTS.md) is detector-only. [Week 5](https://github.com/Sananismm/CV_Drowsinees_Detection/blob/59061bcfe24c588a764fbf8a38e474a44c5ceaac/embedded_6/README.md) and [midterm documents](docs/README.md) describe older work. See the [demo inventory](../deliverables/README.md) for recording status.
