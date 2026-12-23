# SG-1 demonstration evidence

[Play/download demo_video.mp4](demo_video.mp4). The video is a 20-second montage of five retained annotated outputs (100 frames per source, 25 FPS) generated on 27 October 2026 using the 192-pixel MediaPipe preset. It was assembled for this submission on 16 December. It is a recorded prototype demonstration; exact correspondence to what the examiner saw is not verified. It shows face boxes and 478 landmark dots, not drowsiness ground truth or a measured real-time benchmark. Rendering/encoding were outside the reported benchmark runs.

Sources, in montage order: `P10427801_na`, `P1043061_na`, `P1043079_na`, `P1043080_na`, `P1043128_na`, first 100 frames each. Source: NITYMED, Nikos Petrellis / ESDA Lab, University of the Peloponnese; [official dataset and citation instructions](https://datasets.esdalab.ece.uop.gr/). See [ATTRIBUTION.md](ATTRIBUTION.md).

For the executable live or saved-input demonstration, use [code/README.md](code/README.md). Show both a returned face and a no-face case; explain the schema and configuration. Source `P1043079_na` frame 576 is a real black-frame NO_FACE example; it is outside these 100-frame excerpts. A successful preview does not validate every landmark.

`demo_manifest.json` records the input annotated-file hashes, output hash, dimensions and decoded frame count. The montage and file hashes preserve traceability; they do not establish a new accuracy evaluation.

## Additional SG-1 demo

[Play/download facial_landmarks.mp4](../rename_video/facial_landmarks.mp4). This 18.24-second video was added on 23 December 2026 as additional demonstration footage.
