# Repository audit and pull request disposition

The remote main baseline was `59061bcfe24c588a764fbf8a38e474a44c5ceaac`. PRs [#46](https://github.com/Sananismm/CV_Drowsinees_Detection/pull/46) and [#55](https://github.com/Sananismm/CV_Drowsinees_Detection/pull/55) were already merged. The older local course checkout has untracked subgroup files and was left in place. The submission patch uses a dedicated checkout. No tags or GitHub releases existed at initial audit.

| Open PR | Disposition |
| --- | --- |
| [#45](https://github.com/Sananismm/CV_Drowsinees_Detection/pull/45) | Historical draft duplicates SG1–SG5 in a second SG6 tree and restores an older runner. Current app and watchdog are on main via #46. Preserve as historical evidence. Its video-link file says the evaluation video was unavailable. |
| [#11](https://github.com/Sananismm/CV_Drowsinees_Detection/pull/11) | Main already runs the SG4 TemporalEngine, schema, configuration and tests. Branch-only evaluation tooling and notes are supplemental, and owner acceptance remains open. The compared runtime YAML change on `saman` is a comment. |
| [#22](https://github.com/Sananismm/CV_Drowsinees_Detection/pull/22) | SG5 midterm report redesign and generated evidence. It does not change the final runtime. |
| [#1](https://github.com/Sananismm/CV_Drowsinees_Detection/pull/1) | Historical synthetic SG5 Week 5 experiment. The integrated runtime uses the audited Method C implementation. |

Branch comparison found no unique commits on `release/driveguard-v1`, `sg2-midterm-integration`, `sg3`, `sg5-midterm-integration`, or `sharjeel`. Other subgroup branches preserve historical tests, notebooks, reports, tuning or deliverable evidence. SG1’s recorded montage is indexed directly at its source commit. SG5 post-midterm has alternate thresholds and a video placeholder. This audit did not promote those thresholds or bulk-merge legacy source paths.

PR #55 contains copies of driver footage, SG1 code and multiple revisions of the SG3 output. These copies remain available to reproduce the standalone subgroup work. Only tracked interpreter caches were removed. Identifiable media already in history is not re-uploaded by this change. Publication authorization for a new release asset remains a separate check.

Issue [#20](https://github.com/Sananismm/CV_Drowsinees_Detection/issues/20) remains open for subgroup contract acceptance and target verification. Related camera/integration, GUI, physical GPIO/alert latency, final demonstration, evaluation and documentation issues remain tracked. [Acceptance evidence](FINAL_TEST_REPORT.md) and [dependency posture](SECURITY_AUDIT.md) document current limits.
