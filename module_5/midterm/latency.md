# SG5 latency, FPS and detection delay

SG5 reports two kinds of latency, because a drowsiness system can be late in
two ways:

1. **Compute latency:** how long the code takes per frame or per decision.
2. **Detection delay:** how long after the driver becomes drowsy SG5 says
   DROWSY. This depends on physiology and on the decision rules, not on CPU
   speed.

Reproduce with `python module_5/midterm/code/benchmark.py`. It writes
[`results/latency/latency.json`](results/latency/latency.json). Run
`code/run_pipeline.py` on the same machine first to include the pipeline stages.

## 1. Why the frame rate matters biologically

An alert blink lasts about 100–400 ms, and SG4 counts a **long blink at
≥ 500 ms** (see [DECISION_RATIONALE.md](DECISION_RATIONALE.md)). To see a
100 ms blink at all, the eye state must be sampled at least every 50 ms
(**≥ 20 FPS**). Telling a 400 ms normal blink from a 500 ms long blink needs
frame periods well under 100 ms. The camera clips run at 25 FPS (40 ms per
frame), so the pipeline must keep up with **at least 25 FPS end to end** on the
Jetson. Below that, short blinks disappear and blink durations get quantised,
which biases PERCLOS and the long-blink count.

## 2. Compute latency

Two machines were measured; the pipeline ran on the CPU in both:

| Machine | HP ProBook 635 Aero G7, AMD Ryzen 5 4500U ... | Lenovo laptop, Intel Core i7-13650HX ... |
| --- | --- | --- |
| OS / Python | Windows 11 Pro 10.0.26200, Python 3.12.7 | Windows 11 (build 26300), Python 3.11.0 |
| Source | `code/benchmark.py` → [`results/latency/latency.json`](results/latency/latency.json), `results/video0*/summary.json` | `results/video0*/summary.json` committed at the midterm (`a6f2e78`) |

### SG5 decision alone

| Measurement | Mean | p95 | p99 | Calls |
| --- | ---: | ---: | ---: | ---: |
| Ryzen 5 4500U: `DecisionEngine.step()` | 16.2 µs | 16.7 µs | 35.4 µs | 27,000 |
| Ryzen 5 4500U: SG5 stage inside the pipeline | 40 µs | 40 µs | 70 µs | 1,168 |
| Core i7-13650HX: SG5 stage inside the pipeline | 22–23 µs | | | 5 videos |

SG5 needs well under 0.1 ms per decision, which is negligible next to a
40 ms frame. It uses only the Python standard library, so it adds no
dependencies on the Jetson.

### SG4 + SG5 (real SG4 TemporalEngine), Ryzen 5 4500U

| Measurement | Mean | p95 | p99 |
| --- | ---: | ---: | ---: |
| SG4 push per frame-cue record | 0.253 ms | 0.329 ms | 0.428 ms |
| SG4 + SG5 per record | 0.260 ms | 0.352 ms | 0.450 ms |

Inputs are SG4's five mock streams in `interfaces/mocks/` (67,115 records).

### Full pipeline per frame (SG1 → SG5), five saved driver videos, Ryzen 5 4500U

| Stage | Mean / p95 / p99 (ms) | Share of frame time |
| --- | ---: | ---: |
| SG1 MediaPipe face landmarks | 19.45 / 21.10 / 22.43 | 84 % |
| SG2 eye state (EAR) | 1.50 / 1.76 / 2.38 | 6 % |
| SG3 mouth / yawn adapter | 0.04 / 0.05 / 0.09 | &lt; 1 % |
| SG4 temporal engine | 0.07 / 0.10 / 0.13 | &lt; 1 % |
| SG5 decision (when SG4 emits) | 0.04 / 0.04 / 0.07 | &lt; 1 % |
| **Total processing** | **23.2 / 24.8 / 29.2** | ≈ 43 FPS |

| Video | Mean / p95 (ms) | Wall FPS incl. video I/O | SG5 states (decisions) |
| --- | ---: | ---: | --- |
| driver_sample_01 | 23.61 / 25.34 | 34.6 | NORMAL 235, WARNING 53 |
| driver_sample_02 | 23.23 / 24.99 | 35.3 | NORMAL 70, WARNING 123, DROWSY 38 |
| driver_sample_03 | 23.41 / 25.19 | 35.0 | NORMAL 22, WARNING 185, DROWSY 17 |
| driver_sample_04 | 22.82 / 24.29 | 35.8 | NORMAL 22, WARNING 168 |
| driver_sample_05 | 22.94 / 24.50 | 35.6 | NORMAL 24, WARNING 163, DROWSY 53 |

| Machine | Mean / p95 per frame | Processing-only rate | Wall rate incl. video I/O |
| --- | ---: | ---: | ---: |
| Ryzen 5 4500U | 22.8–23.6 / 24.3–25.3 ms | ≈ 43 FPS | 34.6–35.8 FPS |
| Core i7-13650HX | 12.8–13.0 / 13.6–14.2 ms | ≈ 77 FPS | 34.1–34.6 FPS |

Scope: processing only. The first frame (model warm-up), video decoding,
annotation and display are excluded. The machines differ in CPU, Python
version and SG5 configuration, so compare each against the 40 ms budget, not
against each other.

**What this shows:** both laptops stay inside the 25 FPS / 40 ms budget, even
at p95 and p99. SG1 face landmarks take 84 % of the frame time, while
everything SG5 adds is under 1 %. SG5 does not limit the frame rate; SG1
decides whether the Jetson keeps up.

## 3. Detection delay

Measured on the SG4-aligned synthetic drives (60 s PERCLOS), with
`python -m module_5.midterm.evaluate --dataset sg4_aligned`. Episode 1 is a
2.2 s microsleep and episode 2 is drowsiness that builds over a minute. The
distances are how far a car at 100 km/h travels during that delay.

| Method | Episodes | Microsleep delay | Gradual-episode delay | False DROWSY time |
| --- | ---: | ---: | ---: | ---: |
| **C v3 (primary)** | 2/2 | 1.3 s (36 m) | 18.2 s | 25.4 s |
| **A v3 (backup)** | 2/2 | 1.3 s (36 m) | 9.6 s | 20.2 s |
| C v2 (midterm) | 2/2 | 1.3 s (36 m) | 21.9 s | 11.7 s |
| Week 5 B | 1/2 | missed | 21.2 s | 7.8 s |

- **Microsleep, about 1.3 s:** set by the 1.5 s eye-closure override plus
  SG4 smoothing. The compute latency (~23 ms per frame) is under 2 % of it. This is
  the delay that matters most for safety, because the eyes are already shut.
  It can only get shorter by lowering the override, which section 2 of the
  decision rationale explains we chose not to do yet.
- **Gradual drowsiness, 10–20 s:** set by the 60 s PERCLOS window, which is
  how PERCLOS is defined. This is acceptable because WARNING comes earlier
  (55.7 s into the drowsy demo scenario, about 20 s before DROWSY), and
  gradual drowsiness builds over minutes.

## 4. For the other subgroups

| To | What SG5 needs or provides |
| --- | --- |
| SG1 / SG2 | ≥ 25 FPS end to end so 100 ms blinks are seen (section 1). SG1 takes 84 % of the frame time and is the only stage near the budget |
| SG4 | Emit a vector at least every 0.5 s (SG5 is tested at 10 Hz). After a 0.5 s gap SG5 reports `INSUFFICIENT_EVIDENCE` |
| SG6 | SG5 adds &lt; 0.1 ms per decision on a laptop CPU. Please re-run `code/benchmark.py` and `code/run_pipeline.py` on the Jetson Orin Nano; the numbers above are not Jetson numbers |

## Limitations

- None of these numbers were measured on the Jetson. ARM CPU timings will be
  slower, and SG1 decides whether the 25 FPS budget holds.
- Detection delays come from synthetic drives with scripted labels, not
  real drivers.
- The Core i7-13650HX numbers are from the midterm (v2 config, Python 3.11).
