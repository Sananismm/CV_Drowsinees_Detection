# DriveGuard v1.0 — Final Academic Submission

Publication candidate for annotated tag `v1.0-final`. Use the exact green final main commit and link the committed deliverables in the [submission inventory](../deliverables/README.md). Use release assets for verified files above the Git push limit. The [checklist](../FINAL_SUBMISSION_CHECKLIST.md) records remaining publication gates.

DriveGuard integrates all six CS-477 subgroups on Jetson Orin Nano. The application shares a pretrained CPU MediaPipe model across eye and mouth cues, applies SG4 temporal analysis and SG5 decision fusion, then exposes SG6 software alert requests and delivery faults in the Qt dashboard.

## Installation and verification

```bash
git clone https://github.com/Sananismm/CV_Drowsinees_Detection.git
cd CV_Drowsinees_Detection
git checkout v1.0-final
./scripts/setup_jetson.sh
./scripts/doctor.sh --camera 0 --frames 5
./scripts/run_driveguard.sh --camera 0
./scripts/run_tests.sh
```

See [deliverables](../deliverables/README.md), [test results](FINAL_TEST_REPORT.md) and [benchmark methodology](FINAL_BENCHMARK_RESULTS.md). The Jetson measured 20.10 FPS over 100 no-face camera frames and 19.96 FPS over a separate five-minute capture and inference run. Neither included GUI or physical alerts.

## Limits

The closure classifier missed some guided closures. Physical LED/buzzer/GPIO, long-run stability, dependency remediation, and owner acceptance remain open. This repository is an academic prototype. Use only authorised media and retain synthetic labels.
