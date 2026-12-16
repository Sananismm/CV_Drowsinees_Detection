# Backup provenance

The source in this directory was prepared and executed locally on 28 October 2026 and first packaged in the shared SG1 submission on 16 December 2026. Existing measured CSVs remain under `module_1/results/fallback_20261028/`.

`demo.py` runs the independent detector; `fallback_detector.py` implements preprocessing, SSD selection, 68-point regression and rendering; `download_models.py` acquires upstream assets and records a manifest. See [installation](../README.md) and [disclosure](../../ATTRIBUTION.md).

The pinned Windows wheel is copied unchanged from the historical local installation specification. Its hash pins that particular wheel, so a different Python/OS/architecture may not have a matching artifact. Do not remove the hash and silently assume an equivalent build. Official dlib source builds are a separate installation path.
