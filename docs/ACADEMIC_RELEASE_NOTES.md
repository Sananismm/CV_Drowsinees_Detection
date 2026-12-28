# DriveGuard v1.0 — Final Academic Submission

Academic submission for CS-477 Computer Vision at NUST SEECS. The repository includes the engineering document, Face-Off PowerPoint and final videos from all six subgroups. The SG6 recording is the designated working Jetson prototype demo. It shows live dashboard behavior. Startup, deployment setup and physical alert actuation are outside the clip’s recorded scope.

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
