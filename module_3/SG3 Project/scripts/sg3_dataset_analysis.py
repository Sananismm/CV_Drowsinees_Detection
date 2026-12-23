
import cv2
import pandas as pd
from pathlib import Path

# Dataset folder
DATA_PATH = Path(
    r"C:\Users\hp\OneDrive\Desktop\SG1_SG3_Project\data"
)

videos = sorted(DATA_PATH.glob("driver_sample_*.mp4"))

results = []

if not videos:
    raise FileNotFoundError("No dataset videos found.")

for video in videos:

    cap = cv2.VideoCapture(str(video))

    if not cap.isOpened():
        print(f"Error opening {video.name}")
        continue

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    duration = frames / fps if fps > 0 else 0
    size = video.stat().st_size / (1024 ** 2)

    results.append({
        "Video": video.name,
        "Resolution": f"{width}x{height}",
        "FPS": round(fps, 2),
        "Total Frames": frames,
        "Duration(s)": round(duration, 2),
        "Size(MB)": round(size, 2)
    })

    cap.release()

if not results:
    raise RuntimeError("No videos could be analyzed.")

df = pd.DataFrame(results)

print("=" * 85)
print("SG-3 REAL DATASET ANALYSIS")
print("=" * 85)

print("\nDataset Source: NITYMED")
print("Provided by: SG-1")
print("Input Type: Real Driver Videos")
print("Conditions: Nighttime Recording")
print("Synthetic Data: None")

print("\nVIDEO SPECIFICATIONS\n")

print(df.to_string(index=False))

print("\n" + "=" * 85)
print("DATASET SUMMARY")
print("=" * 85)

print("Total Videos:", len(df))
print("Total Frames:", df["Total Frames"].sum())
print("Total Duration (s):", round(df["Duration(s)"].sum(), 2))
print("Total Size (MB):", round(df["Size(MB)"].sum(), 2))

# Save dataset analysis
output_path = DATA_PATH.parent / "results" / "sg3"

output_path.mkdir(parents=True, exist_ok=True)

csv_path = output_path / "dataset_analysis.csv"

df.to_csv(csv_path, index=False)

print("\nResults saved to:", csv_path)
print("\nDATASET ANALYSIS COMPLETED")
