# CS-477 OEL — System Engineering Plan
Project: Driver Drowsiness Monitoring | G1-D2 | SG1–SG6
Measured historical results and proposed final setup are distinguished. Attendance-only sections are not applicable.

## Team details
| Team Details |  |
| --- | --- |
| Project (Attendance / Drowsiness) | Driver Drowsiness Monitoring (Project 2) |
| Group number | G1-D2 (SG1–SG6) |
| Group leader | Muhammad Sanan Khan |
| SG-6 members | Muhammad Sanan Khan and Muhammad Sami |
| Date of submission | 10 December 2026 |

## 2. Common platform
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Jetson board and OS | Board model, JetPack version, how it was installed | NVIDIA Jetson Orin Nano Developer Kit, 8 GB, ARM64; Ubuntu 22.04. Initial L4T R36.4.3 (JetPack 6.2), later R36.4.7 recorded. Installation method not documented; verify with /etc/nv_tegra_release and dpkg. |
| Power supply | How the Jetson is powered; voltage/current rating of your supply | Use the board-compatible 19 V DC barrel adapter supplied with the developer kit. Its current rating must be read from the actual label; check stable boot and no undervoltage. No direct car-battery connection. |
| Storage | microSD or SSD, capacity, backup of the working image | Use existing local boot storage. Medium, capacity and backup are not recorded. Identify with lsblk and df -h; back up the working boot image and environment before evaluation. |
| Cooling | How overheating is prevented during a long run | Use the developer-kit heatsink/fan, clear ventilation and a raised nonconductive base. Verify fan operation and temperature with tegrastats during a 30-minute trial; trial pending. |
| Display | How the output is shown to the evaluator; any adapters needed | Local monitor via DisplayPort; active DP-to-HDMI adapter if required. Tk GUI shows states, eye/yawn cues and FPS. A 10-frame graphical saved-video smoke run was documented; projector check pending. |
| Network | How the Jetson connects to the network and why | Prefer Ethernet for setup; Wi-Fi is an alternative. All inference is local, so internet is not needed during the demo after models are installed. Network-disconnect test pending. |
| Software stack | Libraries and versions used (Python, OpenCV, CUDA, PyTorch/TensorRT, etc.) | Python 3.10.12; system OpenCV 4.5.4; detector venv OpenCV 4.14.0. Separate integrated venv: MediaPipe 0.10.18, OpenCV-contrib 4.10.0.84, NumPy 1.26.4, PyYAML. No CUDA/TensorRT acceleration claimed for this pipeline. |
| Start-up method | How the application starts after power-on (auto-start or command) | Manual launch after login from repository root on SG6 submission branch: embedded_6/.venv-integrated/bin/python embedded_6/Integration/run_integrated.py --camera 0. Run headless for diagnostics; live verification pending. |
| Power mode | Jetson power mode used and its effect on FPS | Proposed: supported 15 W mode for stable operation, compare higher supported mode if needed. Query sudo nvpmodel -q; no mode-specific FPS measurements available. Do not assume a mode ID. |
| Enclosure and cabling | How the board and cables are fixed and protected | Mount board on insulated base, leave fan unobstructed, route USB/DP/power leads away from participant and secure with ties/strain relief. Physical mounting inspection pending. |

## 4.1 Camera placement
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Position | Where the camera is placed relative to the driver and why | Proposed: forward-facing camera near dashboard/instrument-cluster centre, facing seated participant. Keeps both eyes and mouth visible; verify with preview. |
| Distance to face | Chosen distance and its effect on landmark accuracy | Target 50–70 cm from face (start at 60 cm). Adjust until eye and lip landmarks remain stable; check with ruler and preview. No measured mounting distance yet. |
| Height and vertical angle | Camera height and tilt relative to the driver's eyes | At eye level or up to 10 cm below, angled upward approximately 0–10 degrees. Minimises perspective distortion; check both eyes in preview. Proposed, not measured. |
| Horizontal angle | How far off-centre the camera is and why | Within ±10 degrees of facial midline. Test centred and moderate side turns; adjust if one eye is obscured. Proposed. |
| Framing | How much of the frame the face occupies; head movement allowed | Target face width approximately 35–60% of image; leave margins for modest head motion (about ±15 degrees). Check landmark continuity during controlled head movements; pending. |
| Occlusion | How you avoid the steering wheel, hands or visor blocking the face | Place camera above simulated steering wheel line; keep hands and visor clear. Deliberate occlusion should show insufficient evidence, not a fresh NORMAL state. Live test pending. |
| Mounting | How the camera is fixed so it does not move | Use rigid clamp/tripod with adjustable angle and cable strain relief. Verify preview remains stable after light table movement; pending. |

## 4.2 Camera and lighting
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Camera model and type | USB or CSI; any adapter or cable needed | A4Tech FHD USB webcam (USB enumeration recorded). Use USB Type-A and V4L2/OpenCV; /dev/video0 passed acquisition, /dev/video1 failed. Exact commercial model number not recorded. |
| Resolution and FPS | Chosen values and why they are enough for blink detection | 640 × 480 requested. Historical live capture approximately 18.5 FPS; target ≥15 end-to-end FPS. 25 FPS preferred for short blinks; at 18.5 FPS a frame spans ~54 ms. Check dropped frames and blink events; live complete-chain test pending. |
| Low-light operation | How the system works at night or in dim light | Use diffuse front light in demonstration; avoid strong backlight. Nighttime NITYMED clips support software testing, not proof of live night performance. In poor visibility report unavailable cues; test controlled dim light. |
| Spectacles and reflections | How glasses, sunglasses and reflections are handled | Use diffuse light and adjust camera/light angle to reduce reflections. Test clear spectacles and no glasses; sunglasses may block eye geometry, requiring UNKNOWN/insufficient evidence. No verified glasses-specific scores. |

## 4.3 Power and demonstration
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Demonstration setup | Simulated driver seat or parked vehicle; how it is arranged | Use a stationary chair, table and mock steering wheel (if available); participant remains seated and stationary. Demonstrate normal, deliberate closure and yawn cues only. Never test while actually driving. |
| Power in the demo | How the Jetson and camera are powered during the demonstration | Mains-powered compatible 19 V Jetson adapter; USB camera receives power from Jetson. Monitor has its own supply. Check labels, stable boot and cable safety before live demo. |
| Power in a vehicle | How the system would be safely powered from a car | Future vehicle design only: fused, automotive-rated regulated DC-DC converter matching board input and load, with reverse-polarity/transient protection and safe shutdown. Not connected to a vehicle or tested. |

## 4.4 Alert output
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Audible alert | Device used and how it is connected to the Jetson | Proposed active buzzer via a 3.3 V-compatible driver (logic-level MOSFET/transistor); separate rated buzzer supply, common ground, flyback diode if inductive. GPIO only controls driver. Verify pin mapping and rating before energising. SG6 software requests buzzer for valid DROWSY; GPIO unverified. |
| Visual alert | How the driver state is shown on screen | Tk display shows NORMAL/WARNING/DROWSY and observation status; sensor fault separately. Optional LED via current-limiting resistor and suitable driver. GUI saved-video smoke test recorded; physical LED pending. |
| Alert log | What is recorded for each alert and where | Plan: local JSONL recording of session, capture timestamp, state, score, quality, status, alert transition and sensor fault; no face images. SG5 handoff supports JSONL replay; integrated GUI currently does not persist alerts. Logging integration and check pending. |

## 4.5 Items required
| Item | Purpose | Quantity |
| --- | --- | --- |
| Jetson Orin Nano 8 GB + boot storage | Local inference, OS and application | 1 set |
| 19 V compatible adapter + mains lead | Stable board power | 1 set |
| A4Tech FHD USB webcam + clamp/tripod | Driver-facing capture and rigid mount | 1 set |
| Monitor + DP cable/active HDMI adapter; keyboard/mouse | GUI and operator control | 1 set |
| Buzzer, LED, rated driver/resistors, wires, breadboard, front light | Audible/visual prototype and illumination (proposed) | 1 set |

## 5. Power-on procedure
| Step | Action | Expected Result |
| --- | --- | --- |
| 1 | Connect camera, monitor, keyboard and verified power; leave alert outputs off. | Cables secured and fan unobstructed. |
| 2 | Power on Jetson and log into Ubuntu. | Desktop/terminal loads; camera is enumerated. |
| 3 | Open terminal in repository; check branch and model/venv; run v4l2-ctl --list-devices. | SG6 submission branch, model and /dev/video0 available. |
| 4 | Start tegrastats in second terminal; launch integrated Python command in Section 2. | Camera preview and state/status/FPS displayed. |
| 5 | Seated volunteer: eyes open, blink, sustained closure, yawn, then cover camera. | Observe states and fault; hardware alerts only after driver circuit validated. |
| 6 | Record metrics and status; press q/Escape (or Ctrl+C headless); shut down safely. | Capture released; local test evidence retained; no live GPIO left active. |

## 5. Recovery
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Recovery | What happens if the input or application stops, and how the system recovers | On camera failure stop issuing valid decisions, show sensor fault, disable buzzer and restart capture/app after reconnecting. SG5/SG6 software supports invalid/stale status and watchdog requests; automatic live recovery is not yet validated. |
| Continuous run | Longest tested run time without crash or overheating | Historical Jetson saved-video run: 120 frames, ~14 FPS by end; 10-frame GUI smoke run. No verified sustained live camera-to-alert or thermal soak duration. Target 30 minutes; record logs before claiming success. |

## 6. Connection diagrams
| Diagram | What It Must Show | Team's Answer (link or image) |
| --- | --- | --- |
| Hardware connection diagram | Every device (Jetson, camera or stream source, power supply, display, speaker/buzzer, network) and the port or cable it uses | Figure 1 (hardware connection plan) below. Proposed wiring, not an as-built photograph. |
| Software data-flow diagram | How a frame moves through all six subgroup modules on the Jetson to the final output, with the data passed between each module | Figure 2 (software data flow) below. SG3 adapter and GPIO limitations explicitly shown. |

### Hardware (proposed)
```mermaid
flowchart TD
P[19 V adapter] -->|DC barrel| J[Jetson Orin Nano 8 GB]
C[USB webcam] -->|USB / V4L2| J
N[Ethernet or Wi-Fi] --> J
J -->|DisplayPort| M[Monitor]
K[Keyboard and mouse] -->|USB| J
J -. GPIO planned .-> D[3.3 V-compatible driver with rated supply and common ground]
D -.-> B[Buzzer]
D -.-> L[LED and resistor]
```
### Software
```mermaid
flowchart TD
C[Camera] --> A[SG6 capture] --> F[SG1 face and landmarks]
F --> E[SG2 eye and blink]
F --> Y[SG3-derived yawn adapter]
E --> T[SG4 temporal features at 10 Hz]
Y --> T
T --> S[SG5 decision and status] --> O[SG6 display and alert requests]
O -. planned .-> H[Physical buzzer and LED / persistent log]
```

## 6. Execution and data exchange
| Item | What to Describe | Team's Answer |
| --- | --- | --- |
| Module execution | How the modules run together on the Jetson (one program, separate processes, threads, queues) and why | One Python process for the integrated prototype; direct sequential frame processing and Tk UI. SG1 model loaded once, SG2/SG3 share landmarks; SG4/SG5 keep persistent state. Proposed bounded latest-frame queue only if profiling shows capture lag. |
| Data exchange | How each module passes its output to the next (function call, shared memory, message queue, files) | In-process arrays and structured dictionaries: SG1 landmarks and timestamp → SG2 EAR/state and SG3 MAR/cues → SG4 temporal vector (10 Hz) → SG5 state/status → SG6 display/alert request. JSONL for separate replay and future logging. |

## 7. Performance targets
| Requirement | Target | Measured on Jetson | Met? (Yes / No) |
| --- | --- | --- | --- |
| End-to-end FPS | ≥15 FPS | ~14 FPS by end of 120-frame saved-video run; live full pipeline not measured | Not verified |
| End-to-end latency (input frame to output) | ≤100 ms median | No full camera-to-output measurement; detector times alone are not end-to-end | Not verified |
| Decision time (attendance marked / drowsiness alert raised) | ≤2.0 s from sustained closure onset | 1.5 s closure override configured; actual live alert delay not measured | Not verified |
| System-level accuracy measure of your choice | ≥90% event recall on labelled real clips | Not measured on full live chain; synthetic SG4 recall is not system accuracy | Not verified |
| Continuous run time without failure | ≥30 min | No sustained full-live run recorded | Not verified |

## 7. Resource budget
| Resource (full pipeline running) | Measured Value | How Measured (tool/command) |
| --- | --- | --- |
| Memory used (of 8 GB) | Not measured (8 GB rated capacity) | tegrastats --interval 1000; record peak RAM |
| GPU utilisation | Not measured | tegrastats GR3D_FREQ |
| CPU utilisation | Not measured | tegrastats CPU fields; top -H for process threads |
| Temperature after a long run | Not measured | tegrastats thermal fields during 30-min run |
| Heaviest module and how it was optimised | Expected SG1 vision front end (not profiled end-to-end). 192-pixel MediaPipe input, shared landmarks; YuNet faster than Haar in detector-only test. | Per-stage perf_counter timing; compare p50/p95 and FPS on same input |

## 9. Evidence and sources
| Item | Team's Answer |
| --- | --- |
| Photos of the complete setup (links) | No verified complete-setup photos supplied. Capture a wide view and close-up of camera, Jetson ports, power label and buzzer driver before final evaluation; avoid identifiable faces in public repository. |
| Test results (FPS, latency, run time) | Jetson detector benchmark: Haar 31.65 ms / 31.59 FPS; YuNet 17.89 ms / 55.91 FPS, both 150/150 coverage. Integrated saved-video: 120 frames, ~14 FPS; camera acquisition ~18.5 FPS. Full live latency/soak not recorded. See evidence references below. |
| Sources consulted (datasheets, documentation, papers) | NVIDIA developer-kit hardware guide and JetPack 6.2 release notes; OpenCV YuNet, MediaPipe Face Landmarker, EAR paper; repository branch documentation. Links listed below. |
| Known issues and planned fixes | Full live chain, GPIO buzzer/LED, setup photos, exact power/storage labels, lighting/glasses tests, thermal and utilisation measurements pending. SG3-derived adapter/SG4 semantics need owner acceptance. Head nod unavailable in current snapshot. |

## Data privacy
Consented stationary volunteers only; keep identifiable footage private and delete temporary recordings after evaluation.

## Reference links
- [SG6 submission branch](https://github.com/Sananismm/CV_Drowsinees_Detection/tree/sg6-post-midterm-submission)
- [Detector results](https://github.com/Sananismm/CV_Drowsinees_Detection/blob/sg6-post-midterm-submission/embedded_6/BENCHMARK_RESULTS.md)
- [Integrated run evidence](https://github.com/Sananismm/CV_Drowsinees_Detection/blob/sg6-post-midterm-submission/embedded_6/integrated/README.md)
- [SG6 setup and commands](https://github.com/Sananismm/CV_Drowsinees_Detection/blob/sg6-post-midterm-submission/embedded_6/midterm/RUN_COMMANDS.md)
- [NVIDIA hardware layout](https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/hardware_layout.html)
- [JetPack 6.2 notes](https://docs.nvidia.com/jetson/jetpack/6.2/release-notes/index.html)
- [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/python)
- [OpenCV YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet)
- [EAR paper](https://cmp.felk.cvut.cz/ftp/articles/cech/Soukupova-CVWW-2016.pdf)
