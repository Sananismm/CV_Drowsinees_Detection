# DriveGuard — driver drowsiness monitoring
CS-477 Computer Vision, NUST SEECS. Team G1-D2, led by Muhammad Sanan Khan. DriveGuard monitors eye and mouth behavior over time on an NVIDIA Jetson Orin Nano. This is an academic prototype. Physical alert, reliable eye-closure and vehicle safety acceptance remain open.

[Submission checklist](FINAL_SUBMISSION_CHECKLIST.md) · [All deliverables and demo links](deliverables/README.md) · [System Engineering Document](deliverables/system_engineering/README.md) · [Face-Off PPTX](deliverables/face_off/DriveGuard_Competition_Pitch.pptx) · [Release location](https://github.com/Sananismm/CV_Drowsinees_Detection/releases/tag/v1.0-final) (pending)

![DriveGuard dashboard displaying synthetic replay](docs/assets/driveguard-simulation.png)

*DriveGuard dashboard in synthetic replay mode. The replay uses scripted cues and has no camera or GPIO access.*

## Submission files

| Deliverable | Repository path |
| --- | --- |
| System Engineering Document | [deliverables/system_engineering/OEL_Drowsiness_System_Engineering_Completed.docx](deliverables/system_engineering/OEL_Drowsiness_System_Engineering_Completed.docx) |
| Original system engineering plan | [deliverables/system_engineering/system_engineering_plan.md](deliverables/system_engineering/system_engineering_plan.md) |
| Face-Off presentation | [deliverables/face_off/DriveGuard_Competition_Pitch.pptx](deliverables/face_off/DriveGuard_Competition_Pitch.pptx) |
| SG1 final demo | [module_1/midterm/SG1_Demo_Final.mp4](module_1/midterm/SG1_Demo_Final.mp4) |
| SG2 final demo | [module_2/midterm/SG2_Demo_Final.mp4](module_2/midterm/SG2_Demo_Final.mp4) |
| SG3 final demo | [module_3/module_3/midterm/SG3_Demo_Final.mp4](module_3/module_3/midterm/SG3_Demo_Final.mp4) |
| SG4 final demo | [module_4/midterm/SG4_Demo_Final.mp4](module_4/midterm/SG4_Demo_Final.mp4) |
| SG5 final demo | [module_5/midterm/SG5_Demo_Final.mp4](module_5/midterm/SG5_Demo_Final.mp4) |
| SG6 final demo | [embedded_6/midterm/SG6_Demo_Final.mp4](embedded_6/midterm/SG6_Demo_Final.mp4) |
| Full Jetson walkthrough | Pending `deliverables/demos/end_to_end/DriveGuard_End_to_End_Jetson.mp4`. [Recording procedure](deliverables/demos/end_to_end/README.md) |
| Official GitHub Release | Pending [`v1.0-final`](https://github.com/Sananismm/CV_Drowsinees_Detection/releases/tag/v1.0-final) |

## Architecture

Camera or recorded video → SG1 MediaPipe landmarks → SG2 eye cues and SG3 mouth cues → SG4 temporal evidence → SG5 decision/status → SG6 watchdog, dashboard and software alert requests.

The app shares one model and uses actual subgroup code and documented adapters. The dashboard shows an unavailable state when evidence or delivery is invalid, and camera retry creates a new session. See [architecture](docs/FINAL_ARCHITECTURE.md) and [interfaces](interfaces/README.md).

## Subgroups

| Team | Contribution | Source and execution |
| --- | --- | --- |
| SG1 | Face and landmark detection | [Source, dependencies, tests, results and setup](module_1/README.md) |
| SG2 | EAR eye state, blinks and closure | [Source, dependencies, tests and evaluation](module_2/README.md) |
| SG3 | Mouth geometry and yawn events | [Standalone source, integrated adapter and tests](module_3/README.md) |
| SG4 | Temporal windows and metrics | [Engine, requirements, tools, tests and results](module_4/README.md) |
| SG5 | Risk fusion and alert decisions | [Decision engine, replay, tests and results](module_5/midterm/README.md) |
| SG6 | Jetson deployment, alert handoff and fault handling | [Runtime, interfaces and evaluation evidence](embedded_6/README.md) |

SG1–SG6 contributed their respective modules and evaluation evidence. The repository preserves contributor history, [pinned upstream provenance](integration/sg5_midterm_sources.json), and attribution in each subgroup's documentation. [Historical overview](https://github.com/Sananismm/CV_Drowsinees_Detection/blob/59061bcfe24c588a764fbf8a38e474a44c5ceaac/README.md).

## Jetson installation and execution

The exercised platform was ARM64 Jetson Orin Nano with Ubuntu 22.04 / L4T R36.4.7, Python 3.10, OpenCV, MediaPipe CPU/XNNPACK and a USB camera. Setup requires network access for dependencies and the verified model. A connected display or X11 session is needed for the dashboard.

```bash
git clone https://github.com/Sananismm/CV_Drowsinees_Detection.git
cd CV_Drowsinees_Detection
./scripts/setup_jetson.sh
./scripts/doctor.sh --camera 0 --frames 5
./scripts/run_driveguard.sh --camera 0
./scripts/run_driveguard.sh --video /path/to/authorized-driver.mp4
./scripts/run_demo.sh drowsy
./scripts/run_tests.sh
```

The camera, file and synthetic commands are separate modes. The synthetic demo exercises SG4/SG5 from scripted cues without a camera or physical outputs. The SG2 test job uses separate test-only CPU PyTorch. See the [deployment guide](docs/JETSON_DEPLOYMENT_GUIDE.md), [user manual](docs/USER_MANUAL.md) and [CI workflow](.github/workflows/final-ci.yml).

## Verified performance and limitations

- Final prototype, 100 real 640×480 no-face camera frames on the Jetson. **20.10 FPS** including capture and processing, **12.31 ms** mean SG1, **17.27 ms** P95 SG1 and **13.26 ms** mean read-return to processing completion. GUI, exposure, buffering and physical alert are outside the measured latency.
- Separate 300.02-second capture/inference probe. **5,987 frames**, **19.96 FPS** and no reported exception. GUI and physical alerts were excluded.
- Historical detector-only test on 150 recorded frames. Haar **31.65 ms**, YuNet **17.89 ms** mean. Face-return coverage does not measure detection accuracy. The current application uses MediaPipe.
- One physical USB reconnect created a new session and returned to OK, followed by intermittent insufficient evidence. Guided live closure attempts missed some marked closures. No GPIO actuation, alert latency, GPU performance, real-world accuracy or automotive safety validation is established.

[Benchmark methodology](docs/FINAL_BENCHMARK_RESULTS.md) · [Test report](docs/FINAL_TEST_REPORT.md) · [Known limitations](docs/KNOWN_LIMITATIONS.md) · [Dependency findings](docs/SECURITY_AUDIT.md)

## Repository map

`app/` holds Qt and the integrated runtime. `module_1/` through `module_5/` and `embedded_6/` preserve subgroup work. `integration/` and `interfaces/` describe shared contracts, `scripts/` and `tests/` run and verify them, and `docs/`, `documentation/` and `deliverables/` hold engineering and submission evidence.
