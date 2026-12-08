
import cv2
import math
import time
import csv
import statistics
from pathlib import Path

from sg1_detector import DetectorConfig, SG1FaceLandmarkDetector
from sg3_yawn_detector import SG3YawnDetector, calculate_mar
from sg1_contract import to_sg3_input

ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models" / "face_landmarker.task"
DATA_PATH = ROOT / "data"
RESULTS_PATH = ROOT / "results" / "sg3"

RESULTS_PATH.mkdir(parents=True, exist_ok=True)

MOUTH_INDICES = [13, 14, 82, 87, 312, 317, 61, 291]

# Method A: Single-threshold MAR

class SingleThresholdDetector:

    def __init__(self):
        self.start = None
        self.last_timestamp = None
        self.confirmed = False
        self.count = 0

    def process(self, record):

        data = to_sg3_input(record, MOUTH_INDICES)
        timestamp = data["timestamp_sec"]

        if self.last_timestamp is not None:
            if timestamp - self.last_timestamp > 0.20:
                self.start = None
                self.confirmed = False

        self.last_timestamp = timestamp

        mar = None

        if data["mouth_valid"]:
            mar = calculate_mar(
                data["mouth_points_xy_normalized"]
            )

        new_event = False

        if mar is not None and mar >= 0.50:

            if self.start is None:
                self.start = timestamp

            duration = timestamp - self.start

            if duration >= 1.5 and not self.confirmed:
                self.count += 1
                self.confirmed = True
                new_event = True

        else:
            self.start = None
            self.confirmed = False

        return new_event


# Common SG-1 configuration

config = DetectorConfig(
    name="lower_resolution",
    input_long_side=192,
    min_face_detection_confidence=0.5,
    min_face_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

videos = sorted(DATA_PATH.glob("driver_sample_*.mp4"))

if not videos:
    raise FileNotFoundError("Dataset videos not found.")

results = []

print("=" * 80)
print("SG-3: ALGORITHM COMPARISON")
print("=" * 80)

for video in videos:

    print("\nProcessing:", video.name)

    cap = cv2.VideoCapture(str(video))

    if not cap.isOpened():
        print("Unable to open video.")
        continue

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not math.isfinite(fps) or fps <= 0:
        fps = 25.0

    sg1 = SG1FaceLandmarkDetector(
        MODEL_PATH, config
    )

    method_a = SingleThresholdDetector()
    method_b = SG3YawnDetector()

    times_a = []
    times_b = []

    events_a = []
    events_b = []

    frame_id = 0
    valid_frames = 0

    start_total = time.perf_counter()

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            timestamp_ms = round(
                frame_id * 1000 / fps
            )

            # Same SG-1 input for both methods

            record = sg1.process(
                frame, frame_id, timestamp_ms
            )

            if record["status"] == "OK":
                valid_frames += 1

            # Method A

            start = time.perf_counter()

            event_a = method_a.process(record)

            times_a.append(
                (time.perf_counter() - start) * 1000
            )

            if event_a:
                events_a.append(
                    timestamp_ms / 1000
                )

            # Method B: Existing SG-3 algorithm

            start = time.perf_counter()

            output_b = method_b.process(record)

            times_b.append(
                (time.perf_counter() - start) * 1000
            )

            if output_b["new_yawn_event"]:
                events_b.append(
                    timestamp_ms / 1000
                )

            frame_id += 1

    finally:

        cap.release()
        sg1.close()

    elapsed = time.perf_counter() - start_total

    if frame_id == 0:
        print("No frames processed.")
        continue

    latency_a = statistics.mean(times_a)
    latency_b = statistics.mean(times_b)

    result = {
        "Video": video.name,
        "Frames": frame_id,
        "Valid_Face_Frames": valid_frames,
        "Method_A_Yawns": method_a.count,
        "Method_B_Yawns": method_b.yawn_count,
        "Method_A_Latency_ms": round(latency_a, 4),
        "Method_B_Latency_ms": round(latency_b, 4),
        "Combined_Processing_FPS": round(
            frame_id / elapsed, 2
        ),
        "Method_A_Event_Times": events_a,
        "Method_B_Event_Times": events_b
    }

    results.append(result)

    print("Frames processed:", frame_id)
    print("Valid face frames:", valid_frames)

    print("\nMethod A - Single Threshold")
    print("Yawns detected:", method_a.count)
    print("Event times (s):", events_a)
    print("Mean latency (ms):", round(latency_a, 4))

    print("\nMethod B - Dual Threshold")
    print("Yawns detected:", method_b.yawn_count)
    print("Event times (s):", events_b)
    print("Mean latency (ms):", round(latency_b, 4))

    print("\nCombined processing FPS:",
          round(frame_id / elapsed, 2))


# Final comparison

print("\n" + "=" * 80)
print("FINAL ALGORITHM COMPARISON")
print("=" * 80)

print(f"{'Video':<25}{'Frames':>8}"
      f"{'Method A':>12}{'Method B':>12}")

print("-" * 65)

for r in results:

    print(f"{r['Video']:<25}"
          f"{r['Frames']:>8}"
          f"{r['Method_A_Yawns']:>12}"
          f"{r['Method_B_Yawns']:>12}")

total_frames = sum(r["Frames"] for r in results)

total_a = sum(
    r["Method_A_Yawns"] for r in results
)

total_b = sum(
    r["Method_B_Yawns"] for r in results
)

print("-" * 65)

print(f"{'TOTAL':<25}{total_frames:>8}"
      f"{total_a:>12}{total_b:>12}")

if results:

    output_file = (
        RESULTS_PATH / "algorithm_comparison.csv"
    )

    with open(
        output_file, "w", newline="", encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f, fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\nComparison saved to:")
    print(output_file)

print("\nEXPERIMENT COMPLETED")
