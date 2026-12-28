# Final academic submission checklist

Audit baseline `59061bcfe24c588a764fbf8a38e474a44c5ceaac`. GitHub Actions [51332686651](https://github.com/Sananismm/CV_Drowsinees_Detection/actions/runs/51332686651) passed both jobs. PRs #46 (integrated prototype) and #55 (standalone SG3) are merged.

| Requirement | Status | Location and remaining work |
| --- | --- | --- |
| A. System Engineering Document | PASS | [Original team DOCX and implementation supplement](deliverables/system_engineering/README.md). The preserved December 10 plan is in [deliverables/system_engineering](deliverables/system_engineering/system_engineering_plan.md). |
| B. Face-Off presentation | PASS | [Five-slide PPTX](deliverables/face_off/DriveGuard_Competition_Pitch.pptx). The project lead selected this deck for submission. Native PowerPoint opened all five slides. |
| C. Subgroup demo videos | PASS | [Six actual final MP4s](deliverables/README.md) in subgroup midterm directories. All passed playback checks and fit below 100 MB. SG6 device provenance remains open. |
| D. End-to-end demonstration video | PROTOTYPE DEMO PROVIDED | Project lead selected the [SG6 recording](embedded_6/midterm/SG6_Demo_Final.mp4). The clip covers live dashboard behavior. A complete startup-to-shutdown walkthrough remains unavailable. [Demo scope](deliverables/demos/end_to_end/README.md) |
| E. Subgroup source | PASS | [Six-module directory and instructions](README.md#subgroups). Demo completion is tracked under C. |
| F. Integrated source | PASS | [Runtime composition](app/pipeline.py), [watchdog/runtime](app/runtime.py) and [architecture](docs/FINAL_ARCHITECTURE.md). Device acceptance is tracked separately. |
| G. Official GitHub Release | [`v1.0-final`](https://github.com/Sananismm/CV_Drowsinees_Detection/releases/tag/v1.0-final) | Academic submission authorized by the project lead with the documented prototype scope and open acceptance criteria. |
| Live sustained eye closure | FAIL | Some guided marked closures were missed. Software-only override tests do not resolve input classification. |
| Physical GPIO/buzzer/LED, extended stability, owner sign-off | NEEDS VERIFICATION | [Issue #20](https://github.com/Sananismm/CV_Drowsinees_Detection/issues/20) and [test report](docs/FINAL_TEST_REPORT.md). |
| Deployed dependency remediation | FAIL | [Target dependency findings](docs/SECURITY_AUDIT.md) remain open. |
