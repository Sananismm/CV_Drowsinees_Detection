# DriveGuard audit (work in progress)

This is an academic prototype, not a certified automotive safety product. Release is blocked until the complete brief is implemented and verified. Issue #20 stays open; no owner acceptance is implied.

| Severity | Finding and affected area | Current disposition / verification |
|---|---|---|
| Critical | Live drowsiness and alert behavior have not been accepted with a real operator on this Jetson; SG3 and SG4 adaptations require owner review. | Open. A 20-frame no-face run only demonstrated no-face handling. |
| Critical | No physical buzzer/LED wiring has been verified; no production alert actuation is implemented. | Open. UI explicitly reports GPIO unavailable; no pins were driven. |
| High | Delivery stops, camera failure, and GUI event-loop failure need comprehensive independent watchdog and recovery validation. | Prototype displays stale/fault from a UI timer; camera reconnection and independent hardware supervision remain open. |
| High | Prototype lacks session logging, analytics, export, full settings, demo mode and complete UI. | Open. Do not claim production readiness. |
| High | Existing SG3 causal geometry and SG4 hard-state bridge are not owner-approved; thresholds have not been independently calibrated. | Open; preserve issue #20 and existing thresholds. |
| High | Clean Jetson setup and dependency consistency have not been tested. Current isolated environment uses system OpenCV and intentionally incomplete MediaPipe package dependencies. | Candidate requirements and setup provided, unverified. `pip check` reports missing packages in the discovery environment. |
| Medium | Current SG1 forces strictly increasing detector timestamps; duplicate source times can be advanced by 1 ms. | Existing behavior retained; source-clock separation needs further review. |
| Medium | SG4 EAR-derived closure fraction is not validated P80; SG5 score is not a probability. | Prototype labels values as engineering observations. Independent labelled testing remains open. |
| Medium | Existing SG5 PC runner writes observation streams and optionally images/video. | Prototype dashboard does not save frames or landmarks. Privacy and retention audit remains incomplete. |

No comprehensive security audit or full repository audit has yet been completed. Existing historical Haar 31.65 ms and YuNet 17.89 ms figures are detector-only measurements, not comparable to full pipeline FPS.
