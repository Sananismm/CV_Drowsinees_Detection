
import cv2
import mediapipe as mp
import numpy as np
import math
import time
import urllib.request
import os
import winsound
import threading

from pathlib import Path
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Detection settings
START_THRESHOLD = 0.50
HOLD_THRESHOLD = 0.45
YAWN_DURATION = 1.5
MAX_GAP = 0.20

# Model location
MODEL_PATH = str(Path.home() / "face_landmarker.task")

# Download model if missing
if not os.path.exists(MODEL_PATH):
    print("Downloading MediaPipe model...")

    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/"
        "face_landmarker/face_landmarker/float16/1/"
        "face_landmarker.task",
        MODEL_PATH
    )

# Initialize MediaPipe
options = vision.FaceLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1
)

detector = vision.FaceLandmarker.create_from_options(options)

# Calculate distance between landmarks
def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

# Calculate Mouth Aspect Ratio
def calculate_mar(lm):

    width = distance(lm[61], lm[291])

    if width < 1e-6:
        return np.nan

    gaps = [
        distance(lm[13], lm[14]),
        distance(lm[82], lm[87]),
        distance(lm[312], lm[317])
    ]

    return sum(gaps) / (3 * width)

# Open webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    detector.close()
    raise RuntimeError("Cannot open webcam.")

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Video recording settings
filename = time.strftime(
    "Live_Yawn_Detection_%Y%m%d_%H%M%S.mp4"
)

output_path = str(Path.home() / filename)

recording_fps = 20.0

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

out = cv2.VideoWriter(
    output_path,
    fourcc,
    recording_fps,
    (640, 480)
)

if not out.isOpened():
    cap.release()
    detector.close()
    raise RuntimeError("Cannot create video file.")

# Initialize variables
yawn_count = 0
open_start = None
last_seen = None
counted = False

session_start = time.monotonic()
last_timestamp_ms = -1

recording_start = None
frames_written = 0
previous_frame = None

print("Webcam started.")
print("Recording started.")
print("Press Q to stop and save.")
print("Saving video to:", output_path)

try:

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Cannot read webcam frame.")
            break

        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (640, 480))

        now = time.monotonic()

        rgb = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp_ms = max(
            last_timestamp_ms + 1,
            int((now - session_start) * 1000)
        )

        last_timestamp_ms = timestamp_ms

        result = detector.detect_for_video(
            image, timestamp_ms
        )

        mar = np.nan
        elapsed = 0.0
        status = "FACE NOT DETECTED"
        color = (0, 165, 255)

        if result.face_landmarks:

            lm = result.face_landmarks[0]

            mar = calculate_mar(lm)

            h, w = frame.shape[:2]

            # Draw mouth landmarks
            for idx in [
                61, 291, 13, 14,
                82, 87, 312, 317
            ]:

                x = int(lm[idx].x * w)
                y = int(lm[idx].y * h)

                cv2.circle(
                    frame,
                    (x, y),
                    3,
                    (0, 255, 255),
                    -1
                )

            if np.isfinite(mar):

                # Start checking mouth opening
                if open_start is None:

                    if mar >= START_THRESHOLD:
                        open_start = now
                        last_seen = now
                        counted = False

                elif mar >= HOLD_THRESHOLD:
                    last_seen = now

                elif now - last_seen > MAX_GAP:
                    open_start = None
                    last_seen = None
                    counted = False

                # Check yawn duration
                if open_start is not None:

                    elapsed = now - open_start

                    if (
                        elapsed >= YAWN_DURATION
                        and mar >= HOLD_THRESHOLD
                    ):

                        if not counted:

                            yawn_count += 1
                            counted = True

                            # Beep alert
                            threading.Thread(
                                target=winsound.Beep,
                                args=(1000, 500),
                                daemon=True
                            ).start()

                            print(
                                "Yawn detected! Total:",
                                yawn_count
                            )

                    if counted:
                        status = "YAWN DETECTED"
                        color = (0, 0, 255)

                    else:
                        status = "Checking mouth opening"
                        color = (0, 255, 255)

                else:
                    status = "No yawn"
                    color = (0, 255, 0)

            else:
                open_start = None
                last_seen = None
                counted = False

        else:
            open_start = None
            last_seen = None
            counted = False

        # Display MAR
        mar_text = (
            f"MAR: {mar:.3f}"
            if np.isfinite(mar)
            else "MAR: N/A"
        )

        cv2.putText(
            frame,
            mar_text,
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 0),
            2
        )

        # Display detection status
        cv2.putText(
            frame,
            status,
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )

        # Display yawn counter
        cv2.putText(
            frame,
            f"Yawn Count: {yawn_count}",
            (20, 115),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        # Display duration
        cv2.putText(
            frame,
            f"Duration: {elapsed:.1f}s",
            (20, 155),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        # Red recording indicator
        cv2.circle(
            frame,
            (550, 30),
            7,
            (0, 0, 255),
            -1
        )

        cv2.putText(
            frame,
            "REC",
            (565, 36),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )

        cv2.putText(
            frame,
            "Press Q to stop and save",
            (20, 460),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

        # Record video with timing compensation
        record_now = time.monotonic()

        if recording_start is None:
            recording_start = record_now
            previous_frame = frame.copy()

        target_frames = int(
            (record_now - recording_start)
            * recording_fps
        ) + 1

        while frames_written < target_frames:

            if frames_written == target_frames - 1:
                out.write(frame)
            else:
                out.write(previous_frame)

            frames_written += 1

        previous_frame = frame.copy()

        # Display webcam
        cv2.imshow("Live Yawn Detection", frame)

        # Press Q to stop and save
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or key == ord("Q"):
            break

finally:

    cap.release()
    out.release()
    detector.close()
    cv2.destroyAllWindows()

    print("\nRecording finished!")
    print("Total yawns detected:", yawn_count)
    print("Video saved at:", output_path)

    if frames_written > 0 and os.path.isfile(output_path):
        print("Video file successfully created.")
        print("Opening video location...")

        os.startfile(str(Path.home()))

    else:
        print("ERROR: No video frames were saved.")
