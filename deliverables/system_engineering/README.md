# System Engineering Document
The [completed team DOCX](OEL_Drowsiness_System_Engineering_Completed.docx) and [original engineering plan](../../system_engineering_plan.md) are preserved as submitted by the team. The December 10 plan predates the December 16 integration. Read the following corrections with it.

| Topic | Current implementation or evidence |
| --- | --- |
| Launch and display | From the repository root, run `./scripts/setup_jetson.sh` once and `./scripts/run_driveguard.sh --camera 0` for the PySide6 dashboard. The older Tk/SG6 runner is historical. |
| Vision pipeline | The integrated app uses one CPU MediaPipe model, EAR-only SG2, the causal SG3 adapter, SG4 TemporalEngine, SG5 Method C and the SG6 watchdog. See [current architecture](../../docs/FINAL_ARCHITECTURE.md). |
| Physical alerts | The runtime exposes software requests. Safe wiring, GPIO actuation, LED, buzzer and complete alert latency remain unverified. |
| Jetson evidence | 20.10 FPS capture plus processing over 100 no-face frames and 19.96 FPS during a separate five-minute capture/inference probe. Both exclude GUI and physical alerts. The historical YuNet/Haar results are detector-only. See [benchmarks](../../docs/FINAL_BENCHMARK_RESULTS.md). |
| Remaining validation | Long-run stability, reliable live sustained eye closure, broader recovery, and owner acceptance remain open. No release or automotive acceptance follows from the plan. |
