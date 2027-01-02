# Control, Evaluation and Safety

Intent detection and assist control in grip-assist gloves, user studies for human-robot interaction (HRI), and safety limits, standards and ethics review in the US. Literature notes, collected on 21 December 2026.

> [!NOTE]
> These notes are older than the current design. The glove now uses eight force sensors, two per finger, and has no EMG, no buttons and no lock. No user study is planned until the glove has passed its bench tests and a qualified review. See [Design Decisions](../design-decisions.md) and [Safety](../../SAFETY.md).

- `[secondary]` marks standards details taken from publisher or catalog pages, standards-body project pages or secondary summaries, not from the full standard text.
- Conversions from pounds to newtons (1 lb ≈ 4.448 N) are own arithmetic, not stated in the sources.

## Contents

- [TL;DR](#tldr)
- [Intent Detection and Assist Control](#intent-detection-and-assist-control)
- [Force Sensors and EMG](#force-sensors-and-emg)
- [User Study Methods](#user-study-methods)
- [Hazards and Limits](#hazards-and-limits)
- [Standards](#standards)
- [Ethics Review](#ethics-review)
- [References](#references)

## TL;DR

- **Gloves sense intent with fingertip FSRs or EMG.** FSR gloves use proportional or threshold control. EMG-triggered gloves use dual thresholds, with about 130–170 ms activation and deactivation latency.
- **FSRs drift under sustained load.** One bench test found 15–30% after 270 s for the Interlink 402.
- **Effect sizes in glove evaluations are modest and variable.** Healthy-user lab studies are small (n = 3–20).
- **HRI measures are almost unused on gloves.** Validated tools exist for agency and trust.
- **Gloves report fail-open firmware and mechanical escapes.** RoboGlove opens fully on faults, is backdrivable without power and can be unzipped.
- **Contact limits are mostly borrowed.** Skin capillary occlusion is about 4–6 kPa and cuff pain onset about 20–27 kPa. ISO/TS 15066 values are provisional.
- **Studies need IRB approval before any data collection.** Approval cannot be granted retroactively.

## Intent Detection and Assist Control

Commercial and research gloves (Bioservo SEM Glove, Ironhand and ironHand, GM/NASA RoboGlove) use thin fingertip FSRs. They run one of two schemes:

- **Proportional control:** tendon force grows with sensed grip force.
- **Threshold on/off control with a separate hold mode:** the motor current is cut back once the fingers stop moving. Easing off a fingertip or thumb-tip sensor triggers release.

Faults trigger an automatic full open, and a backdrivable drivetrain protects the user when power is lost. EMG-triggered gloves use dual (hysteresis) thresholds and report about 130–170 ms activation and deactivation latency.

### Bioservo SEM Glove, Ironhand and ironHand

| Device | Sensing and control | Source |
|---|---|---|
| SEM Glove | FSRs at the index and middle fingertips and at the thumb. The control unit uses the same sensor data to set assistance: "the tighter the object is grasped the higher the assistance level will be." The fingertip sensors also register the assistance the glove itself adds. | [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf) |
| SEM Glove (press-release level description) | Sensors register grip. A computer calculates how much extra power to add and drives motors that pull finger wires. From a search summary. | KTH news (page no longer online) |
| ironHand (assistive mode) | Motors in a control unit drive artificial tendons that support the thumb, middle and ring fingers. Actuator force is proportional to grip force, sensed by Interlink Electronics pressure sensors in the fingertips. | [Radder et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161) |
| Ironhand 2.0 (industrial version) | See below. | [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf) |

Ironhand 2.0 details, from [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf):

- **Weight:** about 6 lb (≈2.7 kg) for the system, of which only about 2 oz (≈57 g) is worn on the hand as a glove.
- **Force:** "designed to apply up to 16 N of additional force to each finger."
- **App settings:** Force Balance (per finger), Sensitivity, Activation Threshold, Locking Tendency and Quick Grasp.
- **One study's settings, all participants:** whole-hand force 100%, sensitivity 3.8 (described as optimal), activation threshold 0.5 N. Locking Tendency was disabled because the task involved no static holding.
- **MVC setup:** each participant's power-grip maximum voluntary contraction (MVC) was also used to set up the device, which uses it "to estimate the percentage of the participants' MVC" being used.
- **Familiarization:** at least 2 h to tune profiles.

### GM/NASA RoboGlove

All items are from [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956) unless marked.

- **Capability:** "Steady state loads ranging from 15 to 20 lbs. and peaks approaching 50 lbs." (≈67–89 N steady, ≈222 N peak).
- **Actuation:** tendons driven by an actuator system derived from the Robonaut 2 finger drive.
- **Sensing:** thin-film piezoresistive FSRs at the fingertips. The interface circuit linearizes each FSR by varying the gain of a constant-voltage excitation inversely with sensor resistance, so output voltage is directly proportional to applied force.
- **Threshold mode (typical):** the glove closes when the index-finger FSR exceeds a force threshold and opens when it drops below it. To release a tool, the wearer opens the index fingertip slightly, which lowers the net force at the FSR below the threshold. The FSR is "essentially used as an on/off switch," with a constant motor command.
- **Force feedback modes:** FSRs control the combined user-plus-glove grasp force, or "offload the grasp force completely from the user, allowing the user to relax within the glove."
- **Force-control mode:** motor current and FSR data act as coarse and fine feedback, and actuator velocity adjusts the motor command. As velocity drops to zero, the holding command is lowered, because static friction in the actuation system supplies additional holding force.
- **User interface:** three-position mode switch, LEDs for state and faults, and a port for calibration and data streaming. EMG sensors were "explored for triggering certain glove actions, such as closing and opening the grasp."
- **Patent description:** the controller calculates a tensile force from the measured grasping force and commands it to the tendon actuator ([NASA MSC-TOPS-37](https://technology.nasa.gov/patent/MSC-TOPS-37), from a search summary).

Sustained-hold examples:

- **Wire-harness crimping** (40–90 lb of grasp force per crimp, measured by dynamometer): fingertip input commanded the grasp, and actuator velocity detected when it was complete. The controller then reduced motor current to avoid overheating while holding the grasp until the fingertip sensors were released. Peak grip exceeded 40 lb (≈178 N), additive to the wearer's own effort.
- **Door-glass installation:** the glove held the fingers closed for a long duration until a thumb-tip sensor commanded release.

### EMG-Triggered Gloves

**Exo-Glove Power (EGPO, SNU)**, from [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf):

- **Sensor:** a single EMG sensor on the musculotendinous junctions of the flexor digitorum superficialis (FDS), 4–8 cm from the wrist crease. It identified power-grasp intent regardless of arm posture and outperformed a five-sensor proximal-forearm interface.
- **Online dual-threshold control (DTC):** Ottobock 13E200 sensor sampled at 500 Hz; mean absolute value (MAV) over a 250 ms window with a 200 ms step, on a Teensy 3.2.
- **Activation threshold:** α = 50% above the maximum MAV seen during non-grasp motions (performed at full range or MVC). It must stay below the power-grasp MVC level.
- **Deactivation threshold:** β = 90% below the activation threshold, so fatigue-related MAV decline does not cause unintended release. Buttons adjust the thresholds.
- **15 s hold of a 15 kg bag (continuous):** the robot was active 98.89% of the time, activating 170 ms after grasp onset and deactivating 130 ms after release.
- **Repetitive rope pulling:** activation 152 ± 82 ms, deactivation 160 ± 71 ms.
- **Assist and weight:** 34.45 N of grasp force on average. The whole robot including battery weighed 450 g (glove alone 32 g).
- **"Morse-code control":** distinct sequences of binary power-grasp inputs encode different commands.

Other EMG sources:

| Source of method | Finding | Source |
|---|---|---|
| Harvard soft robotic glove (Polygerinos et al.) | EMG sensors on the FDS for flexion and the extensor digitorum communis (EDC) for extension. Signal gains and thresholds adjustable before use. From a search snippet; numeric thresholds not retrieved. | [Harvard Biodesign Lab PDF](https://biodesign.seas.harvard.edu/resource/pdf-98) |
| 2023 JNER review | Threshold-based EMG onset detection (single, double, adaptive) is reported as still the most commonly used method. From a search snippet. | [JNER 2023](https://link.springer.com/content/pdf/10.1186/s12984-023-01268-8.pdf) |
| EMG detector study | Treated latency ≤50 ms, with false-positive and false-negative rates each within 20%, as acceptable for robot-assisted therapy. From a search snippet. | [PMC10997989](https://pmc.ncbi.nlm.nih.gov/articles/PMC10997989.2) |

### Force Myography

A force myography (FMG) alternative, from [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf):

- **Sensors:** two forearm bands of FSRs, one near the wrist and one near the elbow.
- **Classifier:** rest, open, close and grasp, using thresholds on RMS (150 ms window: 100 ms new data plus 50 ms overlap) and slope features.
- **Assist:** on grasp detection, control switched to proportional: u = K·(SB_e,rms − LB_e), where LB_e is the band reading at the moment of grasp detection. The baseline subtraction means assist starts from zero at grasp onset.
- **Results (6 subjects):** grasp precision 0.97, recall 0.94; rest recall 0.98, precision 0.96.
- **Trade-off noted by the authors:** raising the threshold improves precision but lowers recall.

### Slack and Pretension

- **EGPO:** a "slack-enabling actuator" keeps tendons from derailing off the spool when not under tension. Silicone-covered feeders replaced an earlier spring-type jamming mechanism, making it compact enough for the forearm ([Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)).
- **RoboGlove:** at power-up, the actuators run slowly to fully open and set encoder-based soft limits and zones. Near the physical limits the motor command is magnitude-limited. At a soft limit it is zeroed ([Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)).

### Estimates

*Own calculations, not measurements.*

- **Proportional-law gain.** Fingertip FSRs sit between finger and object, so they measure roughly total contact force (user plus glove), not the user's own force. Islam & Bai state the SEM Glove sensors measure the assistance provided, and RoboGlove's force mode controls the "combined user/RoboGlove grasp force."
  - If F_assist = k × F_measured and F_measured ≈ F_user + F_assist, then F_total ≈ F_user / (1 − k). The loop grows without bound as k → 1 and latches closed for k ≥ 1.
  - For an F_assist = k × F_user law, define the gain against total measured force, or cap k well below 1 relative to measured force.
  - Alternative: estimate user force another way (e.g., EMG, or subtracting the commanded assist via a tendon-tension model).
  - This is an analytical inference, not a reported result.
- **Carry lock pattern.** RoboGlove shows a proven pattern for the planned carry lock: engage by a threshold or dedicated sensor; cut motor current once actuator velocity reaches about 0; hold by drivetrain friction; release by a distinct, low-effort input (easing off the index fingertip, or a thumb-tip sensor).
  - The planned zero-power lock goes further and is likely non-backdrivable.
  - RoboGlove instead relies on backdrivability without power as a mechanical safety feature. The planned lock therefore needs an independent, power-free mechanical release (see [Hazards and Limits](#hazards-and-limits)).
- **EMG phase.** EGPO's dual thresholds, with deactivation far below activation, are a direct template. They prevent fatigue-driven drop-outs during long holds. A Morse-code-style gesture (e.g., a double squeeze) is a candidate lock engage or release command, distinct from ordinary grasping.
- **Latency.** EMG triggering adds about 130–170 ms, dominated by the 250 ms MAV window and 200 ms step. An FSR path can be much faster, but no published FSR-glove latency figure was found.

### Open Questions

- No published numeric gain (k) for Bioservo's proportional law.
- Ironhand's "Sensitivity 3.8" is an app setting with undefined units. No source found shows Bioservo publicly documenting the mechanism of "Locking Tendency" or "Quick Grasp".
- Original SEM Glove papers (Nilsson et al. 2012; Ingvast et al. 2012 IEEE EMBS) not retrieved. Their control law, deadband and response times are unverified.
- No source gave a measured FSR-to-tendon response latency (ms) or deadband value for commercial gloves.
- No source gave a specific transparency strategy (not resisting finger extension) beyond RoboGlove's backdrivability and opening below threshold.
- Not found: quantitative extension-resistance figures for tendon gloves.
- Not found: a specific pretension value (N) for tendon gloves.

## Force Sensors and EMG

FSRs drift substantially under sustained load: 15–30% after 270 s for Interlink 402 in one bench test. They also show hysteresis, part-to-part variation, and errors on curved surfaces and under shear. Per-sensor, in-situ calibration and careful choice of readout circuit are essential. Drift directly threatens a proportional law during long carries.

Published glove and exoskeleton EMG studies converge on:

- Electrodes on the FDS, or its musculotendinous junction 4–8 cm from the wrist crease
- 20–450 Hz 4th-order Butterworth band-pass
- 1000–1024 Hz sampling
- RMS or MAV windows of 100–250 ms
- Normalization to the best of three power-grip MVC trials

### FSR Drift

Static drift measured at 10–200 kPa; cyclic drift at 300 kPa over 90 s.

| Sensor | Static, 30 s | Static, 270 s | Cyclic | Source |
|---|---|---|---|---|
| Interlink 402 | 8.2–19.4% | 15.0–30.5% | 10.26% ± 1.25 | [Swanson et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001) |
| Tekscan FlexiForce A201 | 1.8–11.5% | 5.1–18.5% | 6.00% ± 1.81 | [Swanson et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001) |

### FSR Error Sources and Calibration

From [Swanson et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001):

- **Curvature:** FlexiForce error 23.33% on a 15 mm radius and 13.41% on a 25 mm radius.
- **Shear:** reduced measured pressure (mean error 5.97–28.32 kPa at 10–30 kPa shear).
- **Flat calibration:** underestimates pressure on curved surfaces.
- **Procedure:** calibrate each sensor individually and in place before each session, under use-like curvature, shear, load type and duration.
- **Fit:** 3rd- or 4th-order polynomial (r² ≥ 0.999).
- **Benefit:** individual calibration reduced error more than fivefold versus a single generic curve (citing Schofield et al.).
- **Excitation:** limit FlexiForce to 2 V, because negative drift appeared above 3 V (citing Paredes-Madrid et al.).
- **Sampling in the study:** 100 Hz.

Other FSR findings:

| Topic | Finding | Source |
|---|---|---|
| Cause and screening | Errors stem from polymer viscoelasticity, giving drift under constant pressure and hysteresis. In 96 specimens from two brands, null-force output voltage was inversely correlated with drift, but not with hysteresis. Machine-learning clustering could still separate high- and low-hysteresis units. From a search summary. | [PMC11511561 (Sensors 2024)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11511561/) |
| Creep | Creep in FSR resistance depends on the sourcing voltage and strongly affects overall accuracy (32 FSRs; Burgers rheological model). From a search summary. | [PMC5706281](https://pmc.ncbi.nlm.nih.gov/articles/PMC5706281) |
| Readout circuit | In a 2024 bench comparison, the "UGA" circuit minimized hysteresis, drift and deadband. A transimpedance amplifier (TIA) gave the best linearity. From a search summary. | [Frontiers in Electronics 2024](https://frontiersin.org/articles/10.3389/felec.2024.1503424/full) |
| Calibration in a glove-adjacent system | Input voltage was adjusted per subject until at least 3 of the band's sensors exceeded a 1.5 V threshold during a calibration gesture. Rest-state data set the classification thresholds. | [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf) |
| Hardware linearization | RoboGlove used variable-gain constant-voltage excitation to make Vout ∝ F. | [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956) |

### EMG Placement and Processing

From [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf):

- **Placement:** FDS musculotendinous junctions, 4–8 cm from the wrist crease. Signals there rise significantly only during power grasp, regardless of arm posture (n = 8 healthy).
- **Offline:** 1000 Hz sampling, 20–450 Hz 4th-order Butterworth band-pass, 250 ms windows with 50 ms step.
- **Online:** 500 Hz sampling, MAV over 250 ms with 200 ms step.
- **Fatigue:** forearm muscles fatigue quickly in secure grasps, and MAV changes during long power grasps. A single threshold may therefore deactivate the glove against the user's intention, which motivated the low deactivation threshold.

MVC normalization protocol (Ironhand study), from [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf):

- Three 7 s power-grip MVCs with 1 min rest, recorded with and without the exoskeleton.
- 1024 Hz sampling, 20–450 Hz 4th-order Butterworth band-pass.
- Peak RMS over a 100 ms moving window; highest of the three trials used for normalization.
- Task EMG expressed as peak %MVC.
- Muscles: FDS, extensor carpi radialis (ECR), flexor carpi ulnaris (FCU).
- The study cites Finneran & O'Sullivan (2013): power grip produced the highest forearm muscle activity among MVC exertions.

Spacesuit RoboGlove EMG study ([Madden 2016](https://tdl-ir.tdl.org/handle/2152/45595?show=full)):

- Surface EMG on FDS, flexor carpi radialis (FCR), FCU, extensor digitorum (ED), extensor carpi radialis longus (ECRL), extensor carpi ulnaris (ECU) and extensor indicis (EI).
- Analyzed by integrated EMG, RMS and median frequency.
- Expected fatigue signatures (falling median frequency, rising RMS) did not appear in most conditions. The author concluded the protocol needed modification.

### Estimates

*Own calculations, not measurements.*

- **Long holds.** A 15–30% FSR drift over about 4.5 min would make a pure proportional law F_assist = k × F_FSR creep in either direction. This argues for:
  - Switching to a position or friction hold (the carry lock) instead of force-proportional assist
  - Re-zeroing (tare) the FSR baseline each time the hand opens
  - Logging raw FSR data alongside load-cell ground truth during studies
- **Fingertip mounting.** Curved fingertips and shear loading bias readings low (≈13–23% curvature error in one bench test). Calibrate on a finger-shaped fixture, or in situ against a load cell.
- **EMG channels.** Record FDS and an extensor (ECR or ED). Extensor co-contraction rose with the spacesuit RoboGlove, and ECR showed the largest change in the Ironhand study. Flexor-only EMG could miss effort shifts.

### Open Questions

- No manufacturer datasheet numbers retrieved (e.g., Interlink FSR 400-series part-to-part repeatability, hysteresis %, temperature drift).
- No source quantified FSR performance inside a tendon glove at the fingertip over hours of use.
- No source reported total EMG-to-motor latency below the window-dominated 130–170 ms.
- Not found: glove-specific window or step trade-offs.

## User Study Methods

Effect sizes in published glove evaluations are modest and variable, and lab samples of healthy users are small (n = 3–20):

| Study | Headline result |
|---|---|
| Ironhand, controlled drilling | Peak-%MVC reductions of 0.5–6% (not significant) |
| Ironhand, demolition | Up to about 20% reduction (ECR) |
| Pneumatic glove | About 18% MVC mean assistance; about 70% workload reduction at a 20 N pinch |
| ironHand 4-week home RCT (n = 91) | Used dynamometry, Box and Block, Jebsen-Taylor and SUS |

HRI-specific constructs have validated tools but almost no glove-specific use yet: agency (intentional binding plus questionnaire) and trust (Jian et al. 2000, plus newer exoskeleton-specific trust dimensions).

### Ironhand 2.0 Studies

From [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf).

**Controlled study**

- n = 10 healthy male students, within-subject, 15 min simulated drilling.
- Each cycle: a 70 N push held 3 s with 3 s rest (≈7 cycles/min), paced by Arduino.
- Peak %MVC fell 5.34% (FDS, p = 0.252), 5.74% (ECR, p = 0.206) and 0.48% (FCU, p = 0.892). None significant.
- Borg CR-10 exertion showed no significant change.
- The authors describe n = 10 as consistent with earlier exoskeleton pilot studies (Park et al. 2022; Gonsalves et al. 2021; de Vries et al. 2021; Huysamen et al. 2018).

**Uncontrolled study (concrete demolition)**

- n = 3 analyzed (one of four lost to EMG malfunction).
- ECR: −20.44% (p = 0.036, Cohen's d = 2.945)
- FDS: −3.35% (ns, d = 0.418)
- FCU: −17.11% (ns)
- Perceived sprain fell 36% (p = 0.016).
- Users rated the device supportive, comfortable and easy to use, and said they would use it again.
- Mismatch: the abstract cites a 27% maximum ECR reduction, but the results text reports 20.44%.

### Other EMG and Effort Studies

**Textile pneumatic glove (Queen Mary, 2024)**, from [Suulker et al. 2024](https://arxiv.org/html/2408.00048v1):

- n = 20 healthy participants. Pinch grasps at several force levels on an instrumented object, with and without the glove; linear mixed-effects models.
- Mean assistance ≈18% MVC.
- Workload reduction ≈70% at a 20 N pinch, and 100% for some participants.
- Glove assistance 15–23 N depending on hand size.
- Control condition: participants relaxed the hand while the glove was activated. Activation alone raised EMG by a mean 6.5% MVC, so the authors argue true assistance is about 6.5% MVC higher than measured.
- Healthy participants were chosen to avoid the safety and ethical complexities of testing vulnerable groups.

**Spacesuit RoboGlove (SSRG)**, from [Madden 2016](https://tdl-ir.tdl.org/handle/2152/45595?show=full):

- n = 6 (some results n = 4), within-subject: barehand, Phase VI glove pressurized to 4.3 psi, and SSRG at 4.3 psi.
- Task: cyclic dynamic gripping with constant-force holds on a hand dynamometer.
- SSRG reduced FDS, FCR and FCU effort compared with the unpowered pressurized glove, but increased extensor effort, notably ED.
- It brought FDS, FCR and ECU effort near barehand levels in 4 subjects.
- Subjective fatigue was lower in the first half of the session.

### Functional Tests and Usability

**ironHand pilot multicenter RCT**, from [Radder et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161):

- n = 91 adults over 55 (mean age ≈73) with self-reported hand decline, mostly rheumatoid arthritis, osteoarthritis or stroke.
- Arms: assistive (30), therapeutic (28) and control (33). 4 weeks of home use; 14 dropouts.
- Outcomes: Jamar handgrip, pinch strength, Box and Block Test (BBT), Jebsen-Taylor Hand Function Test (JTHFT) and System Usability Scale (SUS).
- Handgrip improved only in the therapeutic arm (12.4 → 15.4 kgf, p < 0.001; group×time p = 0.009).
- BBT improved in the assistive arm (+3.6 blocks, p = 0.007) but also in controls (+2.6, p = 0.025).
- JTHFT improved in all arms with no between-group difference.
- SUS mean 73 (range 48–100); assistive arm 77.
- Logged use about 45 min/day (assistive) vs about 21 min/day (therapeutic), from diaries of only 21/77 participants.
- No adverse events reported.

Reviews:

| Review | Finding | Source |
|---|---|---|
| 2021 systematic review of usability and workload tools for rehabilitative exoskeletons | Standardized functional measures included BBT (6 studies) and JTHFT (5 studies). From a search summary. | [La Bara et al. 2021](https://cris.unibo.it/bitstream/11585/830110/2/applsci-11-07146-v2.pdf) |
| Scoping review of hand-exoskeleton prototypes | A standardized effectiveness evaluation method is lacking. Recommends combining technical performance metrics with user-experience metrics. From a search summary. | [Scoping Study](https://openaccess.cms-conferences.org/publications/book/978-1-964867-36-6/article/978-1-964867-36-6_67) |

### Sense of Agency

[Endo et al. 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7227379/):

- **Method:** intentional-binding paradigm plus self-report questionnaire in a virtual, machine-assisted reaching task with a physically coupled device (able-bodied participants), varying the assistive-force profile.
- **Result:** participants reported stronger agency when "appropriately assisted," even though they contributed less to the task. Binding and self-report were consistent.
- **Proposal:** agency as an objective measure of human-in-the-loop control quality.

### Trust

- **Jian, Bisantz & Drury (2000):** trust-in-automation scale built from elicitation, questionnaire and paired-comparison studies. 12 factors, including negatively keyed distrust items ([GMU HRI scale database](https://hriscaledatabase.psychology.gmu.edu/trust/2025/02/20/TIA.html); [DTIC report](https://apps.dtic.mil/sti/pdfs/ADA395339.pdf)).
- **Stirling, Wu & Peng (2024):** wearable robots need adapted trust measures because they apply forces directly to the body ([Stirling et al. 2024](https://arxiv.org/html/2407.07200v1)).
  - Measure perception sub-dimensions separately: safety, dependability (e.g., "activates at the right time"), understandability, reliability, integrity.
  - Direct measures: task intervention via antagonist activation or interaction forces, behavioral compensation, gaze, deployed usage and muscle co-contraction.
  - Use repeated measures over time and task-specific item wording.

### Workload and Usability Instruments

Exoskeleton trials used SUS as a primary outcome. An upper-limb exoskeleton trial registered NASA-TLX and a Flow State Scale as outcomes. From a search summary; the trial-to-instrument mapping is not verified ([NCT07000279](https://clinicaltrials.gov/study/NCT07000279); [NCT05280431](https://clinicaltrials.gov/study/NCT05280431)).

### Estimates

*Own calculations, not measurements.*

**Gain study design**

- Within-subject, about 3–4 gain levels including k = 0 (glove worn, unpowered), plus a bare-hand baseline.
- Counterbalanced order (Latin square).
- n ≈ 12–20 healthy adults. This matches or exceeds the n = 10–20 typical of the pilots above.
- The unpowered-glove condition separates device mass and stiffness effects from assist effects.
- Include the Suulker "relaxed hand, device active" condition, so that EMG from tendon loading or skin motion is not mistaken for user effort.

**Outcomes**

| Type | Measures |
|---|---|
| Primary physical | %MVC RMS of FDS plus an extensor (ECR or ED) during fixed-load holds (e.g., load-cell-paced holds like the 70 N, 3 s on / 3 s off cycle); time to fatigue or endurance at a fixed %MVC |
| Secondary (dexterity not harmed) | Dynamometer grip, BBT, JTHFT |
| Workload and usability | NASA-TLX, SUS |
| Agency | Intentional binding (action-tone interval estimation) plus a short agency questionnaire |
| Trust | Jian et al. scale plus wearable-specific items on safety, timing and dependability (Stirling et al.), with a behavioral proxy (co-contraction or grip overshoot) |
| Device satisfaction (optional) | QUEST 2.0 |

**Carry-lock trust and statistics**

- Measure trust before and after an induced or scripted release failure. Stirling et al. imply post-error measurement is informative but give no protocol.
- Expect small-to-moderate EMG reductions in real tasks (Ironhand: not significant in controlled drilling).
- Power the study on within-subject effects. Report effect sizes, not only p-values.

### Open Questions

- No published grip-assist glove study used intentional binding, an embodiment questionnaire or the Jian trust scale. These HRI measures would be novel in this device class: an opportunity, but no benchmarks.
- No glove study found used SHAP, ARAT or QUEST 2.0, so typical results with grip gloves are unknown.
- No peer-reviewed EMG-reduction percentages retrieved for Bioservo Carbonhand or SEM Glove.
- Not found: RoboGlove EMG percentage reductions (the thesis abstract gives none).
- Not found: dedicated time-to-fatigue or endurance results for powered grip gloves. Madden 2016 reports that fatigue indices did not behave as expected.

## Hazards and Limits

Documented glove mitigations:

- Firmware fault detection that fully opens the glove (over-temperature, over-current, low battery, sensor loss)
- Encoder soft limits with magnitude-limited zones near end of travel
- Drivetrain backdrivability when unpowered
- A mechanical escape (unzipping the glove)

Quantitative body-contact limits come mainly from industrial cobot guidance (ISO/TS 15066, pain-threshold based, with values the source calls provisional) and from skin-pressure literature.

### Device-Level Mitigations

| Device | Mitigation or note | Source |
|---|---|---|
| RoboGlove firmware | The MCU monitors system status. On any off-nominal operation the glove "will automatically open completely and cease actuation." LEDs show the fault type. Faults include high motor temperature, high battery temperature, high motor current, low battery voltage and loss of sensor feedback. | [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956) |
| RoboGlove mechanics | Backdrivable drivetrain when power is removed. The glove can be unzipped to remove the hand "if operation fails in an abnormal position." Encoder soft limits zero the motor command, preceded by a magnitude-limited zone. | [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956) |
| RoboGlove thermal and battery | Motor current is reduced during holds to avoid overheating, a thermal hazard tied to sustained grip. The battery monitor alerts at low charge. | [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956) |
| FMG-controlled glove | Misclassification during holding is called "very critical" because it "can cause undesirable movement/action, especially if subject is holding an object." | [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf) |
| Ironhand | Additional force capped at "up to 16 N" per finger. | [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf) |

### Contact Force and Pressure Limits

**ISO/TS 15066** `[secondary]`

- Biomechanical limits for 29 body regions, tied to pain thresholds.
- Pressure limits apply to semi-sharp clamping contacts.
- Force limits apply to impacts or pinching over blunt surfaces.
- First-edition values were estimated from literature and are considered preliminary or provisional.
- Sources: [NIST](https://www.nist.gov/document/head-toe-biomechanical-thresholds-protect-robot-operators-against-injuries); [DGUV FP430 report](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf); [DIN contents listing](https://www.din.de/de/mitwirken/normenausschuesse/nam/veroeffentlichungen/wdc-beuth:din21:250504228/toc-2428815/download).

A Fraunhofer IFF / DGUV study derived verified pressure and force limits for all 29 body parts, intended to replace the literature-based values. From a search summary ([IFA/DGUV final report](https://presse.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf)).

**Severity criteria** `[secondary]` ([DGUV IFA](https://www.dguv.de/ifa/fachinfos/kollaborierende-roboter/medizinisch-biomechanische-anforderungen/index-2.jsp))

- Limits are based on either the pain threshold ("transition from a feeling of pressure to a feeling of pain") or injury onset, depending on the risk assessment.
- Origins include DGUV project FP 317 (quasi-static limits measured with a small plunger) and later Fraunhofer IFF projects on dynamic limits.

**Contact definitions** `[secondary]`, quoted by [Kirschner et al.](https://arxiv.org/pdf/2203.02706)

- Quasi-static contact: the body part is constrained in its motion and loaded for an extended time.
- Transient contact: the body part can recoil, so contact is short.
- Kirschner et al. show these definitions are logically inconsistent. One TÜV Austria interpretation treats any contact of at most 0.5 s where the person can withdraw as transient.

### Skin and Interface Pressure

Reference points from the wearable and exoskeleton literature:

| Value | Meaning |
|---|---|
| About 4.3 kPa (32 mmHg) | Cited as the pressure that blocks skin capillary flow |
| 6.27 kPa | Average capillary pressure; above it, vessel constriction reduces tissue oxygenation |
| 20–27 kPa | Pain onset in healthy users under circumferential cuff pressure on the lower limb |
| About 280–480 kPa | Instantaneous pressure-pain thresholds |
| Below 14 kPa | Soft-exosuit recommendation for inflation pressures |
| Up to about 37 kPa | Thigh-strap pressure during powered-exoskeleton walking in a spinal cord injury (SCI) user, who could not report discomfort because of impaired sensation |

- Interface pressure alone is an insufficient safety criterion: tissue risk also depends on load direction (shear) and duration.
- Design criteria for exoskeleton interfaces are still lacking.
- These values and both points come from a search summary of the following three papers. Which value comes from which paper was not verified individually: [Tamez-Duque et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367424); [Sposito et al. 2018](https://re.public.polimi.it/bitstream/11311/1071136/1/WeRob2018_sposito_rev_3_final.pdf); [arXiv 2601.17249](https://arxiv.org/pdf/2601.17249).

### Estimates

*Own calculations, not measurements.*

- **Carry lock.** The planned zero-power carry lock is the highest-consequence hazard. It is effectively an entrapment mode: a non-backdrivable hold is the opposite of RoboGlove's backdrivable fail-safe. Minimum mitigations implied by the sources:
  1. A power-independent manual release reachable by the other hand, like RoboGlove's "unzip" escape. Test it under maximum rated load.
  2. Firmware that releases the lock on faults (over-current, over-temperature, low battery, sensor loss), mirroring RoboGlove's fail-open behavior. Release actuation must work at low battery, e.g., with a reserved energy budget.
  3. A release command that cannot be confused with ordinary grasping, such as a thumb-tip sensor or distinct gesture, as in RoboGlove's door-glass mode and EGPO's Morse-code control.
  4. A release-time specification measured in testing (e.g., time from command to fingers free).
- **Force limits.** Up to 16 N per finger in commercial practice (Ironhand) and 15–35 N total grasp assist in research gloves (Suulker, Cheon) give a sensible order of magnitude for first studies. Limit motor current in firmware and add a mechanical torque limit or slip clutch (a "mechanical fuse") on the spool, so a firmware fault cannot exceed the cap.
- **ISO/TS 15066 fit.** It targets industrial cobots, not worn devices, so it is at best an analogy for pinch points between tendon guides and skin. The pain-onset logic and the quasi-static vs transient distinction still help set finger test acceptance criteria.
- **Interface pressure.** Fingertip and dorsal tendon anchors concentrate load. Given capillary occlusion about 4–6 kPa, cuff pain onset about 20–27 kPa and the 37 kPa strap example, a reasonable conservative target is sustained-hold pressure in the low tens of kPa with limited hold duration. This target is an inference, not a cited standard.
- **Participant safeguards.** Unlike the SCI example, healthy participants with normal sensation can report discomfort. Include a verbal stop word, an experimenter-held kill switch and pre-session skin checks.

### Open Questions

- ISO/TS 15066 Annex A values for hand regions (index-finger pad, end joint, thenar eminence, palm, back of hand) could not be retrieved from an accessible primary or secondary source.
- Commonly reproduced figures, such as about 140 N quasi-static force for the hand and finger region, are unverified. Check against Annex A or the DGUV FP430 report before use.
- No source gave finger hyperextension or range-of-motion safety limits specific to hand exoskeletons.
- No source gave touch-temperature limits for glove surfaces. IEC 60601-1 applied-part temperature clauses not retrieved.
- ISO 13482, IEC 60601-1 and ISO 14971 clause contents not retrieved.
- Not found: a documented release-time requirement for exoskeleton locks.
- Not found: published incident or adverse-event data specific to powered grip gloves. Radder et al. 2019 reported no adverse events in n = 91.

## Standards

Formal standards apply by intended use. All entries are `[secondary]`.

| Standard | Applies to |
|---|---|
| IEC 80601-2-78 | Medical rehabilitation or compensation robots; defers personal care robots to ISO 13482 |
| ISO 13482 | Personal care robots |
| IEC 62133-2 | Li-ion packs |
| ISO 10993-1 | Skin contact |

### IEC 80601-2-78

- IEC 80601-2-78:2019 (Amd 1:2024): basic safety and essential performance of medical robots that physically interact with a patient with an impairment to support or perform rehabilitation, assessment, compensation or alleviation of movement functions.
- Exclusions: prostheses (ISO 22523), electric wheelchairs (ISO 7176) and personal care robots (ISO 13482).
- A second edition (IEC/DIS 80601-2-78) is in enquiry. Its draft explicitly lists upper- and lower-limb exoskeletons and robotic orthoses for those purposes.
- Sources: [iTeh catalog](https://standards.iteh.ai/catalog/standards/iec/ad2d76e1-de30-4802-b5cc-618bc444630e/iec-80601-2-78-2019); [BSI draft project 2025-00658](https://standardsdevelopment.bsigroup.com/projects/2025-00658); [IEC webstore](https://webstore.iec.ch/publication/33594).

### ISO 13482

- Safety requirements for personal care robots. Clauses not retrieved.
- Title only; content not verified ([ISO 13482 catalog page](https://www.iso.org/standard/53820.html)).

### IEC 62133-2

- IEC 62133-2:2017: safety requirements and tests for portable sealed secondary lithium cells and batteries under intended use and reasonably foreseeable misuse.
- Tests include external short circuit (cell and battery), overcharge, forced discharge, crush and a country-specific forced internal short circuit.
- A 2021 amendment reportedly revised the overcharge (7.3.6) and crush (7.3.5) tests and charging parameters.
- Sources: [iTeh catalog](https://standards.iteh.ai/catalog/standards/iec/b2bb0fcc-56f5-462f-8637-68a21a1139e6/iec-62133-2-2017); [EN 62133-2:2017 listing](https://standards.iteh.ai/catalog/standards/clc/ad0ed9cb-9217-4766-a4f3-1f8ea13386b7/en-62133-2-2017); [Battery Design summary](https://www.batterydesign.net/legislation-rules-and-regulations/iec-62133-2/).

### ISO 10993-1 and FDA Biocompatibility

- For a surface device on intact skin with limited contact (≤24 h), consider cytotoxicity, sensitization and irritation.
- FDA says its endpoint tables are "a framework... not a checklist for testing."
- FDA's Attachment G policy can waive these for intact-skin devices made of common materials, excluding devices that contain fluids or creams.
- ISO 10993-1:2025 has been published. Check whether the endpoint matrix changed.
- Sources: [FDA, endpoints by device category](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-device-category); [FDA, endpoints by contact duration](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-contact-duration-periods); [ISO 10993-1:2025 preview](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+10993-1-2025.pdf).

### Estimates

*Own calculations, not measurements.*

- An undergraduate research prototype for healthy users is not a medical device under IEC 80601-2-78 unless it is claimed for rehabilitation or compensation.
- Using its risk-management approach (ISO 14971) and IEC 62133-2-certified cells is still good practice and strengthens an IRB application.

## Ethics Review

Scope: US undergraduate studies with human participants.

- Under the Common Rule (45 CFR 46, revised effective January 2019), institutions typically require faculty supervision of undergraduate studies, usually with the faculty member as principal investigator (PI).
- The study goes to the Institutional Review Board (IRB) before any data collection, because approval cannot be granted retroactively.
- Exempt or expedited review depends on a minimal-risk determination and the categories.
- A powered investigational device may also need a device-risk determination, significant risk (SR) or nonsignificant risk (NSR), which is separate from "minimal risk."

### Supervision and Review Type

| Topic | Finding | Source |
|---|---|---|
| Supervision | All student research activities must be supervised by a faculty member. Some may not need IRB review beyond that supervision. From a search summary. | [University of Colorado Boulder](https://www.colorado.edu/researchinnovation/media/6094) |
| PI role | Undergraduates cannot serve as PI at UCF: the faculty advisor is PI and the student is Co-PI. | [UCF IRB FAQ](https://www.research.ucf.edu/compliance/irb-faq/) |
| PI role, elsewhere | Other institutions take a similar approach. College of Charleston lists undergraduates as research associates under a faculty sponsor. | [College of Charleston](https://charleston.edu/research-grants-admin/files/documents/irb-docs/students-as-researchers.pdf) |
| Exempt and expedited | Exempt review requires no more than minimal risk and fit to an exempt category. Expedited review requires no greater than minimal risk and fit to an expedited category. Minimal risk is generally described as not exceeding the risks of everyday life. | [UCF IRB FAQ](https://www.research.ucf.edu/compliance/irb-faq/) |
| Who decides exemption | Brown: the faculty advisor decides whether conditions are met. | [Brown University](https://division-research.brown.edu/research-cycle/conduct-research/human-subjects-research/need-hrppirb-review/undergraduate) |
| Who decides exemption | Utah State: only the IRB can make exemption determinations. | [Utah State IRB basics](https://research.usu.edu/irb/basics.php) |
| Timing | IRB approval cannot be granted retroactively. | [Salt Lake Community College policy 6.1.020](https://slcc.edu/policies/docs/6.1.020-human-subjects-research.pdf) |
| Common Rule revision | Substantially revised in 2018, with changes effective January 2019. From a search summary of institutional pages. | e.g., [Utah State IRB basics](https://research.usu.edu/irb/basics.php) |

### Device Studies

- FDA has final authority on SR vs NSR. Otherwise, the IRB reviews the sponsor's determination for each study and modifies it if it disagrees.
- SR studies need an FDA-approved investigational device exemption (IDE) before starting. NSR studies need only IRB approval.
- If an IRB disagrees with an NSR claim, the sponsor must report this to FDA within five working days.
- IRBs should not confuse the SR/NSR determination with "minimal risk."
- Sources: [FDA guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/significant-risk-and-nonsignificant-risk-medical-device-studies); [Duke IRB guidance (2024)](https://irb.duhs.duke.edu/sites/default/files/2024-12/Significant%20Risk%20Non%20Signif%20Risk%20Device%20Determinations%2012-3-2024.pdf); NIH IRBO (2025, file no longer online).

Healthy-participant example: Suulker et al. chose healthy participants for an assistive-glove EMG study to avoid the safety and ethical complexities of testing with vulnerable groups ([Suulker et al. 2024](https://arxiv.org/html/2408.00048v1)).

### Estimates

*Own calculations, not measurements.*

Practical steps:

1. Recruit a faculty PI.
2. Complete human-subjects training (e.g., CITI), as most institutions require.
3. Submit a protocol with:
   - Device description and risk analysis (hazards, limits and the carry-lock release mitigations in [Hazards and Limits](#hazards-and-limits))
   - Surface-EMG and dynamometer procedures
   - Exclusion criteria (hand injury, skin conditions, implanted electronic devices)
   - Stopping rules and adverse-event reporting
4. Wait for written approval before piloting with anyone other than the investigators. Many IRBs also treat self-experimentation as needing review, so check local policy.

Review level:

- A powered, force-applying prototype with a locking mode is not an everyday-life risk. Expect expedited (or possibly full-board) review rather than exempt.
- The IRB may also ask for a documented NSR rationale even though the device makes no medical claims. This expectation is an inference; local IRB policy governs.
- If the device or its claims drift toward rehabilitation or "compensation" for impairment, FDA device rules and IEC 80601-2-78 become more relevant.
- Framing studies as HRI and human-factors research with healthy adults simplifies oversight.

### Open Questions

- The HHS OHRP page listing expedited review categories returned HTTP 403 and could not be quoted.
- Recalled from background knowledge, unverified: expedited category 4 covers noninvasive procedures routinely used in clinical practice, including physical sensors on the body surface and moderate exercise or muscular strength testing.
- Also recalled, unverified: the applicability section notes that studies evaluating the safety and effectiveness of medical devices are generally not eligible for expedited review.
- Verify both points against the OHRP page or 45 CFR 46 before relying on them.
- No source specifically addressed how FDA treats a non-medical, research-only grip-assist prototype on healthy volunteers.
- Unresolved: whether IDE regulations (21 CFR 812) apply at all to a device with no medical intended use.

## References

### Papers

- **Cheon et al. 2021**, *IEEE T-MRB* 3(1):179–189, 2021. [[Paper]](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- Diftler et al., **RoboGlove – A Robonaut Derived Multipurpose Assistive Device**, *NASA/GM*, 2014. [[Paper]](https://ntrs.nasa.gov/citations/20140005956)
- **Endo et al. 2020**, *Frontiers in Human Neuroscience* 14:114, 2020. [[Paper]](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7227379/)
- **Ibrahim et al. 2024**, *Journal of Safety Research* 90:381–391, 2024. [[Paper]](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- **Islam & Bai 2020**, *Frontiers in Robotics and AI* 7:567491, 2020. [[Paper]](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)
- **Jian et al. 2000 (DTIC report)**, 2000. [[Paper]](https://apps.dtic.mil/sti/pdfs/ADA395339.pdf)
- Kirschner et al., **ISO/TS 15066: How Different Interpretations Affect Risk Assessment**, *arXiv 2203.02706*. [[Paper]](https://arxiv.org/pdf/2203.02706)
- **La Bara et al. 2021**, *Applied Sciences* 11:7146, 2021. [[Paper]](https://cris.unibo.it/bitstream/11585/830110/2/applsci-11-07146-v2.pdf)
- **Madden 2016**, *UT Austin thesis*, 2016. [[Paper]](https://tdl-ir.tdl.org/handle/2152/45595?show=full)
- **Radder et al. 2019**, *PLoS One* 14(8):e0220544, 2019. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161)
- **Sposito et al., WeRob 2018**, *WeRob*, 2018. [[Paper]](https://re.public.polimi.it/bitstream/11311/1071136/1/WeRob2018_sposito_rev_3_final.pdf)
- **Stirling et al. 2024**, *arXiv 2407.07200 (HRI '24 workshop)*, 2024. [[Paper]](https://arxiv.org/html/2407.07200v1)
- **Suulker et al. 2024**, *arXiv 2408.00048*, 2024. [[Paper]](https://arxiv.org/html/2408.00048v1)
- **Swanson et al. 2019**, *J Biomech Eng* 141(10):101009, 2019. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001)
- **Tamez-Duque et al. 2015**, *PMC4367424*, 2015. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367424)
- **arXiv 2601.17249**. [[Paper]](https://arxiv.org/pdf/2601.17249)
- **Ergonomic Evaluation Methods for Hand Exoskeleton Prototypes: A Scoping Study**. [[Paper]](https://openaccess.cms-conferences.org/publications/book/978-1-964867-36-6/article/978-1-964867-36-6_67)
- **Frontiers in Electronics 2024, 1503424**. [[Paper]](https://frontiersin.org/articles/10.3389/felec.2024.1503424/full)
- **JNER 2023, s12984-023-01268-8**. [[Paper]](https://link.springer.com/content/pdf/10.1186/s12984-023-01268-8.pdf)
- **PMC10997989**. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10997989.2)
- **PMC11511561 (Sensors 2024)**. [[Paper]](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11511561/)
- **PMC5706281**. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC5706281)

### Patents

- **NASA technology transfer, MSC-TOPS-37**. [[Patent]](https://technology.nasa.gov/patent/MSC-TOPS-37)

### Standards and Regulations

- **IEC 80601-2-78:2019**, iTeh catalog. [[Catalog]](https://standards.iteh.ai/catalog/standards/iec/ad2d76e1-de30-4802-b5cc-618bc444630e/iec-80601-2-78-2019)
- **BSI draft project 2025-00658**. [[Page]](https://standardsdevelopment.bsigroup.com/projects/2025-00658)
- **IEC webstore**. [[Page]](https://webstore.iec.ch/publication/33594)
- **ISO 13482 catalog page**. [[Catalog]](https://www.iso.org/standard/53820.html)
- **IEC 62133-2:2017**, iTeh catalog. [[Catalog]](https://standards.iteh.ai/catalog/standards/iec/b2bb0fcc-56f5-462f-8637-68a21a1139e6/iec-62133-2-2017)
- **EN 62133-2:2017 listing**. [[Catalog]](https://standards.iteh.ai/catalog/standards/clc/ad0ed9cb-9217-4766-a4f3-1f8ea13386b7/en-62133-2-2017)
- **ISO 10993-1:2025 preview**. [[Preview]](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+10993-1-2025.pdf)
- FDA, **Biocompatibility endpoints by device category**. [[Page]](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-device-category)
- FDA, **Endpoints by contact duration**. [[Page]](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-contact-duration-periods)
- FDA, **Significant Risk and Nonsignificant Risk Medical Device Studies**. [[Guidance]](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/significant-risk-and-nonsignificant-risk-medical-device-studies)

### Other

- **Battery Design summary** of IEC 62133-2. [[Page]](https://www.batterydesign.net/legislation-rules-and-regulations/iec-62133-2/)
- **NIST, Head-to-toe biomechanical thresholds**. [[Page]](https://www.nist.gov/document/head-toe-biomechanical-thresholds-protect-robot-operators-against-injuries)
- **DGUV FP430 report**. [[Report]](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf)
- **DIN contents listing**. [[Page]](https://www.din.de/de/mitwirken/normenausschuesse/nam/veroeffentlichungen/wdc-beuth:din21:250504228/toc-2428815/download)
- **IFA/DGUV final report**. [[Report]](https://presse.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf)
- DGUV IFA, **Medical/biomechanical requirements**. [[Page]](https://www.dguv.de/ifa/fachinfos/kollaborierende-roboter/medizinisch-biomechanische-anforderungen/index-2.jsp)
- **KTH news** on the SEM Glove. The page is no longer online.
- **Harvard Biodesign Lab PDF**. [[PDF]](https://biodesign.seas.harvard.edu/resource/pdf-98)
- **GMU HRI scale database entry**. [[Page]](https://hriscaledatabase.psychology.gmu.edu/trust/2025/02/20/TIA.html)
- **ClinicalTrials.gov NCT07000279**. [[Record]](https://clinicaltrials.gov/study/NCT07000279)
- **ClinicalTrials.gov NCT05280431**. [[Record]](https://clinicaltrials.gov/study/NCT05280431)
- University of Colorado Boulder, **Guidance**. [[Page]](https://www.colorado.edu/researchinnovation/media/6094)
- **UCF IRB FAQ**. [[Page]](https://www.research.ucf.edu/compliance/irb-faq/)
- College of Charleston, **Students as Researchers**. [[PDF]](https://charleston.edu/research-grants-admin/files/documents/irb-docs/students-as-researchers.pdf)
- Brown University, **Undergraduate research guidance**. [[Page]](https://division-research.brown.edu/research-cycle/conduct-research/human-subjects-research/need-hrppirb-review/undergraduate)
- **Utah State IRB basics**. [[Page]](https://research.usu.edu/irb/basics.php)
- Salt Lake Community College, **Policy 6.1.020**. [[PDF]](https://slcc.edu/policies/docs/6.1.020-human-subjects-research.pdf)
- Duke IRB, **SR/NSR guidance**, 2024. [[PDF]](https://irb.duhs.duke.edu/sites/default/files/2024-12/Significant%20Risk%20Non%20Signif%20Risk%20Device%20Determinations%2012-3-2024.pdf)
- NIH IRBO, **Research Involving Medical Devices**, 2025. The file is no longer online.
