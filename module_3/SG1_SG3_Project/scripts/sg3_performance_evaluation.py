
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

csv_path = ROOT / "results" / "sg3" / "algorithm_comparison.csv"

df = pd.read_csv(csv_path)

# Preliminary visual ground-truth counts
ground_truth = {
    "driver_sample_01.mp4": 3,
    "driver_sample_02.mp4": 3,
    "driver_sample_03.mp4": 4,
    "driver_sample_04.mp4": 3,
    "driver_sample_05.mp4": 4
}

df["Observed_Yawns"] = df["Video"].map(ground_truth)

# Provisional matched events from visual assessment
matched_events = {
    "driver_sample_01.mp4": 2,
    "driver_sample_02.mp4": 3,
    "driver_sample_03.mp4": 3,
    "driver_sample_04.mp4": 3,
    "driver_sample_05.mp4": 4
}

df["Provisional_TP"] = df["Video"].map(matched_events)

results = []

for method in ["A", "B"]:

    actual = int(df["Observed_Yawns"].sum())
    detected = int(df[f"Method_{method}_Yawns"].sum())

    tp = int(df["Provisional_TP"].sum())
    fp = detected - tp
    fn = actual - tp

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    results.append({
        "Method": method,
        "Observed Yawns": actual,
        "Detected Yawns": detected,
        "True Positives": tp,
        "False Positives": fp,
        "False Negatives": fn,
        "Precision (%)": round(precision * 100, 2),
        "Recall (%)": round(recall * 100, 2),
        "F1-Score (%)": round(f1 * 100, 2)
    })

result_df = pd.DataFrame(results)

print("=" * 80)
print("SG-3 PRELIMINARY PERFORMANCE EVALUATION")
print("=" * 80)

print("\nVisual Ground Truth Comparison:\n")

print(df[[
    "Video",
    "Observed_Yawns",
    "Method_A_Yawns",
    "Method_B_Yawns"
]].to_string(index=False))

print("\nPerformance Metrics:\n")

print(result_df.to_string(index=False))

print("\nNote: Metrics are based on provisional visual")
print("annotations and assumed event matches.")

output_path = ROOT / "results" / "sg3" / "performance_evaluation.csv"

result_df.to_csv(output_path, index=False)

print("\nResults saved to:", output_path)
