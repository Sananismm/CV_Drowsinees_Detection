# DriveGuard prototype user manual

DriveGuard is an academic engineering prototype, not a certified automotive safety system. Never rely on it as the sole means of monitoring a driver. Physical alerts are unavailable.

From the repository root, `./scripts/setup_jetson.sh` creates an isolated environment and verifies the pinned official model. `./scripts/run_driveguard.sh` opens camera 0. Use `./scripts/run_driveguard.sh --camera 1` for a different camera or `./scripts/run_driveguard.sh --video /path/to/video.mp4` for recorded input. Set `DRIVEGUARD_VENV` consistently for setup and launch to select a different virtual environment.

Start, Stop and Reset session control the pipeline. Camera settings persists the camera index, requested resolution and landmark overlay; Open video selects a file and Use camera returns to the configured camera. Settings are stored in `~/.config/driveguard/settings.json` (or `$XDG_CONFIG_HOME/driveguard/settings.json`). Fullscreen toggles the window. Events opens locally saved transition history, supports text filtering and offers CSV and JSON exports of the most recent 10,000 records. Diagnostics displays best-effort machine readings; missing readings are not estimates. A camera disconnect displays a sensor fault and triggers periodic reconnection attempts; reconnection creates a fresh inference session. Video end is displayed as unavailable. A blocked native camera read can still delay shutdown; this remains a limitation.

`./scripts/run_demo.sh drowsy` opens synthetic replay. Other scenarios are `alert`, `face_lost`, `noisy`, and `yawns_nods`. The interface labels simulation prominently. Synthetic results do not use a camera, write history, or operate GPIO. Stop closes the replay; Start starts it again. Demo results do not establish real-world accuracy.

A green NORMAL state is trusted only while observation status is OK. Insufficient evidence, sensor fault or stale delivery is shown as UNAVAILABLE; a retained state is not a current assessment. The closed-eye fraction is EAR-based, not a validated P80 measurement. The evidence score is not a calibrated probability.

By default, the app stores transition events in `~/.local/share/driveguard/history.sqlite3` (or `$XDG_DATA_HOME/driveguard/history.sqlite3`). The database is created with owner-only permissions and retains at most 100 sessions and 10,000 events. It contains timestamps, session identifiers, state, status, score and reason. It does not store video, images or landmark histories. Exported files contain these same event fields and should be handled as sensitive. Stale delivery caused by an inference hang is displayed but is not yet recorded in history; counts and durations cannot be treated as complete analytics.

## Evaluation material

See the [submission inventory](../deliverables/README.md) for recording scope and the [architecture](FINAL_ARCHITECTURE.md) for live module provenance. The software alert request is observable in regression evidence. Physical GPIO stays inactive.
