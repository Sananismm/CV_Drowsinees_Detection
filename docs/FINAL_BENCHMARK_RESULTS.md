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
