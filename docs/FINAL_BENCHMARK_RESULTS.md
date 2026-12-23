# Jetson benchmark — preliminary, not release acceptance

On 15 December 2026, the Jetson Orin Nano reported L4T R36.4.7, Python 3.10.12, OpenCV 4.5.4 and official MediaPipe 0.10.18. The model checksum was verified. A physical A4tech camera produced 100 frames at 640×480; no face was detected in any frame. The SG1 CPU/XNNPACK delegate and the SG2–SG5 pipeline ran; missing face produced insufficient evidence. No frames or landmarks were saved by the benchmark.

| Measurement | Result | Scope |
|---|---:|---|
| Capture plus processing | 20.10 FPS | 100 frames over 4.975 s, includes camera reads; no GUI |
| Mean / median SG1 | 12.31 / 11.78 ms | no-face SG1 processing including resize and conversion |
| P95 SG1 | 17.27 ms | no-face sample |
| Mean acquisition-return to pipeline completion | 13.26 ms | excludes exposure, camera buffering, display and hardware alert |

Machine-readable aggregate: [jetson_no_face_benchmark.json](jetson_no_face_benchmark.json). Command: `./scripts/benchmark_jetson.sh --frames 100 --output /tmp/driveguard-benchmark.json`. The output may vary with lighting, person, power, temperature and system load. Face-present inference, display FPS, complete end-to-end/alert latency, GPU, thermal/power metrics, dropped frames and stability remain unmeasured. This short run is neither accuracy nor stability evidence.

The historical SG6 Haar (31.65 ms, 31.59 inference-only FPS) and YuNet (17.89 ms, 55.91 inference-only FPS) figures used different detectors and timing scopes and cannot be compared as complete-pipeline performance.

## Five-minute stability probe

A later 300.02-second live capture/inference run processed 5,987 frames without a reported exception, averaging 19.96 FPS including capture and 11.97 ms mean SG1 inference. Process CPU time was 114.26 seconds; RSS at the sampled start/end was 154.1/134.6 MB, and peak RSS was approximately 971 MiB. These endpoints and the process peak do not establish absence of memory growth. It did not include the GUI or physical alerts, did not measure GPU, power, temperature or dropped frames, and saved no images or landmarks. It is not the requested 30-minute test. The machine-readable result is [jetson_stability_300s.json](jetson_stability_300s.json). Reproduce using `.venv-driveguard/bin/python scripts/stability_jetson.py --seconds 300 --output /tmp/driveguard-stability.json` using the default environment.
