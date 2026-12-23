# Current prototype architecture

Camera or file → one SG1 MediaPipe Face Landmarker → SG2 EAR and SG3 causal mouth adapter → actual SG4 TemporalEngine through the availability bridge → SG5 Method C → SG6 status-aware delivery watchdog → dashboard. A worker owns capture and inference; the GUI reads a single latest result, and a separate thread polls the arrival-clock watchdog. Camera reconnection creates a new pipeline and session. The event service stores selected state/status transitions in bounded local SQLite; it does not persist frames or landmarks.

Simulation instead replays synthetic SG4 inputs through actual SG4 and SG5, is clearly labeled, writes no live history, and has no camera or GPIO access. The SG3/SG4 bridge and SG6 fault semantics still require their subgroup owners' acceptance. This document describes the implemented prototype, not completion of the full intended product.

## SG3 provenance after PR #55

The [standalone SG3 project](../module_3/README.md) is available on main. The production-shaped prototype retains [the documented causal adapter](../module_5/midterm/sg3_adapter.py) and [availability bridge](../module_5/midterm/sg4_bridge.py). The standalone post-confirmation flag would double-apply the SG4 debounce and its normalized geometry changes the operating point. No head pose is supplied by the current bridge.
