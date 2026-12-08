
import cv2
import os
import sys
import time
import math
import psutil
import threading
import subprocess
import statistics
import json
import csv
import platform

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models" / "face_landmarker.task"
DATA_PATH = ROOT / "data"
RESULTS_PATH = ROOT / "results" / "sg3"

RESULTS_PATH.mkdir(parents=True, exist_ok=True)


def benchmark(method):

    process = psutil.Process(os.getpid())

    baseline_memory = process.memory_info().rss
    peak_memory = [baseline_memory]

    stop = threading.Event()

    def monitor_memory():

        while not stop.is_set():

            current = process.memory_info().rss

            peak_memory[0] = max(
                peak_memory[0], current
            )

            stop.wait(0.01)

    monitor = threading.Thread(
        target=monitor_memory,
        daemon=True
    )

    monitor.start()

    from sg1_detector import (
        DetectorConfig,
        SG1FaceLandmarkDetector
    )

    from sg3_yawn_detector import SG3YawnDetector

    # Import the baseline without executing
    # the original comparison experiment.

    import ast

    comparison_path = (
        ROOT / "scripts" /
        "sg3_algorithm_comparison.py"
    )

    tree = ast.parse(
        comparison_path.read_text(encoding="utf-8-sig")
    )

    baseline_class = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef)
        and node.name == "SingleThresholdDetector"
    )

    from sg1_contract import to_sg3_input
    from sg3_yawn_detector import calculate_mar

    namespace = {
        "to_sg3_input": to_sg3_input,
        "calculate_mar": calculate_mar,
        "MOUTH_INDICES": [
            13, 14, 82, 87, 312, 317, 61, 291
        ]
    }

    module = ast.Module(
        body=[baseline_class],
        type_ignores=[]
    )

    exec(
        compile(module, "<baseline>", "exec"),
        namespace
    )

    SingleThresholdDetector = namespace[
        "SingleThresholdDetector"
    ]

    config = DetectorConfig(
        name="lower_resolution",
        input_long_side=192,
        min_face_detection_confidence=0.5,
        min_face_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )

    total_frames = 0
    total_yawns = 0
    latencies = []

    videos = sorted(
        DATA_PATH.glob("driver_sample_*.mp4")
    )

    if not videos:
        raise FileNotFoundError("No dataset videos found.")

    start_total = time.perf_counter()

    try:

        for video in videos:

            cap = cv2.VideoCapture(str(video))

            if not cap.isOpened():
                raise RuntimeError(
                    f"Cannot open {video.name}"
                )

            fps = cap.get(cv2.CAP_PROP_FPS)

            if not math.isfinite(fps) or fps <= 0:
                fps = 25.0

            sg1 = SG1FaceLandmarkDetector(
                MODEL_PATH, config
            )

            detector = (
                SingleThresholdDetector()
                if method == "A"
                else SG3YawnDetector()
            )

            frame_id = 0

            try:

                while True:

                    ret, frame = cap.read()

                    if not ret:
                        break

                    timestamp_ms = round(
                        frame_id * 1000 / fps
                    )

                    record = sg1.process(
                        frame,
                        frame_id,
                        timestamp_ms
                    )

                    start = time.perf_counter()

                    detector.process(record)

                    latency = (
                        time.perf_counter() - start
                    ) * 1000

                    latencies.append(latency)

                    frame_id += 1
                    total_frames += 1

            finally:

                cap.release()
                sg1.close()

            total_yawns += (
                detector.count
                if method == "A"
                else detector.yawn_count
            )

    finally:

        elapsed = time.perf_counter() - start_total

        peak_memory[0] = max(
            peak_memory[0],
            process.memory_info().rss
        )

        stop.set()
        monitor.join()

    if total_frames == 0:
        raise RuntimeError("No frames processed.")

    result = {
        "Method": method,
        "Frames": total_frames,
        "Detected_Yawns": total_yawns,
        "Mean_Latency_ms": round(
            statistics.mean(latencies), 4
        ),
        "Processing_FPS": round(
            total_frames / elapsed, 2
        ),
        "Baseline_RAM_MB": round(
            baseline_memory / (1024 ** 2), 2
        ),
        "Peak_RAM_MB": round(
            peak_memory[0] / (1024 ** 2), 2
        ),
        "Additional_RAM_MB": round(
            (peak_memory[0] - baseline_memory)
            / (1024 ** 2), 2
        )
    }

    print("RESULT_JSON:" + json.dumps(result))


if __name__ == "__main__":

    if len(sys.argv) > 1:

        benchmark(sys.argv[1])

    else:

        print("=" * 80)
        print("SG-3 MEMORY AND PERFORMANCE BENCHMARK")
        print("=" * 80)

        print("\nHardware Information")
        print("Processor:", platform.processor())
        print("Operating System:", platform.platform())

        print(
            "Installed RAM (GB):",
            round(
                psutil.virtual_memory().total
                / (1024 ** 3), 2
            )
        )

        results = []

        for method in ["A", "B"]:

            print(
                "\nBenchmarking Method", method,
                "..."
            )

            completed = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    method
                ],
                capture_output=True,
                text=True
            )

            if completed.returncode != 0:

                print(completed.stderr)
                raise RuntimeError(
                    f"Method {method} failed."
                )

            for line in completed.stdout.splitlines():

                if line.startswith("RESULT_JSON:"):

                    result = json.loads(
                        line.split(":", 1)[1]
                    )

                    results.append(result)

        print("\n" + "=" * 80)
        print("FINAL BENCHMARK RESULTS")
        print("=" * 80)

        for result in results:

            print("\nMethod", result["Method"])

            for key, value in result.items():

                if key != "Method":
                    print(f"{key}: {value}")

        output = (
            RESULTS_PATH /
            "memory_benchmark.csv"
        )

        with open(
            output, "w",
            newline="", encoding="utf-8"
        ) as f:

            writer = csv.DictWriter(
                f, fieldnames=results[0].keys()
            )

            writer.writeheader()
            writer.writerows(results)

        print("\nResults saved to:", output)
        print("\nBENCHMARK COMPLETED")
