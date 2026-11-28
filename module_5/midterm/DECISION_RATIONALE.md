# SG5 decision rationale: why each threshold is what it is

SG5 turns SG4's temporal eye and yawn measurements into `NORMAL`, `WARNING`
or `DROWSY`. This document gives the **physiological reason** and a **source**
for every decision parameter in [`engine.py`](engine.py), and records what was
changed after the midterm to make the rules biologically consistent.

SG5 does not see pixels or landmarks. Eye closure itself is decided upstream
(SG2's eye aspect ratio, EAR ≈ 0.2 for a closed eye, Soukupová & Čech 2016),
and SG4 converts it into the time-based measures below. SG5's job is to decide
what those measures mean for the driver.

## 1. How drowsiness shows on the face, in the order it appears

Falling asleep at the wheel is gradual. Sleep pressure first changes **blink
behaviour**, then **sustained eyelid closure**, and only near sleep onset do
**microsleeps** and loss of postural tone (head nodding) occur.

| Stage | Observable sign | SG4 field used by SG5 | How SG5 treats it |
| --- | --- | --- | --- |
| Early fatigue | Yawning; blinks get longer | `yawn_count`, `long_blinks` | Weak evidence, WARNING at most |
| Drowsy | Eyelids closed a larger share of the time | `perclos` | Main evidence, can reach DROWSY |
| Sleep onset | Eyes shut for over a second (microsleep) | `eye_closure_s` | Immediate DROWSY override |
| Sleep onset | Head nods | not yet provided by SG4 | Planned (see section 5) |

This ordering is why the cues get different weights in method C
(0.45 PERCLOS, 0.20 eye closure, 0.20 long blinks, 0.15 yawns) and why only the
eye-closure cue can override the smoothed score.

## 2. Parameters and their sources

### PERCLOS: main cue

PERCLOS is the proportion of time the eyelids are at least 80 % closed (P80).
In the NHTSA/FHWA validation work it was the ocular measure that best tracked
lapses on the psychomotor vigilance task (Dinges & Grace 1998), using a
**1-minute window**. Wierwille et al. (1994) proposed **PERCLOS ≥ 0.15 as
drowsy** and **0.075–0.15 as questionable**.

| Parameter | Midterm (v2) | Now (v3) | Reason |
| --- | --- | --- | --- |
| SG4 PERCLOS window | 60 s (SG4); 30 s in the synthetic test drives | 60 s in both | The literature thresholds are defined on 1-minute PERCLOS. A 30 s window doubles the effect of one long blink, so the test data now matches SG4 (`perclos_window_s: 60`, P80 in `module_4/config/sg4_v1.yaml`) |
| A: WARNING at PERCLOS ≥ | 0.10 | **0.075** | Lower bound of Wierwille's "questionable" band |
| A: DROWSY at PERCLOS ≥ | 0.22 | **0.15** | Wierwille's drowsy criterion. 0.22 had no source and delayed detection |
| C: PERCLOS evidence ramp | 0.05 → 0.30 | **0.075 → 0.15** | No PERCLOS evidence below "questionable"; full PERCLOS evidence at the drowsy criterion |

In C, PERCLOS at 0.15 contributes its full 0.45 weight, which is enough for
WARNING (entry 0.20) but **not on its own for DROWSY** (entry 0.65). DROWSY in C
needs PERCLOS plus long blinks or a lengthening closure. Reaching DROWSY should
need more than one eyelid measure, because PERCLOS also rises with
glare, squinting and detector noise.

### Eye closure duration: microsleep override

| Parameter | Value | Reason |
| --- | --- | --- |
| Start of closure evidence | 0.40 s | Spontaneous blinks of an alert person last about 100–400 ms. Longer closures are associated with sleepiness (Stern et al. 1994; Caffier et al. 2003) |
| Full closure evidence | 2.0 s | Well inside the microsleep range |
| `microsleep_s` override → DROWSY | **1.5 s** (kept) | A microsleep is a 1–15 s episode of sleep-like EEG with closed eyes (Hertig-Godeschalk et al. 2020). Driving errors already appear around closures ≥ 0.5 s (Boyle et al. 2008) |

**Why the override is still 1.5 s and not 1.0 s:** we tested 1.0 s. It caught the
gradual episode much earlier (0.6 s), but on the SG4-aligned drives it raised
false DROWSY onsets from 1 to 3. Long blinks get longer as drowsiness builds
(Schleicher et al. 2008), and in the drives some last over a second, which
triggers a 1.0 s override. 1.5 s keeps a margin above the long-blink
range while staying in the microsleep range. At 100 km/h, 1.5 s is about 42 m
driven with closed eyes. Real recordings must confirm this choice
(section 4).

### Long blinks

| Parameter | Value | Reason |
| --- | --- | --- |
| Long blink definition (SG4) | ≥ 0.5 s | Longer than any normal blink; blink duration is one of the most reliable ocular signs of sleepiness (Caffier et al. 2003; Schleicher et al. 2008) |
| Window (SG4) | 30 s | SG5 interface contract |
| A: WARNING at | ≥ 3 per 30 s | Repeated, not single, long blinks |
| C ramp | 1 → 6 per 30 s | One long blink is normal; six in 30 s is sustained |

### Yawning: early and unreliable

Yawns are long, stereotyped actions of about 6 s (Provine 1986) and often come
before drowsiness. They are also triggered by boredom and by seeing others
yawn, and the mouth detector mistakes talking for yawning. So:

- C gives yawns the smallest weight (0.15), **below the 0.20 WARNING entry**.
  Yawning alone can never raise C's state; it only adds to eye evidence.
- A raises WARNING at ≥ 2 yawns per 60 s, never DROWSY.
- A regression test (`test_yawning_alone_cannot_raise_c`) enforces this.

### Timing: smoothing, confirmation and recovery

| Parameter | Value | Reason |
| --- | --- | --- |
| Smoothing time constant | 2 s | Shorter than any meaningful change in drowsiness, longer than a single blink |
| Upward confirmation | 1 s | Evidence must persist beyond one blink before warning |
| Lower-risk release | 3 s | Drowsiness does not end when the eyes reopen. Sleep pressure is still there, and one alert glance after a microsleep is not recovery. Releasing slowly also avoids on-off alarms |
| Entry/exit hysteresis | 0.20/0.14 WARNING, 0.65/0.53 DROWSY | Prevents flicker around a threshold |
| Max gap / min quality | 0.5 s / 0.55 | When the eyes cannot be seen, SG5 reports insufficient evidence instead of assuming the driver is awake |

## 3. Effect of the change (synthetic development data)

Re-run with `python -m module_5.midterm.evaluate --plot --dataset sg4_aligned`
(full tables in [README.md](README.md#reproduce-the-controlled-comparison-and-tests)).

| Configuration | Accuracy | Episodes detected | Microsleep delay | Gradual-episode delay | False DROWSY time |
| --- | ---: | ---: | ---: | ---: | ---: |
| C v2 (midterm) | 71.0 % | 2/2 | 1.3 s | 21.9 s | 11.7 s |
| **C v3 (now)** | 70.3 % | 2/2 | 1.3 s | **18.2 s** | 25.4 s |
| **A v3 (backup)** | 63.1 % | 2/2 | 1.3 s | **9.6 s** | 20.2 s |

The literature thresholds detect the gradual drowsy episode earlier. The cost is
more false DROWSY time over the 540 s of driving. We accept that trade, because
a missed or late drowsiness alert can cause a crash, while a false alert only
annoys the driver. Accuracy barely changes. The false alarms come partly from
the generator: its 2 % random eye-reading errors give the alert driver a PERCLOS
tail up to about 0.13, which these drives cannot separate from real eyelid
closure.

**Saved driver videos.** With v3, the SG1→SG5 pipeline now reaches DROWSY on
clips 2, 3 and 5 (17–21 s in), where v2 stopped at WARNING. These clips have
no drowsiness labels, so this cannot be scored. SG2's EAR threshold sometimes
reads open eyes as closed, which raises PERCLOS. The result is what a more
sensitive PERCLOS rule should do given that input, but SG2 calibration needs to
be checked before it is read as correct detection.

## 4. Limits and what must still be validated

- Both drives are **synthetic**. Their labels come from a scripted drowsiness
  level, not from people. None of the numbers above is real-driver accuracy.
- The thresholds come from studies of drivers whose eyelids were measured
  with dedicated equipment. Camera-based EAR → PERCLOS (SG2/SG4) may read
  differently, so SG2's EAR threshold calibration directly affects SG5.
- Next validation step: real recordings with Karolinska Sleepiness Scale
  ratings (Åkerstedt & Gillberg 1990) as the drowsiness reference, to check
  0.15 PERCLOS and the 1.5 s override on this camera pipeline.

## 5. Planned: head nodding

Head nods (a slow forward pitch followed by a jerk back) happen when postural
muscle tone is lost at sleep onset, so they are a late, specific sign
(reviewed in Sikander & Anwar 2019). SG4 has a `nod_count` field, but the
current SG1→SG4 path reports `head_available = False`. Once head pose is
available, nods should only **confirm** DROWSY together with eye evidence,
never trigger it alone, because looking down at the dashboard looks similar.

## References

- Åkerstedt, T., & Gillberg, M. (1990). Subjective and objective sleepiness in the active individual. *International Journal of Neuroscience*, 52(1–2), 29–37.
- Boyle, L. N., Tippin, J., Paul, A., & Rizzo, M. (2008). Driver performance in the moments surrounding a microsleep. *Transportation Research Part F*, 11(2), 126–136.
- Caffier, P. P., Erdmann, U., & Ullsperger, P. (2003). Experimental evaluation of eye-blink parameters as a drowsiness measure. *European Journal of Applied Physiology*, 89(3–4), 319–325.
- Dinges, D. F., & Grace, R. (1998). *PERCLOS: A valid psychophysiological measure of alertness as assessed by psychomotor vigilance* (FHWA-MCRT-98-006). Federal Highway Administration.
- Hertig-Godeschalk, A., Skorucak, J., Malafeev, A., Achermann, P., Mathis, J., & Schreier, D. R. (2020). Microsleep episodes in the borderland between wakefulness and sleep. *Sleep*, 43(1), zsz163.
- Provine, R. R. (1986). Yawning as a stereotyped action pattern and releasing stimulus. *Ethology*, 72(2), 109–122.
- Schleicher, R., Galley, N., Briest, S., & Galley, L. (2008). Blinks and saccades as indicators of fatigue in sleepiness warnings: looking tired? *Ergonomics*, 51(7), 982–1010.
- Sikander, G., & Anwar, S. (2019). Driver fatigue detection systems: A review. *IEEE Transactions on Intelligent Transportation Systems*, 20(6), 2339–2352.
- Soukupová, T., & Čech, J. (2016). Real-time eye blink detection using facial landmarks. *21st Computer Vision Winter Workshop (CVWW)*.
- Stern, J. A., Boyer, D., & Schroeder, D. (1994). Blink rate: A possible measure of fatigue. *Human Factors*, 36(2), 285–297.
- Wierwille, W. W., Ellsworth, L. A., Wreggit, S. S., Fairbanks, R. J., & Kirn, C. L. (1994). *Research on vehicle-based driver status/performance monitoring: Development, validation, and refinement of algorithms for detection of driver drowsiness* (DOT HS 808 247). National Highway Traffic Safety Administration.
