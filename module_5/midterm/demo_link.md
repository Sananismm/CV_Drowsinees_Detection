# SG5 demonstration video

**Video (Google Drive):** <!-- TODO: paste the Drive share link here --> LINK_HERE

| Field | Value |
| --- | --- |
| Recorded on | 28 November 2026 |
| Device | PC, Python 3.11, pinned packages in [code/requirements.txt](code/requirements.txt) |
| Same footage as the 28 Oct evaluation? | No. Re-generated from the same code and commands after the evaluation |
| Length | 3 min 15 s, 1280×720 |
| Decision configuration | `midterm_c_v2` (the configuration shown at the midterm). The later v3 physiology thresholds reach WARNING earlier, at 55.7 s, in the drowsy scenario; see [DECISION_RATIONALE.md](DECISION_RATIONALE.md) |

## What the video shows

| Part | Content | How it was produced |
| --- | --- | --- |
| 1. Drowsy scenario | NORMAL → WARNING (63.6 s) → DROWSY (75.5 s), buzzer requested | `run_demo.py --scenario drowsy`: real SG4 `TemporalEngine` on scripted cues. The video is a visualisation of the produced `sg4_stream.jsonl` / `sg6_stream.jsonl`; every value on screen comes from those files |
| 2. Face lost | State held as untrusted, alerts suppressed, sensor fault requested | `run_demo.py --scenario face_lost`, visualised the same way |
| 3. Saved driver videos | SG1 → SG2 → SG3 adapter → SG4 → SG5 overlay on the five clips in `module_1/data/videos/` | Direct `annotated.mp4` output of `run_pipeline.py --annotated`, only rescaled and joined |

Parts 1 and 2 use scripted input, not a real drowsy driver. The saved clips
are 19–29 s, shorter than SG4's 60 s PERCLOS window, so they reach WARNING at
most, and they have no ground-truth labels. Commands are in
[code/README.md](code/README.md).

The same video is attached to the subgroup email
(`CS-477 Midterm Demo – Group <No.> – SG-5`).
