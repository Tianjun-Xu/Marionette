# Control strategies, HRI evaluation methods, and safety for grip-augmentation gloves

Scope note: these notes cover (a) how existing grip-augmentation gloves detect intent and set assist, (b) FSR and EMG practicalities, (c) how such gloves are evaluated in user studies, (d) hazards, limits and standards, and (e) US ethics/IRB requirements for undergraduate studies. Unit conversions from pounds to newtons (1 lb ≈ 4.448 N) are my own arithmetic, not stated in the sources. Standards details come from publisher/catalog pages, standards-body project pages, or secondary summaries, not from the full standard text. Each such item is marked [secondary].

## Key question 1: How do existing grip-augmentation gloves detect intent, set assist, handle release and transparency, and implement sustained-grip locks?

### Takeaway
Commercial and research gloves (Bioservo SEM Glove, Ironhand and ironHand, GM/NASA RoboGlove) use thin fingertip FSRs. They run either (i) proportional control, where tendon force grows with sensed grip force, or (ii) threshold on/off control with a separate hold mode. In the hold mode the motor current is cut back once the fingers stop moving, and release is triggered by easing off a fingertip or thumb-tip sensor. Faults trigger an automatic full open, and a backdrivable drivetrain protects the user when power is lost. EMG-triggered gloves use dual (hysteresis) thresholds and report about 130–170 ms activation and deactivation latency.

### Cited Findings

**Bioservo SEM Glove, Ironhand and ironHand (FSR-based proportional control)**
- The SEM Glove has FSR sensors at the index and middle fingertips and at the thumb. Its control unit uses the same sensor data to set assistance: "the tighter the object is grasped the higher the assistance level will be." The fingertip sensors also register the assistance the glove itself adds. — [Islam & Bai 2020, Frontiers in Robotics and AI 7:567491](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)
- ironHand (assistive mode): artificial tendons driven by motors in a control unit support the thumb, middle and ring fingers. Actuator force is proportional to the user's grip force, sensed by Interlink Electronics pressure sensors in the fingertips. — [Radder et al. 2019, PLoS One 14(8):e0220544](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161)
- Ironhand 2.0 (industrial version): the system weighs about 6 lb (≈2.7 kg), of which only about 2 oz (≈57 g) is worn on the hand as a glove. It is "designed to apply up to 16 N of additional force to each finger." App-adjustable settings are Force Balance (per finger), Sensitivity, Activation Threshold, Locking Tendency and Quick Grasp. One study set whole-hand force to 100%, sensitivity to 3.8 (described as optimal) and activation threshold to 0.5 N for all participants. Locking Tendency was disabled because the task involved no static holding. Each participant's power-grip MVC was also used to set up the device, which uses it "to estimate the percentage of the participants' MVC" being used. Participants had at least 2 h of familiarization to tune their profiles. — [Ibrahim et al. 2024, Journal of Safety Research 90:381–391](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- The KTH press description of the SEM Glove says the sensors register grip and a computer calculates how much extra power to add, driving motors that pull finger wires. This is a press-release level description. — [KTH news](https://www.kth.se/en/itm/nyheter/navar-av-stal-1.52595?page=34) (via search summary)

**GM/NASA RoboGlove (FSR threshold, force control, and hold mode)**
- Capability: "Steady state loads ranging from 15 to 20 lbs. and peaks approaching 50 lbs." (≈67–89 N steady, ≈222 N peak). Tendons are driven by an actuator system derived from the Robonaut 2 finger drive. — [Diftler et al., "RoboGlove – A Robonaut Derived Multipurpose Assistive Device," NASA/GM, 2014](https://ntrs.nasa.gov/citations/20140005956)
- Sensing: thin-film piezoresistive FSRs at the fingertips. The interface circuit linearizes the FSR by varying the gain of a constant-voltage excitation inversely with sensor resistance, so output voltage is directly proportional to applied force. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- Typical threshold mode: the glove closes when the index-finger FSR exceeds a force threshold and opens when it drops below that threshold. To release a tool, the user opens the index fingertip slightly, lowering the net force the FSR sees below the threshold. In this mode the FSR is "essentially used as an on/off switch," and a constant motor command is used. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- Other modes use the FSRs as force feedback, either to control the combined user-plus-glove grasp force or "to offload the grasp force completely from the user, allowing the user to relax within the glove." In force-control mode, motor current and FSR data act as coarse and fine feedback, and actuator velocity is used to adjust the motor command. As velocity drops to zero, the holding command is lowered, because static friction in the actuation system supplies additional holding force. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- Sustained-hold examples:
  - Wire-harness crimping (40–90 lb of grasp force needed per crimp, measured by dynamometer): the controller used fingertip input to command the grasp and actuator velocity to detect when the grasp was complete. It then reduced motor current to avoid overheating while maintaining the grasp until the fingertip sensors were released. Peak grip exceeded 40 lb (≈178 N), additive to the user's own effort.
  - Door-glass installation: the glove held the fingers closed for a long duration until release was commanded by a sensor in the thumb tip.
  — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- User interface: a three-position mode switch, LEDs for state and faults, and a port for calibration and data streaming. EMG sensors were "explored for triggering certain glove actions, such as closing and opening the grasp." — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- Patent description: the controller calculates a tensile force from the measured grasping force and commands it to the tendon actuator. — [NASA technology transfer, MSC-TOPS-37](https://technology.nasa.gov/patent/MSC-TOPS-37) (via search summary)

**EMG-triggered gloves**
- Exo-Glove Power (EGPO, SNU):
  - Sensing: a single EMG sensor on the musculotendinous junctions of the flexor digitorum superficialis (FDS), 4–8 cm from the wrist crease. It identified power-grasp intent regardless of arm posture and outperformed a five-sensor proximal-forearm interface.
  - Dual-threshold control (DTC), online: Ottobock 13E200 sensor sampled at 500 Hz; mean absolute value (MAV) over a 250 ms window with a 200 ms step, on a Teensy 3.2.
  - Activation threshold: α = 50% above the maximum MAV seen during non-grasp motions (which were performed at full range or MVC). It must stay below the power-grasp MVC level.
  - Deactivation threshold: β = 90% below the activation threshold, so fatigue-related MAV decline does not cause unintended release. Buttons let the user adjust the thresholds.
  — [Cheon et al. 2021, IEEE T-MRB 3(1):179–189](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- EGPO latency and performance:
  - Continuous 15 s hold of a 15 kg bag: the robot was active 98.89% of the time, activating 170 ms after grasp onset and deactivating 130 ms after release.
  - Repetitive rope pulling: activation 152 ± 82 ms and deactivation 160 ± 71 ms.
  - The glove supplied on average 34.45 N of grasp force. The whole robot including battery weighed 450 g (glove alone 32 g).
  — [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- EGPO also offered "Morse-code control," which encodes distinct sequences of binary power-grasp inputs as different commands. — [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- Harvard soft robotic glove (Polygerinos et al.): EMG sensors on the FDS for flexion and the extensor digitorum communis (EDC) for extension, with signal gains and thresholds adjustable before use. — [Harvard Biodesign Lab PDF](https://biodesign.seas.harvard.edu/resource/pdf-98) (via search snippet; numeric thresholds not retrieved)
- A 2023 JNER review reports that threshold-based EMG onset detection (single, double, adaptive) is still the most commonly used method. — [JNER 2023, s12984-023-01268-8](https://link.springer.com/content/pdf/10.1186/s12984-023-01268-8.pdf) (via search snippet)
- One EMG detector study treated latency ≤50 ms, with false-positive and false-negative rates each within 20%, as acceptable for robot-assisted therapy. — [PMC10997989](https://pmc.ncbi.nlm.nih.gov/articles/PMC10997989.2) (via search snippet)

**Other intent signals (force myography)**
- FMG alternative: two forearm bands of FSRs (one near the wrist, one near the elbow) classified rest, open, close and grasp with thresholds on RMS (150 ms window: 100 ms new data plus 50 ms overlap) and slope features. On grasp detection, assist switched to proportional control: u = K·(SB_e,rms − LB_e), where LB_e is the band reading at the moment of grasp detection. That baseline subtraction means assist starts from zero at grasp onset.
  - Results (6 subjects): grasp precision 0.97, recall 0.94; rest recall 0.98, precision 0.96.
  - The authors note the threshold trade-off: raising it improves precision but lowers recall.
  — [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)

**Slack and pretension management**
- EGPO uses a "slack-enabling actuator" to keep tendons from derailing off the spool when they are not under tension. An earlier spring-type jamming mechanism was replaced with silicone-covered feeders to make it compact enough for the forearm. — [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- At power-up RoboGlove slowly runs the actuators fully open and sets encoder-based soft limits and zones:
  - near the physical limits, the motor command is magnitude-limited
  - at a soft limit, the motor command is zeroed
  — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)

### Inferences
- Fingertip FSRs sit between finger and object, so they measure roughly the total contact force (user plus glove), not the user's own force. Islam & Bai state the SEM Glove sensors measure the assistance provided, and RoboGlove's force mode controls the "combined user/RoboGlove grasp force." If the controller sets F_assist = k × F_measured and F_measured ≈ F_user + F_assist, then F_total ≈ F_user / (1 − k). The loop grows without bound as k → 1 and latches closed for k ≥ 1. For the project's F_assist = k × F_user law, the gain should be defined against the total measured force, or k should be capped well below 1 relative to measured force. Alternatively, user force can be estimated another way (e.g., EMG, or subtracting the commanded assist via a tendon-tension model). This is my analytical inference, not a reported result.
- RoboGlove's design shows a proven pattern for the planned carry lock:
  - engage via a threshold or a dedicated sensor
  - cut motor current once actuator velocity reaches about 0
  - hold via drivetrain friction
  - release via a distinct, low-effort input (easing off the index fingertip, or a thumb-tip sensor)
  The project's zero-power lock goes further and is likely non-backdrivable. RoboGlove instead relies on backdrivability when power is removed as a mechanical safety feature, so the project's lock needs an independent, power-free mechanical release (see Key question 4).
- Dual thresholds (hysteresis) with a deactivation level far below activation, as in EGPO, are a direct template for the planned EMG phase. They prevent fatigue-driven drop-outs during long holds. A Morse-code-style gesture (e.g., a double squeeze) is a candidate command for engaging or releasing the lock that is distinct from ordinary grasping.
- Expected end-to-end latencies: EMG triggering adds about 130–170 ms (dominated by the 250 ms MAV window and 200 ms step). An FSR path can be much faster, but no published FSR-glove latency figure was found.

### Gaps
- No published numeric gain (k) for Bioservo's proportional law. Ironhand's "Sensitivity 3.8" is an app setting with undefined units, and Bioservo did not publicly document the mechanism of "Locking Tendency" or "Quick Grasp" in any source found.
- The original SEM Glove papers (Nilsson et al. 2012; Ingvast et al. 2012 IEEE EMBS) were not retrieved, so their control law, deadband and response times are unverified.
- No source gave a measured FSR-to-tendon response latency (ms) or deadband value for commercial gloves.
- No source gave a specific strategy for transparency (not resisting finger extension) beyond RoboGlove's backdrivability and opening below threshold. No quantitative extension-resistance figures for tendon gloves were found.
- No specific pretension value (N) for tendon gloves was found.

## Key question 2: FSR and EMG practicalities (drift, hysteresis, calibration; electrode placement, normalization, filtering, latency)

### Takeaway
FSRs drift substantially under sustained load: 15–30% after 270 s for Interlink 402 in one bench test. They also show hysteresis, part-to-part variation, and errors on curved surfaces and under shear. Per-sensor, in-situ calibration and careful choice of readout circuit are essential, and drift directly threatens a proportional law during long carries. For EMG, published glove and exoskeleton studies converge on:
- electrodes on the FDS (or its musculotendinous junction, 4–8 cm from the wrist crease)
- 20–450 Hz 4th-order Butterworth band-pass
- 1000–1024 Hz sampling
- RMS or MAV windows of 100–250 ms
- normalization to the best of three power-grip MVC trials

### Cited Findings

**FSRs**
- Static drift (10–200 kPa):
  - Interlink 402: 8.2–19.4% at 30 s and 15.0–30.5% at 270 s
  - Tekscan FlexiForce A201: 1.8–11.5% at 30 s and 5.1–18.5% at 270 s
  - Cyclic drift (300 kPa, 90 s): FlexiForce 6.00% ± 1.81, Interlink 10.26% ± 1.25
  — [Swanson et al. 2019, J Biomech Eng 141(10):101009](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001)
- Curvature and shear:
  - FlexiForce error was 23.33% on a 15 mm radius and 13.41% on a 25 mm radius.
  - Shear reduced measured pressure (mean error 5.97–28.32 kPa at 10–30 kPa shear).
  - Calibration on a flat surface underestimates pressure on curved surfaces.
  — [Swanson et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001)
- Calibration recommendations:
  - Calibrate each sensor individually and in place before each session, under use-like curvature, shear, load type and duration.
  - Fit a 3rd- or 4th-order polynomial (r² ≥ 0.999).
  - Individual calibration reduced error more than fivefold versus a single generic curve (citing Schofield et al.).
  - Limit FlexiForce excitation to 2 V, because negative drift appeared above 3 V (citing Paredes-Madrid et al.).
  - The study sampled at 100 Hz.
  — [Swanson et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001)
- Cause and screening: FSR errors stem from polymer viscoelasticity, giving drift under constant pressure and hysteresis. In 96 specimens from two brands, null-force output voltage was inversely correlated with drift, but not with hysteresis. Machine-learning clustering could still separate high- and low-hysteresis units. — [PMC11511561 (Sensors 2024)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11511561/) (via search summary)
- Creep in FSR resistance depends on the sourcing voltage, and creep strongly affects overall accuracy (32 FSRs; Burgers rheological model). — [PMC5706281](https://pmc.ncbi.nlm.nih.gov/articles/PMC5706281) (via search summary)
- Readout circuit matters: in a 2024 bench comparison, the "UGA" circuit minimized hysteresis, drift and deadband, while a transimpedance amplifier (TIA) gave the best linearity. — [Frontiers in Electronics 2024, 1503424](https://frontiersin.org/articles/10.3389/felec.2024.1503424/full) (via search summary)
- Practical FSR calibration in a glove-adjacent system: input voltage was adjusted per subject until at least 3 of the band's sensors exceeded a 1.5 V threshold during a calibration gesture. Rest-state data were collected to set classification thresholds. — [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)
- RoboGlove linearized FSR output in hardware: variable-gain constant-voltage excitation made Vout ∝ F. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)

**EMG**
- Placement:
  - The FDS musculotendinous junctions lie 4–8 cm from the wrist crease. Signals there rise significantly only during power grasp, regardless of arm posture (n = 8 healthy).
  - Offline processing: 1000 Hz sampling, 20–450 Hz 4th-order Butterworth band-pass, 250 ms windows with 50 ms step.
  - Online: 500 Hz sampling, MAV over 250 ms with 200 ms step.
  — [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- MVC normalization protocol (Ironhand study):
  - Three 7 s power-grip MVCs with 1 min rest, recorded with and without the exoskeleton.
  - 1024 Hz sampling, 20–450 Hz 4th-order Butterworth band-pass.
  - Peak RMS over a 100 ms moving window; the highest of the three trials was used for normalization.
  - Task EMG expressed as peak %MVC.
  - Muscles: FDS, extensor carpi radialis (ECR), flexor carpi ulnaris (FCU).
  — [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- The same study cites Finneran & O'Sullivan (2013): power grip produced the highest forearm muscle activity among MVC exertions. — [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- Fatigue and EMG drift during holds: forearm muscles fatigue quickly in secure grasps, and MAV changes during long power grasps. A single threshold may therefore deactivate the glove against the user's intention, which motivated the low deactivation threshold. — [Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)
- Spacesuit RoboGlove EMG study: surface EMG on FDS, flexor carpi radialis (FCR), FCU, extensor digitorum (ED), extensor carpi radialis longus (ECRL), extensor carpi ulnaris (ECU) and extensor indicis (EI), analyzed by integrated EMG, RMS and median frequency. The expected fatigue signatures (falling median frequency, rising RMS) did not appear in most conditions, and the author concluded the protocol needed modification. — [Madden 2016, UT Austin thesis](https://tdl-ir.tdl.org/handle/2152/45595?show=full)

### Inferences
- In a sustained carry, a 15–30% FSR drift over about 4.5 min would make a pure proportional law F_assist = k × F_FSR creep in either direction. This argues for:
  - switching to a position or friction hold (the carry lock) rather than force-proportional assist during long holds
  - re-zeroing (tare) the FSR baseline each time the hand opens
  - logging raw FSR data alongside load-cell ground truth during studies
- Mounting FSRs on curved fingertips and loading them with shear will bias readings low (≈13–23% curvature error in one bench test). Calibrating on a finger-shaped fixture, or in situ against a load cell, is advisable.
- For the EMG phase, record FDS and an extensor (ECR or ED). Extensor co-contraction rose with the spacesuit RoboGlove, and ECR showed the largest change in the Ironhand study, so flexor-only EMG could miss effort shifts.

### Gaps
- No manufacturer datasheet numbers (e.g., Interlink FSR 400-series part-to-part repeatability, hysteresis %, temperature drift) were retrieved in this session.
- No source quantified FSR performance specifically inside a tendon glove at the fingertip over hours of use.
- No source reported total EMG-to-motor latency below the window-dominated 130–170 ms. Optimal window or step trade-offs specific to gloves were not found.

## Key question 3: How to evaluate a grip-augmentation glove in HRI user studies (metrics, protocols, typical results, sample sizes)

### Takeaway
Effect sizes in published glove evaluations are modest and variable, and sample sizes are small (n = 3–20 in lab studies with healthy users):
- Ironhand: peak-%MVC reductions of 0.5–6% (not significant) in controlled drilling, and up to about 20% (ECR) in demolition.
- A pneumatic glove: about 18% MVC mean assistance, and about 70% workload reduction at a 20 N pinch.
- A larger 4-week home RCT (n = 91) of ironHand used dynamometry, Box and Block, Jebsen-Taylor and SUS.

HRI-specific constructs have validated tools but almost no glove-specific use yet: agency (intentional binding plus questionnaire) and trust (Jian et al. 2000, plus newer exoskeleton-specific trust dimensions).

### Cited Findings

**EMG and effort outcomes**
- Ironhand 2.0, Study I (controlled): n = 10 healthy male students, within-subject, 15 min simulated drilling. Each cycle was a 70 N push held 3 s with 3 s rest (≈7 cycles/min), paced by Arduino. Peak %MVC fell 5.34% (FDS, p = 0.252), 5.74% (ECR, p = 0.206) and 0.48% (FCU, p = 0.892), none significant. Borg CR-10 exertion showed no significant change. — [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- Ironhand 2.0, Study II (uncontrolled concrete demolition): n = 3 analyzed (one of four lost to EMG malfunction).
  - ECR: −20.44% (p = 0.036, Cohen's d = 2.945)
  - FDS: −3.35% (ns, d = 0.418)
  - FCU: −17.11% (ns)
  - Perceived sprain fell 36% (p = 0.016).
  - Users rated the device supportive, comfortable and easy to use, and said they would use it again.
  - The abstract cites a 27% maximum ECR reduction, while the results text reports 20.44%. The two do not match.
  — [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- Ibrahim et al. describe n = 10 as consistent with earlier exoskeleton pilot studies (Park et al. 2022; Gonsalves et al. 2021; de Vries et al. 2021; Huysamen et al. 2018). — [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)
- Textile pneumatic glove (Queen Mary, 2024): n = 20 healthy participants; pinch grasps at several force levels on an instrumented object, with and without the glove; linear mixed-effects models.
  - Mean assistance ≈18% MVC.
  - Workload reduction ≈70% at a 20 N pinch, and 100% for some participants.
  - Glove assistance 15–23 N depending on hand size.
  - Methodological control: participants relaxed the hand while the glove was activated. Activation alone raised EMG by a mean 6.5% MVC, so the authors argue true assistance is about 6.5% MVC higher than measured.
  - Healthy participants were chosen to avoid the safety and ethical complexities of testing vulnerable groups.
  — [Suulker et al. 2024, arXiv 2408.00048](https://arxiv.org/html/2408.00048v1)
- Spacesuit RoboGlove: n = 6 (some results n = 4), within-subject across barehand, Phase VI glove pressurized to 4.3 psi, and SSRG at 4.3 psi. The task was cyclic dynamic gripping with constant-force holds on a hand dynamometer.
  - The SSRG reduced FDS, FCR and FCU effort compared with the unpowered pressurized glove, but increased extensor effort, notably ED.
  - It brought FDS, FCR and ECU effort near barehand levels in 4 subjects.
  - Subjective fatigue was lower in the first half of the session.
  — [Madden 2016](https://tdl-ir.tdl.org/handle/2152/45595?show=full)

**Functional tests, dynamometry, and usability**
- ironHand pilot multicentre RCT: n = 91 adults over 55 (mean age ≈73) with self-reported hand decline, mostly rheumatoid arthritis, osteoarthritis or stroke. Arms: assistive (30), therapeutic (28) and control (33); 4 weeks of home use; 14 dropouts.
  - Outcomes: Jamar handgrip, pinch strength, Box and Block Test (BBT), Jebsen-Taylor Hand Function Test (JTHFT) and SUS.
  - Results: handgrip improved only in the therapeutic arm (12.4 → 15.4 kgf, p < 0.001; group×time p = 0.009). BBT improved in the assistive arm (+3.6 blocks, p = 0.007) but also in controls (+2.6, p = 0.025). JTHFT improved in all arms with no between-group difference.
  - SUS mean 73 (range 48–100); assistive arm 77.
  - Logged use was about 45 min/day (assistive) vs about 21 min/day (therapeutic), from diaries of only 21/77 participants.
  - No adverse events were reported.
  — [Radder et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161)
- A 2021 systematic review of usability and workload tools for rehabilitative exoskeletons found BBT (used in 6 studies) and JTHFT (5 studies) among the standardized functional measures. — [La Bara et al. 2021, Applied Sciences 11:7146](https://cris.unibo.it/bitstream/11585/830110/2/applsci-11-07146-v2.pdf) (via search summary)
- A scoping review of hand-exoskeleton prototypes concluded that a standardized effectiveness evaluation method is lacking. It recommends combining technical performance metrics with user-experience metrics. — [Ergonomic Evaluation Methods for Hand Exoskeleton Prototypes: A Scoping Study](https://openaccess.cms-conferences.org/publications/book/978-1-964867-36-6/article/978-1-964867-36-6_67) (via search summary)

**Sense of agency**
- Endo et al. 2020 used an intentional-binding paradigm plus a self-report questionnaire in a virtual, machine-assisted reaching task with a physically coupled device (able-bodied participants), varying the assistive-force profile. Participants reported stronger agency when "appropriately assisted," even though they contributed less to the task. Binding and self-report were consistent. The authors propose agency as an objective measure of human-in-the-loop control quality. — [Endo et al. 2020, Frontiers in Human Neuroscience 14:114](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7227379/)

**Trust**
- Jian, Bisantz & Drury (2000) built a trust-in-automation scale from elicitation, questionnaire and paired-comparison studies. It has 12 factors and includes negatively keyed distrust items. — [GMU HRI scale database entry](https://hriscaledatabase.psychology.gmu.edu/trust/2025/02/20/TIA.html); [Jian et al. 2000 (DTIC report)](https://apps.dtic.mil/sti/pdfs/ADA395339.pdf)
- Stirling, Wu & Peng (2024) argue that wearable robots need adapted trust measures because they apply forces directly to the body.
  - Perception sub-dimensions to measure separately: safety, dependability (e.g., "activates at the right time"), understandability, reliability, integrity.
  - Direct measures: task intervention via antagonist activation or interaction forces, behavioral compensation, gaze, deployed usage, and muscle co-contraction.
  - They recommend repeated measures over time and task-specific item wording.
  — [Stirling et al. 2024, arXiv 2407.07200 (HRI '24 workshop)](https://arxiv.org/html/2407.07200v1)

**Workload and usability instruments seen in exoskeleton trials**
- SUS was used as a primary outcome in exoskeleton trials; NASA-TLX and a Flow State Scale were registered as outcomes in an upper-limb exoskeleton trial. — [ClinicalTrials.gov NCT07000279](https://clinicaltrials.gov/study/NCT07000279); [NCT05280431](https://clinicaltrials.gov/study/NCT05280431) (via search summary; specific trial-to-instrument mapping not verified)

### Inferences
- A defensible design for the planned gain study:
  - within-subject, about 3–4 gain levels including k = 0 (glove worn, unpowered) and a bare-hand baseline
  - counterbalanced order (Latin square)
  - n ≈ 12–20 healthy adults
  This matches or exceeds the n = 10–20 typical of the pilots above. The unpowered-glove condition is needed to separate device mass and stiffness effects from assist effects.
- Include the Suulker "relaxed hand, device active" condition so that EMG picked up from tendon loading or skin motion is not mistaken for user effort.
- Primary physical outcomes: %MVC RMS of FDS plus an extensor (ECR or ED) during fixed-load holds (e.g., load-cell-paced holds like the 70 N, 3 s on / 3 s off cycle), and time-to-fatigue or endurance at a fixed %MVC. Secondary: dynamometer grip, BBT and JTHFT, to check that dexterity is not harmed.
- HRI outcomes:
  - NASA-TLX for workload and SUS for usability
  - agency: intentional binding (action-tone interval estimation) plus a short agency questionnaire
  - trust: Jian et al. scale plus wearable-specific items on safety, timing and dependability (Stirling et al.), with a behavioral proxy (co-contraction or grip overshoot)
  - QUEST 2.0 if a device-satisfaction measure is wanted
- For the carry-lock trust study, measure trust before and after an induced or scripted release failure. Stirling et al. imply post-error measurement is informative but give no protocol.
- Expect small-to-moderate EMG reductions in real tasks (Ironhand: not significant in controlled drilling). Power the study on within-subject effects and report effect sizes, not only p-values.

### Gaps
- No published grip-augmentation glove study used intentional binding, an embodiment questionnaire, or the Jian trust scale. These HRI measures would be novel in this device class, which is both an opportunity and a lack of benchmarks.
- No glove study found used SHAP, ARAT or QUEST 2.0, so typical results for these instruments with grip gloves are unknown.
- No Bioservo Carbonhand or SEM Glove EMG-reduction percentages from peer-reviewed sources were retrieved, and no RoboGlove EMG percentage reductions were found (the thesis abstract gives none).
- No dedicated time-to-fatigue or endurance results for powered grip gloves were found. Madden 2016 reports that fatigue indices did not behave as expected.

## Key question 4: Safety hazards, limits, mitigations, and relevant standards

### Takeaway
Documented glove mitigations include:
- firmware fault detection that fully opens the glove (over-temperature, over-current, low battery, sensor loss)
- encoder soft limits with magnitude-limited zones near end of travel
- drivetrain backdrivability when unpowered
- a mechanical escape (unzipping the glove)

Quantitative body-contact limits come mainly from industrial cobot guidance (ISO/TS 15066, pain-threshold based, with values the source calls provisional) and from skin-pressure literature: capillary occlusion about 4–6 kPa, cuff pain onset about 20–27 kPa. Formal standards apply by intended use:
- IEC 80601-2-78 for medical rehabilitation or compensation robots, which defers personal care robots to ISO 13482
- IEC 62133-2 for Li-ion packs
- ISO 10993-1 for skin contact

### Cited Findings

**Device-level mitigations reported**
- RoboGlove firmware: the MCU monitors system status, and if any off-nominal operation is detected the glove "will automatically open completely and cease actuation." LEDs indicate the fault type. Fault conditions include high motor temperature, high battery temperature, high motor current, low battery voltage and loss of sensor feedback. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- RoboGlove mechanical safety: the drivetrain is backdrivable when power is removed, and the glove can be unzipped to remove the hand "if operation fails in an abnormal position." Encoder soft limits zero the motor command, preceded by a magnitude-limited zone. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- RoboGlove reduced motor current during holds to avoid overheating, a thermal hazard tied to sustained grip. The battery monitor alerts at low charge. — [Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)
- In an FMG-controlled glove, misclassification during holding is called "very critical" because it "can cause undesirable movement/action, especially if subject is holding an object." — [Islam & Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)
- Ironhand caps additional force at "up to 16 N" per finger. — [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)

**Contact force and pressure limits (ISO/TS 15066 and related work)**
- ISO/TS 15066 gives biomechanical limits for 29 body regions, tied to pain thresholds [secondary]:
  - pressure limits apply to semi-sharp clamping contacts
  - force limits apply to impacts or pinching over blunt surfaces
  - the first-edition values were estimated from literature and are considered preliminary or provisional
  — [NIST, "Head-to-toe biomechanical thresholds"](https://www.nist.gov/document/head-toe-biomechanical-thresholds-protect-robot-operators-against-injuries); [DGUV FP430 report](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf); [DIN contents listing](https://www.din.de/de/mitwirken/normenausschuesse/nam/veroeffentlichungen/wdc-beuth:din21:250504228/toc-2428815/download)
- A Fraunhofer IFF / DGUV study derived verified pressure and force limits for all 29 body parts, intended to replace the literature-based values. — [IFA/DGUV final report](https://presse.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf) (via search summary)
- Severity criteria [secondary]: limits are based either on the pain threshold ("transition from a feeling of pressure to a feeling of pain") or on injury onset, depending on the risk assessment. Origins include DGUV project FP 317 (quasi-static limits measured with a small plunger) and later Fraunhofer IFF projects on dynamic limits. — [DGUV IFA, Medical/biomechanical requirements](https://www.dguv.de/ifa/fachinfos/kollaborierende-roboter/medizinisch-biomechanische-anforderungen/index-2.jsp)
- ISO/TS 15066 contact definitions [secondary, quoted by Kirschner et al.]:
  - Quasi-static contact: the body part is constrained in its motion and loaded for an extended time.
  - Transient contact: the body part can recoil, so contact is short.
  - Kirschner et al. show these definitions are logically inconsistent. One TÜV Austria interpretation treats any contact of at most 0.5 s where the person can withdraw as transient.
  — [Kirschner et al., "ISO/TS 15066: How Different Interpretations Affect Risk Assessment," arXiv 2203.02706](https://arxiv.org/pdf/2203.02706)

**Skin and interface pressure**
- Reference points from the wearable and exoskeleton literature:
  - about 4.3 kPa (32 mmHg), cited as the pressure that blocks skin capillary flow
  - an average capillary pressure of 6.27 kPa, above which vessel constriction reduces tissue oxygenation
  - pain onset in healthy users at 20–27 kPa under circumferential cuff pressure on the lower limb
  - instantaneous pressure-pain thresholds of about 280–480 kPa
  - a soft-exosuit recommendation to keep inflation pressures below 14 kPa
  - thigh-strap pressures up to about 37 kPa measured during powered-exoskeleton walking in a spinal cord injury user, who could not report discomfort because of impaired sensation
  — reported across [Tamez-Duque et al. 2015, PMC4367424](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367424); [Sposito et al., WeRob 2018](https://re.public.polimi.it/bitstream/11311/1071136/1/WeRob2018_sposito_rev_3_final.pdf); [arXiv 2601.17249](https://arxiv.org/pdf/2601.17249) (via search summary; which value comes from which paper was not verified individually)
- Interface pressure alone is an insufficient safety criterion, since tissue risk also depends on load direction (shear) and duration. Design criteria for exoskeleton interfaces are still lacking. — same sources as above (via search summary)

**Standards (scope and applicability) [secondary]**
- IEC 80601-2-78:2019 (Amd 1:2024): basic safety and essential performance of medical robots that physically interact with a patient with an impairment to support or perform rehabilitation, assessment, compensation or alleviation of movement functions.
  - Exclusions: prostheses (ISO 22523), electric wheelchairs (ISO 7176), and personal care robots (ISO 13482).
  - A second edition (IEC/DIS 80601-2-78) is in enquiry. Its draft explicitly lists upper- and lower-limb exoskeletons and robotic orthoses for those purposes.
  — [iTeh catalog, IEC 80601-2-78:2019](https://standards.iteh.ai/catalog/standards/iec/ad2d76e1-de30-4802-b5cc-618bc444630e/iec-80601-2-78-2019); [BSI draft project 2025-00658](https://standardsdevelopment.bsigroup.com/projects/2025-00658); [IEC webstore](https://webstore.iec.ch/publication/33594)
- ISO 13482 covers safety requirements for personal care robots. Its clauses were not retrieved. — [ISO 13482 catalog page](https://www.iso.org/standard/53820.html) (title only; content not verified in this session)
- IEC 62133-2:2017: safety requirements and tests for portable sealed secondary lithium cells and batteries under intended use and reasonably foreseeable misuse. Tests include external short circuit (cell and battery), overcharge, forced discharge, crush, and a country-specific forced internal short circuit. A 2021 amendment reportedly revised the overcharge (7.3.6) and crush (7.3.5) tests and charging parameters. — [iTeh catalog IEC 62133-2:2017](https://standards.iteh.ai/catalog/standards/iec/b2bb0fcc-56f5-462f-8637-68a21a1139e6/iec-62133-2-2017); [EN 62133-2:2017 listing](https://standards.iteh.ai/catalog/standards/clc/ad0ed9cb-9217-4766-a4f3-1f8ea13386b7/en-62133-2-2017); [Battery Design summary](https://www.batterydesign.net/legislation-rules-and-regulations/iec-62133-2/)
- ISO 10993-1 / FDA biocompatibility:
  - For a surface device on intact skin with limited contact (≤24 h), the endpoints to consider are cytotoxicity, sensitization and irritation.
  - FDA says its endpoint tables are "a framework... not a checklist for testing."
  - FDA's Attachment G policy can waive these for intact-skin devices made of common materials, excluding devices that contain fluids or creams.
  - ISO 10993-1:2025 has been published, so check whether the endpoint matrix changed.
  — [FDA, Biocompatibility endpoints by device category](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-device-category); [FDA, endpoints by contact duration](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-contact-duration-periods); [ISO 10993-1:2025 preview](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+10993-1-2025.pdf)

### Inferences
- The project's zero-power carry lock is the highest-consequence hazard. It is effectively an entrapment mode: a non-backdrivable hold is the opposite of RoboGlove's backdrivable fail-safe. Minimum mitigations implied by the sources:
  1. A power-independent manual release reachable by the other hand, analogous to RoboGlove's "unzip" escape. Test it under maximum rated load.
  2. Firmware that releases the lock on fault conditions (over-current, over-temperature, low battery, sensor loss), mirroring RoboGlove's fail-open behaviour. This requires the release actuation itself to work at low battery, e.g., a reserved energy budget.
  3. A release command that cannot be confused with ordinary grasping, such as a thumb-tip sensor or a distinct gesture, as in RoboGlove's door-glass mode and EGPO's Morse-code control.
  4. A release-time specification measured in testing (e.g., time from command to fingers free).
- Force limits: commercial practice of up to 16 N per finger (Ironhand) and research gloves at 15–35 N total grasp assist (Suulker, Cheon) give a sensible order of magnitude for first studies. Apply motor-current limits in firmware plus a mechanical torque limit or slip clutch (a "mechanical fuse") on the spool, so a firmware fault cannot exceed the cap.
- ISO/TS 15066 targets industrial cobots, not worn devices, so it is at best an analogy for pinch points between tendon guides and skin. The pain-onset logic and the quasi-static vs transient distinction are still useful for setting test acceptance criteria on the fingers.
- Interface pressure: fingertip and dorsal tendon anchors concentrate load. With the pressures above (capillary occlusion about 4–6 kPa, cuff pain onset about 20–27 kPa) and the 37 kPa strap example, keeping sustained-hold interface pressure in the low tens of kPa and limiting hold duration is a reasonable conservative target. That target is my inference, not a cited standard.
- Healthy participants with normal sensation can report discomfort, unlike the SCI example. Include a verbal stop word, an experimenter-held kill switch, and pre-session skin checks.
- Standards applicability: an undergraduate research prototype for healthy users is not a medical device under IEC 80601-2-78 unless it is claimed for rehabilitation or compensation. Using its risk-management approach (ISO 14971) and IEC 62133-2-certified cells is still good practice and strengthens an IRB application.

### Gaps
- Specific ISO/TS 15066 Annex A numeric values for hand regions (index-finger pad, end joint, thenar eminence, palm, back of hand) could not be retrieved from an accessible primary or secondary source this session. Commonly reproduced figures, such as about 140 N quasi-static force for the hand and finger region, are unverified here and should be checked against Annex A or the DGUV FP430 report before use.
- No source gave finger hyperextension or range-of-motion safety limits specific to hand exoskeletons.
- No source gave touch-temperature limits for glove surfaces. IEC 60601-1 applied-part temperature clauses were not retrieved.
- ISO 13482, IEC 60601-1 and ISO 14971 clause contents were not retrieved, and no documented release-time requirement for exoskeleton locks was found.
- No published incident or adverse-event data specific to powered grip gloves were found. Radder et al. 2019 reported no adverse events in n = 91.

## Key question 5: Ethics and IRB requirements for US undergraduate studies with human participants

### Takeaway
Under the Common Rule (45 CFR 46, revised effective January 2019), institutions typically require undergraduate studies to be supervised by a faculty member, who is usually listed as PI. The study must be submitted to the IRB before any data collection, because approval cannot be granted retroactively. Whether it qualifies for exempt or expedited review depends on a minimal-risk determination and the categories. A study of a powered investigational device may also need a device-risk determination, significant risk (SR) or nonsignificant risk (NSR), which is separate from "minimal risk."

### Cited Findings
- All student research activities must be supervised by a faculty member; some student activities may not need IRB review beyond that supervision. — [University of Colorado Boulder guidance](https://www.colorado.edu/researchinnovation/media/6094) (via search summary)
- Undergraduates cannot serve as PI at UCF: the faculty advisor is PI and the student is Co-PI. Other institutions take a similar approach (College of Charleston lists undergraduates as research associates under a faculty sponsor). — [UCF IRB FAQ](https://www.research.ucf.edu/compliance/irb-faq/); [College of Charleston, Students as Researchers](https://charleston.edu/research-grants-admin/files/documents/irb-docs/students-as-researchers.pdf)
- Exempt review requires no more than minimal risk and fit to an exempt category. Expedited review requires no greater than minimal risk and fit to an expedited category. Minimal risk is generally described as not exceeding the risks of everyday life. — [UCF IRB FAQ](https://www.research.ucf.edu/compliance/irb-faq/)
- Who decides exemption differs by institution: Brown says the faculty advisor decides whether conditions are met, while Utah State says only the IRB can make exemption determinations. — [Brown University, undergraduate research guidance](https://division-research.brown.edu/research-cycle/conduct-research/human-subjects-research/need-hrppirb-review/undergraduate); [Utah State IRB basics](https://research.usu.edu/irb/basics.php)
- IRB approval cannot be granted retroactively. — [Salt Lake Community College policy 6.1.020](https://slcc.edu/policies/docs/6.1.020-human-subjects-research.pdf)
- The Common Rule was substantially revised in 2018, with changes effective January 2019. — (via search summary of institutional pages; e.g., [Utah State IRB basics](https://research.usu.edu/irb/basics.php))
- Device studies:
  - FDA has final authority on SR vs NSR. Otherwise, the IRB reviews the sponsor's determination for each study and modifies it if it disagrees.
  - SR studies need an FDA-approved investigational device exemption (IDE) before starting. NSR studies need only IRB approval.
  - If an IRB disagrees with an NSR claim, the sponsor must report this to FDA within five working days.
  - IRBs should not confuse the SR/NSR determination with "minimal risk."
  — [FDA guidance, Significant Risk and Nonsignificant Risk Medical Device Studies](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/significant-risk-and-nonsignificant-risk-medical-device-studies); [Duke IRB SR/NSR guidance (2024)](https://irb.duhs.duke.edu/sites/default/files/2024-12/Significant%20Risk%20Non%20Signif%20Risk%20Device%20Determinations%2012-3-2024.pdf); [NIH IRBO, Research Involving Medical Devices (2025)](https://irbo.nih.gov/documents/135/Research_Involving_Medical_Devices-January_2025.pdf)
- Example of the healthy-participant rationale: Suulker et al. chose healthy participants for an assistive-glove EMG study to avoid the safety and ethical complexities of testing with vulnerable groups. — [Suulker et al. 2024](https://arxiv.org/html/2408.00048v1)

### Inferences
- Practical steps for the project:
  1. Recruit a faculty PI.
  2. Complete human-subjects training (e.g., CITI) as most institutions require.
  3. Submit a protocol including a device description and risk analysis (hazards, limits, and the carry-lock release mitigations from Key question 4), surface-EMG and dynamometer procedures, exclusion criteria (hand injury, skin conditions, implanted electronic devices), stopping rules, and adverse-event reporting.
  4. Wait for written approval before piloting with anyone other than the investigators. Many IRBs also treat self-experimentation as needing review, so check local policy.
- Because a powered, force-applying prototype with a locking mode is not an everyday-life risk, expect expedited (or possibly full-board) review rather than exempt. The IRB may also ask for a documented NSR rationale even though the device makes no medical claims. That expectation is my inference; local IRB policy governs.
- If the device or its claims drift toward rehabilitation or "compensation" for impairment, both FDA device rules and IEC 80601-2-78 become more relevant. Keeping studies framed as HRI and human-factors research with healthy adults simplifies oversight.

### Gaps
- The HHS OHRP page listing expedited review categories returned HTTP 403 and could not be quoted. From prior knowledge, unverified this session, expedited category 4 covers noninvasive procedures routinely used in clinical practice, including physical sensors on the body surface and moderate exercise or muscular strength testing. The applicability section is also recalled to note that studies evaluating the safety and effectiveness of medical devices are generally not eligible for expedited review. The report writer should verify both points against the OHRP page or 45 CFR 46 before relying on them.
- No source specifically addressed how FDA treats a non-medical, research-only grip-augmentation prototype on healthy volunteers. Whether IDE regulations (21 CFR 812) apply at all to a device with no medical intended use was not resolved.
