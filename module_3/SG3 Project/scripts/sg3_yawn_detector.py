
import cv2
import math
import time
import json
import csv
import argparse
import threading
from pathlib import Path
from datetime import datetime

from sg1_detector import (
    DetectorConfig,
    SG1FaceLandmarkDetector
)

from sg1_contract import to_sg3_input


# ==========================================
# SG-3 CONFIGURATION
# ==========================================

MOUTH_INDICES = [13, 14, 82, 87, 312, 317, 61, 291]

START_THRESHOLD = 0.50
HOLD_THRESHOLD = 0.45
YAWN_DURATION = 1.5
MAX_GAP = 0.20

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "face_landmarker.task"


# ==========================================
# MOUTH ASPECT RATIO
# ==========================================

def distance(p1, p2):
    return math.hypot(
        p1[0] - p2[0],
        p1[1] - p2[1]
    )


def calculate_mar(points):

    vertical1 = distance(points[0], points[1])
    vertical2 = distance(points[2], points[3])
    vertical3 = distance(points[4], points[5])

    horizontal = distance(points[6], points[7])

    if horizontal < 1e-8:
        return None

    return (
        vertical1 + vertical2 + vertical3
    ) / (3.0 * horizontal)


# ==========================================
# SG-3 YAWN DETECTION MODULE
# ==========================================

class SG3YawnDetector:

    def __init__(self):

        self.yawn_start = None
        self.last_valid = None
        self.last_timestamp = None
        self.confirmed = False
        self.yawn_count = 0

    def reset_event(self):

        self.yawn_start = None
        self.last_valid = None
        self.confirmed = False

    def process(self, sg1_output):

        data = to_sg3_input(
            sg1_output,
            MOUTH_INDICES
        )

        timestamp = data["timestamp_sec"]

        if timestamp is None:
            raise ValueError("Missing timestamp")

        if self.last_timestamp is not None:

            if timestamp <= self.last_timestamp:
                raise ValueError(
                    "Timestamps must be increasing"
                )

            if timestamp - self.last_timestamp > MAX_GAP:
                self.reset_event()

        self.last_timestamp = timestamp

        mar = None
        duration = 0.0
        new_yawn = False

        if data["mouth_valid"]:

            mar = calculate_mar(
                data["mouth_points_xy_normalized"]
            )

        mouth_valid = (
            data["mouth_valid"] and mar is not None
        )

        if self.last_valid is not None:

            if timestamp - self.last_valid > MAX_GAP:
                self.reset_event()

        if mouth_valid:

            if self.yawn_start is None:

                if mar >= START_THRESHOLD:

                    self.yawn_start = timestamp
                    self.last_valid = timestamp

            elif mar >= HOLD_THRESHOLD:

                self.last_valid = timestamp

            if self.yawn_start is not None:

                duration = (
                    self.last_valid - self.yawn_start
                )

                if (
                    mar >= HOLD_THRESHOLD
                    and duration >= YAWN_DURATION
                    and not self.confirmed
                ):

                    self.confirmed = True
                    self.yawn_count += 1
                    new_yawn = True

        if not mouth_valid:
            status = "NO VALID MOUTH"

        elif self.confirmed:
            status = "YAWNING"

        elif self.yawn_start is not None:
            status = "POSSIBLE YAWN"

        else:
            status = "NORMAL"

        return {
            "schema_version": "sg3.v1",
            "frame_id": data["frame_id"],
            "timestamp_ms": sg1_output["timestamp_ms"],
            "timestamp_sec": timestamp,
            "face_valid": data["face_valid"],
            "mouth_valid": mouth_valid,
            "mar": round(mar, 4) if mar is not None else None,
            "yawn_active": self.confirmed and mouth_valid,
            "new_yawn_event": new_yawn,
            "yawn_count": self.yawn_count,
            "yawn_duration_sec": round(duration, 3),
            "status": status
        }


# ==========================================
# BEEP ALERT
# ==========================================

def play_beep():
    # This standalone convenience sound is available on Windows only.
    try:
        import winsound
    except ImportError:
        return

    threading.Thread(
        target=winsound.Beep,
        args=(1000, 500),
        daemon=True
    ).start()


# ==========================================
# VISUALIZATION
# ==========================================

def draw_sg3_result(frame, sg1_output, result):

    height, width = frame.shape[:2]

    if sg1_output["status"] == "OK":

        landmarks = sg1_output[
            "landmarks_xy_normalized"
        ]

        for index in MOUTH_INDICES:

            x, y = landmarks[index]

            px = int(x * width)
            py = int(y * height)

            cv2.circle(
                frame,
                (px, py),
                3,
                (0, 255, 255),
                -1
            )

        box = sg1_output["face_bbox_xyxy"]

        if box is not None:

            x1, y1, x2, y2 = box

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

    if result["yawn_active"]:
        color = (0, 0, 255)

    elif not result["mouth_valid"]:
        color = (0, 165, 255)

    else:
        color = (0, 255, 0)

    mar = result["mar"]

    mar_text = (
        f"{mar:.3f}"
        if mar is not None
        else "N/A"
    )

    lines = [
        "SG-1 + SG-3 Integrated System",
        f"MAR: {mar_text}",
        f"Status: {result['status']}",
        f"Yawn Count: {result['yawn_count']}",
        f"Duration: {result['yawn_duration_sec']:.2f}s",
        "Press Q to stop and save"
    ]

    for i, text in enumerate(lines):

        position = (15, 30 + i * 30)

        cv2.putText(
            frame,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 0, 0),
            4
        )

        cv2.putText(
            frame,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            color,
            2
        )

    # Recording indicator
    cv2.circle(
        frame,
        (width - 85, 25),
        7,
        (0, 0, 255),
        -1
    )

    cv2.putText(
        frame,
        "REC",
        (width - 70, 32),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 0, 255),
        2
    )

    return frame


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--video",
        type=str,
        default=None
    )

    parser.add_argument(
        "--camera",
        type=int,
        default=0
    )

    args = parser.parse_args()

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    # SG-1 detector configuration
    config = DetectorConfig(
        name="lower_resolution",
        input_long_side=192,
        min_face_detection_confidence=0.5,
        min_face_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )

    # Initialize SG-1 and SG-3
    sg1 = SG1FaceLandmarkDetector(
        MODEL_PATH,
        config
    )

    sg3 = SG3YawnDetector()

    # Select webcam or prerecorded video
    if args.video:

        cap = cv2.VideoCapture(args.video)
        source_name = Path(args.video).stem

    else:

        cap = cv2.VideoCapture(
            args.camera,
            cv2.CAP_DSHOW
        )

        source_name = "webcam"

    if not cap.isOpened():

        cap.release()
        sg1.close()

        raise RuntimeError(
            "Unable to open camera or video"
        )

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not math.isfinite(fps) or fps <= 0:
        fps = 25.0

    recording_fps = fps if args.video else 20.0

    # Create output folders
    output_dir = ROOT / "results" / "sg3"
    video_dir = output_dir / "recorded_videos"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    video_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    run_name = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    json_path = output_dir / (
        f"sg3_{source_name}_{run_name}.jsonl"
    )

    csv_path = output_dir / (
        f"sg3_{source_name}_{run_name}.csv"
    )

    video_path = video_dir / (
        f"sg3_{source_name}_{run_name}.mp4"
    )

    frame_id = 0
    start_time = time.monotonic()
    last_timestamp = -1

    writer = None
    recording_size = None
    frames_written = 0
    previous_frame = None
    recording_start = None

    print("SG-1 + SG-3 system started.")
    print("Recording enabled.")
    print("Press Q to stop and save.")
    print("Video will be saved to:")
    print(video_path)

    try:

        with (
            open(json_path, "w", encoding="utf-8") as jf,
            open(csv_path, "w", newline="", encoding="utf-8") as cf
        ):

            csv_writer = None

            while True:

                ret, frame = cap.read()

                if not ret:
                    break

                # Generate timestamp
                if args.video:

                    timestamp_ms = int(
                        frame_id * 1000 / fps
                    )

                else:

                    timestamp_ms = int(
                        (time.monotonic() - start_time)
                        * 1000
                    )

                timestamp_ms = max(
                    timestamp_ms,
                    last_timestamp + 1
                )

                last_timestamp = timestamp_ms

                # SG-1 extracts facial landmarks
                sg1_output = sg1.process(
                    frame,
                    frame_id,
                    timestamp_ms
                )

                # SG-3 detects yawning
                result = sg3.process(sg1_output)

                # Beep upon confirmed yawn
                if result["new_yawn_event"]:

                    print(
                        "Yawn detected:",
                        result["yawn_count"]
                    )

                    play_beep()

                # Save JSONL
                jf.write(
                    json.dumps(result) + "\n"
                )

                # Save CSV
                if csv_writer is None:

                    csv_writer = csv.DictWriter(
                        cf,
                        fieldnames=list(result.keys())
                    )

                    csv_writer.writeheader()

                csv_writer.writerow(result)

                # Draw detection results
                frame = draw_sg3_result(
                    frame,
                    sg1_output,
                    result
                )

                # Initialize MP4 recorder
                if writer is None:

                    height, width = frame.shape[:2]
                    recording_size = (width, height)

                    fourcc = cv2.VideoWriter_fourcc(
                        *"mp4v"
                    )

                    writer = cv2.VideoWriter(
                        str(video_path),
                        fourcc,
                        recording_fps,
                        recording_size
                    )

                    if not writer.isOpened():

                        raise RuntimeError(
                            "Unable to create MP4 recording"
                        )

                    recording_start = time.monotonic()

                if (
                    frame.shape[1],
                    frame.shape[0]
                ) != recording_size:

                    frame = cv2.resize(
                        frame,
                        recording_size
                    )

                # Save prerecorded dataset frames
                if args.video:

                    writer.write(frame)
                    frames_written += 1

                # Save webcam with timing compensation
                else:

                    elapsed = (
                        time.monotonic() - recording_start
                    )

                    target_frames = int(
                        elapsed * recording_fps
                    ) + 1

                    while frames_written < target_frames:

                        if (
                            previous_frame is not None
                            and frames_written < target_frames - 1
                        ):

                            writer.write(previous_frame)

                        else:

                            writer.write(frame)

                        frames_written += 1

                    previous_frame = frame.copy()

                # Display result
                cv2.imshow(
                    "SG-1 + SG-3 Yawn Detection",
                    frame
                )

                frame_id += 1

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), ord("Q")):
                    break

    finally:

        cap.release()

        if writer is not None:
            writer.release()

        sg1.close()
        cv2.destroyAllWindows()

    print("\nProcessing completed.")
    print("Total frames:", frame_id)
    print("Total yawns:", sg3.yawn_count)
    print("Recorded frames:", frames_written)

    print("\nJSONL saved:")
    print(json_path)

    print("\nCSV saved:")
    print(csv_path)

    if (
        frames_written > 0
        and video_path.exists()
        and video_path.stat().st_size > 0
    ):

        print("\nVIDEO SAVED SUCCESSFULLY!")
        print(video_path)

    else:

        print("\nWARNING: Video was not saved.")


if __name__ == "__main__":
    main()
