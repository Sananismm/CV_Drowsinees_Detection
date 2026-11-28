"""Regenerate the two Week 5 synthetic drives with SG4's 60-second PERCLOS window.

The Week 5 drives compute PERCLOS over 30 s, but the real SG4 TemporalEngine
(module_4/config/sg4_v1.yaml, perclos_window_s: 60) and the PERCLOS literature
(Dinges & Grace 1998, 1-minute P80) use 60 s. Thresholds taken from that
literature are only comparable on a 60 s PERCLOS signal, so these drives keep
the same scenarios, seeds, noise and labels and change only the window.

Run from the repository root:
    python module_5/midterm/data/make_sg4_aligned_drives.py
"""
import csv
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENERATOR = HERE.parents[1] / "SG5_drowsiness_decision" / "data" / "make_synthetic_data.py"
PERCLOS_WINDOW_S = 60

spec = importlib.util.spec_from_file_location("week5_generator", GENERATOR)
week5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(week5)

DRIVES = {
    # Same arguments as the Week 5 generator's __main__ block.
    "drive1_synthetic_w60.csv": dict(duration=300, seed=1, microsleeps=[(75, 2.2)],
                                     d_points=[(0, .1), (100, .1), (160, 1), (210, 1), (215, .1), (300, .1)]),
    "drive2_synthetic_w60.csv": dict(duration=240, seed=2, talking=[(0, 80)], glare=[(165, 240)],
                                     d_points=[(0, .1), (80, .1), (85, .55), (160, .55), (165, .1), (240, .1)]),
}

if __name__ == "__main__":
    for name, kwargs in DRIVES.items():
        rows = week5.make_drive(perclos_window_s=PERCLOS_WINDOW_S, **kwargs)
        with (HERE / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"saved {HERE / name} ({len(rows)} rows, PERCLOS window {PERCLOS_WINDOW_S} s)")
