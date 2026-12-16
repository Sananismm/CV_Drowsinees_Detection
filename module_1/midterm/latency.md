# SG-1 latency / FPS record

These are retained measurements, not new timing runs made when this submission folder was assembled on 16 December 2026. Face-return counts measure availability, not correct landmark placement. None of these FPS figures establishes driver-state accuracy.

## Three primary configurations — Windows desktop, 27 October 2026

Python 3.12.10, MediaPipe 0.10.35, OpenCV 4.11.0, NumPy 1.26.4; five 1920×1080 25 FPS clips, 2,932 frames per configuration, stride 1, no rendered video.

| Configuration | Mean process ms | p95 ms | Combined FPS | Face returned |
|---|---:|---:|---:|---:|
| 256 px / 0.50 baseline | 7.963 | 8.512 | 77.251 | 2,931/2,932 |
| 256 px / 0.35 thresholds | 7.956 | 8.483 | 78.274 | 2,931/2,932 |
| 192 px / 0.50 primary | 6.189 | 6.681 | 90.791 | 2,931/2,932 |

Process latency includes resize, conversion and MediaPipe call. Combined FPS includes model initialization/teardown, decoding, validation and output writing; it is not reciprocal mean process latency. [Procedure](../docs/MIDTERM_REAL_VIDEO_RESULTS.md), [aggregate](../results/midterm_real_20261027/aggregate_comparison.csv), [input hashes](../results/midterm_real_20261027/input_manifest.csv).

## Independent backup matched run — Windows desktop, 28 October 2026

Both methods processed the same 2,932 source frames sequentially. External timer wraps each complete `process()` call; loop FPS includes decoding/validation/JSONL writing but excludes model loading and drawing/video encoding. Do not mix this timing boundary with the table above.

| Method | Mean process ms | p95 ms | Loop FPS | Face returned |
|---|---:|---:|---:|---:|
| MediaPipe 192 / 0.50 | 8.013 | 9.338 | 83.600 | 2,931/2,932 |
| OpenCV DNN + dlib68 | 35.393 | 39.419 | 25.089 | 2,929/2,932 |

[Machine-readable results](../results/fallback_20261028/aggregate_comparison.csv). Backup code publication does not change these historical measurements. Exact desktop processor/power metadata is not fully established here; do not extrapolate these results to other machines.

For SG2/SG3 planning: use the output frame ID and timestamp, handle NO_FACE explicitly, and measure consumer latency separately. This committed record makes the SG1 timing available to other subgroups; actual recipient acknowledgement is not recorded.
