# Jetson deployment — prototype

On the tested ARM64 L4T 36.4.7 Jetson with Python 3.10, run `./scripts/setup_jetson.sh`, then `./scripts/run_driveguard.sh`. The setup creates or reuses `.venv-driveguard`, installs the dependencies in `requirements-jetson.txt`, checks the official model's pinned checksum, runs `pip check`, and runs the read-only platform doctor. If Qt's xcb cursor library is absent, it extracts the Ubuntu package into the virtual environment without installing system packages. The machine needs network access, disk space, venv support and configured Ubuntu package repositories.

For an alternative environment, use `DRIVEGUARD_VENV=/absolute/path ./scripts/setup_jetson.sh` and the same variable when launching. The dependency set was installed in a fresh temporary environment on the target; the setup script was subsequently rerun there, with `pip check` and X11 camera smoke tests passing. The setup script also completed against the existing default environment. It is not a lockfile for all transitive dependencies, and offline setup was not tested.

Diagnostics: `./scripts/doctor.sh`; add `--camera 0 --frames 5` for explicit camera capture. Tests: `./scripts/run_tests.sh`; the full SG2 CNN tests additionally need PyTorch. Benchmark: `./scripts/benchmark_jetson.sh --frames 100 --output /tmp/driveguard-benchmark.json`. The optional `./scripts/install_desktop_launcher.sh` installs a user-local launcher (installed on the test machine). No system Python, CUDA, TensorRT, JetPack or GPIO settings are changed by the application.

## Submission checks

Use the same environment for setup and launch. Before recording, capture `git rev-parse HEAD` and run `./scripts/doctor.sh --camera 0 --frames 5`. Follow the [recording procedure](../deliverables/demos/end_to_end/README.md). Hardware evidence is limited to the runs recorded in the [test report](FINAL_TEST_REPORT.md).
