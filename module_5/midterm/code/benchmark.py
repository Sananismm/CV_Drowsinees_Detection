#!/usr/bin/env python3
"""Measure SG5 latency and detection delay, and save them for latency.md.

Four measurements, each with its own scope:

1. SG5 decision latency: per-call time of DecisionEngine.step() on the 5,400
   SG4-aligned synthetic rows (Python standard library only).
2. SG4 + SG5 latency: per-record time of the real SG4 TemporalEngine (via the
   bridge) plus the SG5 decision, on SG4's own mock frame-cue streams.
   Needs numpy, PyYAML and jsonschema; skipped if they are missing.
3. Full pipeline per-frame latency by stage (SG1 to SG5), read from the
   frame_timings.csv files that run_pipeline.py writes. Run the pipeline on
   this machine first to include it.
4. Detection delay: how long after a labelled drowsy episode starts SG5 first
   says DROWSY, from results/evaluation_sg4_aligned/evaluation.json.

Run from anywhere:
    python module_5/midterm/code/benchmark.py
Writes module_5/midterm/results/latency/latency.json.
"""
import argparse
import csv
from datetime import datetime, timezone
import json
import math
import platform
import statistics
import sys
import time

from _root import ROOT

from module_5.midterm.engine import CONFIGURATIONS, DecisionEngine

MIDTERM = ROOT / "module_5" / "midterm"
SPEED_KMH = 100


def stats_ms(values):
    values = sorted(values)

    def pct(p):
        return values[min(len(values) - 1, max(0, math.ceil(p * len(values)) - 1))]

    mean = statistics.mean(values)
    return {"n": len(values), "mean_ms": mean, "p50_ms": pct(.50), "p95_ms": pct(.95),
            "p99_ms": pct(.99), "max_ms": values[-1],
            "equivalent_rate_hz": 1000 / mean if mean else None}


def sg5_decision(repeats):
    rows = []
    for name in ("drive1_synthetic_w60.csv", "drive2_synthetic_w60.csv"):
        with (MIDTERM / "data" / name).open(newline="", encoding="utf-8") as handle:
            for r in csv.DictReader(handle):
                rows.append({"time_s": float(r["time_s"]), "face_valid": int(r["face_valid"]),
                             "perclos": float(r["perclos"]), "eye_closure_s": float(r["eye_closure_s"]),
                             "long_blinks": int(r["long_blinks"]), "yawn_count": int(r["yawn_count"]),
                             "session_id": name})
    timings = []
    for _ in range(repeats + 1):  # first pass warms up and is discarded
        engine = DecisionEngine(CONFIGURATIONS["stable_c"])
        run = []
        for row in rows:
            begin = time.perf_counter()
            engine.step(row)
            run.append((time.perf_counter() - begin) * 1000)
        timings.append(run)
    result = stats_ms([t for run in timings[1:] for t in run])
    result["scope"] = "DecisionEngine.step() per SG4 row, config stable_c (v3); no I/O"
    return result


def sg4_plus_sg5(repeats):
    try:
        from module_5.midterm.sg4_bridge import SG4Bridge
    except ImportError as exc:
        return {"skipped": f"SG4 dependencies missing ({exc}); pip install numpy PyYAML jsonschema"}
    mocks = sorted((ROOT / "interfaces" / "mocks").glob("*.jsonl"))
    records = {path.name: [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]
               for path in mocks}
    sg4_ms, both_ms = [], []
    for rep in range(repeats + 1):
        for name, stream in records.items():
            bridge = SG4Bridge(annotate_eye_valid=True)
            engine = DecisionEngine(CONFIGURATIONS["stable_c"], session_id=name)
            for record in stream:
                begin = time.perf_counter()
                vector = bridge.push(record)
                middle = time.perf_counter()
                if vector is not None:
                    engine.step(vector)
                end = time.perf_counter()
                if rep:
                    sg4_ms.append((middle - begin) * 1000)
                    both_ms.append((end - begin) * 1000)
    return {"sg4_only": stats_ms(sg4_ms), "sg4_plus_sg5": stats_ms(both_ms),
            "inputs": [p.name for p in mocks],
            "scope": "Per frame-cue record: real SG4 TemporalEngine push (+ SG5 step when SG4 emits)"}


def pipeline():
    files = sorted((MIDTERM / "results").glob("video*/frame_timings.csv"))
    if not files:
        return {"skipped": "no frame_timings.csv; run code/run_pipeline.py on this machine first"}
    stages = {k: [] for k in ("sg1_ms", "sg2_ms", "sg3_ms", "sg4_ms", "sg5_ms", "processing_ms")}
    for path in files:
        with path.open(newline="", encoding="utf-8") as handle:
            for i, row in enumerate(csv.DictReader(handle)):
                if i == 0:
                    continue  # first frame includes model warm-up
                for key in stages:
                    value = float(row[key])
                    if key != "sg5_ms" or value > 0:  # SG5 runs only when SG4 emits a vector
                        stages[key].append(value)
    result = {key: stats_ms(values) for key, values in stages.items() if values}
    source_platform = None
    summary = files[0].parent / "summary.json"
    if summary.exists():
        source_platform = json.loads(summary.read_text(encoding="utf-8")).get("platform")
    result.update(videos=[p.parent.name for p in files], measured_on=source_platform,
                  scope="Per video frame after the first; excludes video decode, annotation and display")
    return result


def detection_delay():
    path = MIDTERM / "results" / "evaluation_sg4_aligned" / "evaluation.json"
    if not path.exists():
        return {"skipped": "run: python -m module_5.midterm.evaluate --dataset sg4_aligned"}
    doc = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for row in doc["overall"]:
        delays = row["events"]["latencies_s"]
        out[row["method"]] = {
            "episodes_detected": f"{row['events']['detected_events']}/{row['events']['ground_truth_events']}",
            "delays_s": delays,
            "distance_m_at_100kmh": [round(d * SPEED_KMH / 3.6, 1) for d in delays],
            "false_drowsy_s": row["false_drowsy_duration_s"]}
    return {"methods": out, "scope": "Synthetic 60 s PERCLOS drives; episode 1 is a 2.2 s microsleep, "
                                     "episode 2 is gradual drowsiness"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "platform": {"system": platform.platform(), "machine": platform.machine(),
                     "processor": platform.processor(), "python": platform.python_version()},
        "sg5_decision": sg5_decision(args.repeats),
        "sg4_sg5": sg4_plus_sg5(args.repeats),
        "pipeline": pipeline(),
        "detection_delay": detection_delay(),
    }
    out = MIDTERM / "results" / "latency"
    out.mkdir(parents=True, exist_ok=True)
    (out / "latency.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    d = report["sg5_decision"]
    print(f"Platform: {report['platform']['system']}, Python {report['platform']['python']}")
    print(f"SG5 decision : mean {d['mean_ms']*1000:.1f} us, p95 {d['p95_ms']*1000:.1f} us, "
          f"p99 {d['p99_ms']*1000:.1f} us over {d['n']} calls")
    s = report["sg4_sg5"]
    if "skipped" in s:
        print("SG4 + SG5    :", s["skipped"])
    else:
        print(f"SG4 + SG5    : mean {s['sg4_plus_sg5']['mean_ms']:.3f} ms, p95 {s['sg4_plus_sg5']['p95_ms']:.3f} ms per record")
    p = report["pipeline"]
    if "skipped" in p:
        print("Pipeline     :", p["skipped"])
    else:
        t = p["processing_ms"]
        print(f"Pipeline     : mean {t['mean_ms']:.1f} ms, p95 {t['p95_ms']:.1f} ms per frame "
              f"(~{t['equivalent_rate_hz']:.0f} FPS processing-only), measured on {p['measured_on']}")
    for method, row in report["detection_delay"].get("methods", {}).items():
        print(f"Delay {method:16s}: {row['episodes_detected']} episodes, delays {row['delays_s']} s")
    print("Saved:", out / "latency.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
