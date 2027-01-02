# Actuation sizing for a tendon-driven grip-augmentation glove: Bowden friction, micro gearmotors, tendons, batteries

Research date: 2026-12-21. Project assumptions being checked: four N20 micro gearmotors with encoders (one per finger), ~3 mm spool radius, 0.5-0.8 mm Dyneema tendons in short PTFE-lined Bowden sheaths over the wrist, +20-30 N added grip across four fingers, tendon tension ~10x added fingertip force, x1.5 sheath friction budget for ~180-270 deg total bend, 2S ~350 mAh LiPo, zero-power carry lock for static loads.

Labels used below: **[MFR]** = manufacturer or retailer claim, not independently verified. **[SECONDARY]** = number came from a citing source or search summary, not the primary paper's text. **[CALC]** = my arithmetic from the cited inputs.

---

## 1. Bowden cable friction: is x1.5 a reasonable budget for ~180-270 deg total bend?

### Takeaway
x1.5 holds only for clean, low-friction PTFE at the low end of the bend range. It implies an effective friction coefficient of mu <= 0.13 at 180 deg, or mu <= 0.086 at 270 deg. Published coefficients run from about 0.04 to 0.2, and one measured value is about 0.10. At 270 deg, mu = 0.10 already gives x1.6. Plan for about x1.6 nominal and x2.0 worst case, and treat the capstan model as approximate: one thesis found real Bowden cables do not follow it.

### Cited Findings
- A study of feedforward friction compensation by loop routing found that Bowden efficiency (output/input tension) falls from 1 to about 0.53 as total sheath bend goes from 0 to 2*pi (360 deg). Mu was found by measuring input and output tension with the sheath held at 2*pi. The excerpt does not name the sheath material. — [Feedforward Friction Compensation of Bowden-Cable Transmission Via Loop Routing (CMU-hosted PDF)](http://www.cs.cmu.edu/~cga/c/0273.pdf) (search snippet; full text was unreachable)
  - [CALC] 0.53 at 2*pi gives mu = -ln(0.53)/(2*pi) ≈ 0.10.
- Friction coefficients used or measured in exoskeleton Bowden work: 0.055 (knee exoskeleton), 0.126 (elbow exoskeleton with the same cable), and 0.04 (taken from earlier Bowden studies). One source says even PTFE sheaths leave mu at roughly 0.04-0.2 depending on conditions. — [SECONDARY] These came from search summaries over [Elbow-sideWINDER (PMC10369055)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10369055/), [Tendon-driven wrist ab/adduction mechanism (arXiv 2604.20893)](https://arxiv.org/pdf/2604.20893) and [Model-based method for minimizing reflected motor inertia in off-board actuation (PMC7546429)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7546429/). I did not verify which number comes from which paper.
- A University of Minnesota characterization of lightweight, low-force cable and hydraulic transmissions found that traditional Bowden cables do **not** follow the capstan equation, although efficiency still falls as wrap angle grows (a 360 deg configuration was tested). The numeric efficiencies were not readable (HTTP 403). — [Characterization of Lightweight, Low-Force Cable and Hydraulic Transmission Systems (UMN)](https://conservancy.umn.edu/handle/11299/243040) (search summary)
- Schiele et al.'s Bowden actuator for force-feedback exoskeletons recommends low-friction pairings (PTFE-coated steel cable in a PTFE liner) and reports that friction changes with the accumulated bend angle of the sheath. — [Bowden Cable Actuator for Force-Feedback Exoskeletons (ResearchGate)](https://www.researchgate.net/publication/224685346_Bowden_Cable_Actuator_for_Force-Feedback_Exoskeletons) (search summary)
- A tendon glove close to this design (Alicea et al., 2021) used 0.5 mm braided Dyneema in 1.5 mm ID PTFE tubing inside 4 mm OD helical Bowden sheaths (Asahi). The authors call friction "nontrivial" and say it grows with load (tested up to 50 N). They saw backlash as a near-constant position error and a dead zone at the start of loading and during unloading. Both the tendon and the Bowden coil showed stiffness hysteresis, larger in the coil. Numeric values appear only in figures. — [Alicea et al., "A soft, synergy-based robotic glove for grasping assistance," Wearable Technologies 2021 (PMC10936321)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- A lightweight Bowden-actuated robotic hand used 0.75 mm nylon-coated stainless wire in PTFE tube (1 mm ID / 2 mm OD). The authors note that tight curvature raises friction losses and recommend large bend radii. No efficiency numbers in the excerpt. — [Antagonistic Bowden-Cable Actuation of a Lightweight Robotic Hand (arXiv 2512.24657)](https://arxiv.org/pdf/2512.24657)
- A patent says Bowden efficiency can drop as low as 25% for large-angle bends. No test conditions are given. — [US patent "Efficient bowden cable system" (10655670)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10655670)
- Hysteresis and phase delay: nonlinear friction between inner cable and sheath is described as a major source of hysteresis and phase delay in Bowden-driven exoskeletons. — [Learning-Based Repetitive Control of a Bowden-Cable-Actuated Exoskeleton with Frictional Hysteresis (PMC9611146)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9611146/). Tendon-sheath friction and backlash hysteresis are also modeled in [Do et al., tendon-driven endoscopic robots (arXiv 1702.02063)](https://arxiv.org/pdf/1702.02063).
- Published compensation methods: normalized Bouc-Wen backlash-hysteresis models (used on a Bowden soft exosuit), a Preisach-based recurrent neural network for configuration-specific hysteresis (Kim et al., IEEE RA-L 2022), vibration-assisted hysteresis reduction (Park et al., IROS 2025), and a proxy return tendon loop for configuration-dependent compensation (2026). Jeong & Cho's "Control of a Bowden-cable actuation system with embedded BOA sensor for soft wearable robots" (IEEE TIE 2019) measures sheath bend angle to compensate friction. — [PRTL: Proxy Return Tendon Loop (arXiv 2605.16870)](https://arxiv.org/pdf/2605.16870) [SECONDARY: these citations come from its related-work list or search summaries]. Loop routing is a feedforward compensation method of its own ([CMU PDF](http://www.cs.cmu.edu/~cga/c/0273.pdf)).
- Spool-specific issue: a tendon on a spool must stay under tension or it can derail. SNU's slack-enabling mechanism (used on Exo-Glove) keeps the motor-side tendon tensioned while the glove-side tendon goes slack. — [SNU Biorobotics lab paper (PDF)](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)

### Inferences
- [CALC] Capstan factor T_motor/T_finger = e^(mu*theta):

| mu | 90 deg | 180 deg | 270 deg | 360 deg |
|---|---|---|---|---|
| 0.05 | 1.08 | 1.17 | 1.27 | 1.37 |
| 0.08 | 1.13 | 1.29 | 1.46 | 1.65 |
| 0.10 (≈ CMU measured) | 1.17 | 1.37 | 1.60 | 1.87 |
| 0.13 | 1.23 | 1.50 | 1.85 | 2.26 |
| 0.15 | 1.27 | 1.60 | 2.03 | 2.57 |
| 0.20 | 1.37 | 1.87 | 2.57 | 3.51 |

- Conclusion on x1.5: reasonable at about 180 deg with clean PTFE and Dyneema. At 270 deg budget **x1.6 nominal and x2.0 for worst case** (tight radii, sweat or grit, high load, aged liner). "Total bend" must include every place the tendon slides: wrist sheath bends, the turn into the spool, and especially glove-side guides over the knuckles and fingers. In soft gloves those guides often add more friction than the sheath itself (see the 37% overall efficiency in Section 2).
- Friction direction matters for the carry lock. When the hand loads the tendon and the lock holds at the motor end, sheath friction resists tendon movement toward the hand, so the lock sees roughly finger tension / e^(mu*theta), not more. Friction therefore helps holding and hurts driving. When the motor pays out tendon, finger-side tension lags, producing the dead zone and hysteresis Alicea et al. observed. Encoder position control at the motor will not equal fingertip force control without a force sensor or a hysteresis model.
- Sheath type (my reasoning, not measured here): plain PTFE tube compresses and shortens under load, causing lost motion and hysteresis. A coil-wound, compression-resistant housing with a PTFE liner (the Alicea build, or bicycle *brake* housing) keeps length better. Bicycle *shift* housing (longitudinal strands) is compressionless but stiff to bend. Keep bend radius large, at least ~20-30 mm if possible, given the guidance above. Treat this radius as engineering judgment, not a sourced figure.
- Preload: in the ideal capstan model friction is proportional to tension, so efficiency does not depend on load. Real data (Alicea; UMN thesis) deviate, with a dead zone at low load. A small standing preload (a few N) removes slack and dead zone at the cost of constant friction and spool torque.

### Gaps
- I found no paper that directly measures efficiency vs bend angle for Dyneema in PTFE-lined sheaths at glove-scale loads (10-100 N). The CMU, UMN, ETH (Hofmann, "Bowden cable based remote actuation system for wearables") and "Sensorless model-based tension control for a cable-driven exosuit" (arXiv 2406.18412) texts could not be retrieved (connection refused, 403, binary PDF). Those are the best follow-ups.
- No quantitative data found on **speed** dependence (viscous or Stribeck effects) for PTFE-Dyneema pairs.
- A search snippet reported that tension-control error fell from 5.21 N to 0.50 N over 0-400 deg sheath bend with bend-angle compensation. The snippet's attribution was unclear (possibly Jeong & Cho 2019), so I am not citing it as fact.
- I found no Harvard soft-exosuit Bowden efficiency number in this pass.

---

## 2. Actuators in existing tendon gloves: motors, ratios, force, closing time; one motor per finger vs differential

### Takeaway
Most published soft tendon gloves use **one actuator driving several fingers** through underactuation, differentials or synergies. Examples: HERO, Gerez et al.'s four-output differential, Alicea et al. (one Maxon EC-i 40 for three tendons), and the Exo-Glove/Exo-Glove Poly family. They deliver roughly 6-16 N fingertip or pinch force. Per-finger actuation is less common and, where reported (e.g., Xu et al., 2022), uses 380:1 and 1000:1 micro gearmotors and reaches only 5-8 N per fingertip. Overall tendon-to-grasp efficiency in soft gloves can be as low as 37%. I found almost no closing-time data.

### Cited Findings
- **Alicea et al. 2021 (synergy glove):** one Maxon EC-i 40 brushless motor drives all three tendons. 0.5 mm braided Dyneema in PTFE-lined helical sheaths. Actuation unit under 1 kg. Fingertip force rises linearly with motor current. Flexor (FDS) EMG fell 22.8% on average, with less benefit above 15 N. — [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- The same paper's comparison table (garbled in extracted text, so verify against the original) lists fingertip force of about 15 N for its own glove, 6-8 N for Exo-Glove Poly II, 10 N for the HERO glove and 15 N for the SEM glove. — [SECONDARY] [Alicea et al. PDF, SSSA repository](https://www.iris.sssup.it/retrieve/0ed37e5e-563a-4ea8-9aab-531e458dbb5e/03_p_2021_a-soft-synergy-based-robotic-glove-for-grasping-assistance.pdf)
- **HERO glove (Yurkewich et al., 2019):** one non-backdrivable motor for all five digits, mounted on the hand. Alicea et al. note this "adds significant bulk and mass to the hand." — [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- **Gerez et al., EMBC 2019 (New Dexterity):** one motor drives a four-output differential. Calculated maximum is about 135 N per tendon; measured tendon tension was 39 N. — [An Underactuated, Tendon-Driven, Wearable Exo-Glove with a four-output differential (PDF)](https://www.newdexterity.org/2019_EMBC_WearableExogloveFourOutputDifferentialMechanism.pdf) (search summary)
- **Adaptive tendon-driven exo-gloves (same group):** 16.4 N maximum power-grasp force for the motorized version, 13.9 N for the body-powered version. — [On the Development of Adaptive, Tendon-Driven, Wearable Exo-Gloves (Academia.edu)](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement) (search summary)
- **Graspy Glove / Popov, Gaponov & Ryu, IEEE/ASME TMECH 2017:** cable-driven soft exoskeleton using DC motors. Measured maximum pinch force 16 N, which the authors call one of the highest power-to-weight ratios among portable hand-assist devices. Motor count and model not retrieved. — [KAIST record](https://koasas.kaist.ac.kr/handle/10203/264233?mode=full)
- **Exo-Glove Poly II (Kang et al., Soft Robotics 2019):** polymer glove with sheathed tendons and an off-hand actuation unit. Uses the same underactuation and dual-slack-enabling mechanism as Exo-Glove and Exo-Glove Poly. — [SECONDARY, SNU Biorobotics lab PDFs](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf). A student report cites Exo-Glove at 20 N pinch and 40 N grasp. — [SECONDARY, UW-Madison BME design report](https://bmedesign.engr.wisc.edu/projects/f24/get_a_grip/file/view/30b4d18b-2bc1-45e0-8d07-52b7a16359db/Preliminary%20Report.pdf). This conflicts with the 6-8 N fingertip figure in Alicea's table; the two likely measure different things (pinch or grasp vs. per-fingertip).
- **Soft hand exoskeleton with a novel tendon layout (IEEE Trans. Haptics 2023):** average grasping force was **37%** of motor output force. The authors partly blame low friction between the object and TPU parts. — [DOI 10.1109/TOH.2023.3273908](https://doi.org/10.1109/toh.2023.3273908) (search summary)
- **Tendon-driven assistive hand for mirror therapy:** reached at most 6.4 N fingertip force per finger, short of its 10 N target. — [Canterbury Christ Church Univ. PDF](https://pure.canterbury.ac.uk/ws/portalfiles/portal/18174357/Camery%20Ready-CC-087-Tendon%20Driven%20Assistive%20hand%20for%20Mirror%20Based%20Robotic%20Therapy.pdf)
- **Per-finger micro gearmotors, Xu, Guo, Bravo & Ben-Tzvi, IEEE T-RO 2023 (brachial plexus glove):** seven gearmotors, 380:1 in linear series-elastic actuators (leadscrew) and 1000:1 in rotary SEAs, driven by Pololu motor drivers. Linkage-driven, not tendon-driven. 10 N per-finger design target; 5-8 N measured static fingertip force. Whole system 759 g, glove 383 g. — [PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/)
- **Bioservo Carbonhand (commercial):** glove, transmission cables and a power-and-control unit; total about 700 g per a 2020 report. It mimics the user's grip and adds force. — [Exoskeleton Report](https://exoskeletonreport.com/product/carbonhand/). Grip-force and battery figures are in the user manual (p. 30), which returned 403.

### Inferences
- Benchmark: a fingertip addition of **5-7.5 N per finger** (the project target of 20-30 N over four fingers) matches or exceeds most published soft tendon gloves (6-16 N). It is achievable but not conservative.
- The **10x tension multiplier is plausible for lateral or low-moment-arm routing but pessimistic for palmar routing.** The Haptics 2023 glove's 37% grasp/motor ratio means motor force was about 2.7x total grasp force *including* all friction, though with a different routing and force definition. My rough biomechanics (not sourced): moment arm r_t at the joints vs. a 40-90 mm lever to the contact point gives F_tip/T ≈ r_t/L, about 1/4 to 1/10 for r_t of 8-10 mm and 1/10 to 1/20 for r_t of 3-5 mm (lateral routing). Measuring tendon tension vs. fingertip force on the real glove early is the single highest-value test, because it scales every motor and battery number below.
- One motor per finger buys independent finger control and redundancy at the cost of four motors' mass, current and wiring. The literature favors one stronger motor plus a differential or whiffletree for grasping-only assist. That is a viable fallback if four N20s fall short (see Section 3).

### Gaps
- **Closing time:** none of the retrieved sources reported closing time or speed.
- RoboGlove (NASA/GM) actuator specs were not retrieved; patents for its "grasp assist system" surfaced but were not read.
- Motor model and ratio for Graspy Glove, Exo-Glove Poly II and Bioservo were not retrieved.

---

## 3. N20 micro metal gearmotors: specs, gearbox limits, and sizing for 60-100 N tension and 20 mm travel in 0.5-1 s

### Takeaway
At a 3 mm spool radius, the Pololu micro-metal-gearmotor gearbox caps tendon tension at **about 65 N (most ratios) or about 82 N (380:1 and 1000:1)**. These are *instantaneous* limits, below the 75-113 N spool-side tension implied by the 10x and x1.5 assumptions. Best fit on 2S: **6 V HPCB 380:1** (steel plates, 2.5 kg·cm limit), or 250:1-298:1 if speed matters more. Run them with PWM or current limiting at about 0.9-1.0 A per motor, and use two-phase control: fast free closing, then a short high-force squeeze. The 12 V HPCB versions are too slow at 7.4 V. Reaching ~100 N continuous at 3 mm takes a 12-16 mm planetary drive (e.g., the Faulhaber 12/4 class); 10 mm planetary heads are no stronger.

### Cited Findings
Pololu micro metal gearmotors, all from [Pololu micro metal gearmotor category page](https://www.pololu.com/category/60/micro-metal-gearmotors) **[MFR]**:
- Gearbox cross-section 10 x 12 mm; 9 mm long, 3 mm D-shaft. The 1000:1 gearbox is 3.5 mm longer. Gear plates are brass except on 380:1, which uses steel "for durability under radial loads."
- **Recommended instantaneous torque limit: 2 kg·cm (0.196 N·m) for most ratios; 2.5 kg·cm (0.245 N·m) for 380:1 and 1000:1.** Pololu "strongly advises" keeping loads well under these limits.
- "Stalling or overloading gearmotors can greatly decrease their lifetimes and even result in immediate damage," including fast thermal damage to windings and brushes, especially in HP and HPCB versions. General advice: run brushed motors continuously at "25% or less of the stall current."
- Encoder option: 12 CPR quadrature on an extended motor shaft (back or side connector). An extended 1 mm rear shaft is available for custom encoders.
- Running above nominal voltage is possible but "may shorten motor life."
- The category page lists no mass for any version (see Gaps).

| Version (nominal V) | Ratio | No-load speed | Stall torque | Stall current |
|---|---|---|---|---|
| HPCB 6V | 150:1 | 220 rpm | 2.0 kg·cm | 1.5 A |
| HPCB 6V | 210:1 | 160 rpm | 2.8 kg·cm | 1.5 A |
| HPCB 6V | 250:1 | 130 rpm | 3.2 kg·cm | 1.5 A |
| HPCB 6V | 298:1 | 110 rpm | 3.4 kg·cm | 1.5 A |
| HPCB 6V | 380:1 | 85 rpm | 5.0 kg·cm | 1.5 A |
| HPCB 6V | 1000:1 | 33 rpm | 11 kg·cm | 1.5 A |
| HPCB 12V | 298:1 | 110 rpm | 3.3 kg·cm | 0.75 A |
| HPCB 12V | 380:1 | 85 rpm | 5.0 kg·cm | 0.75 A |
| HPCB 12V | 1000:1 | 35 rpm | 10 kg·cm | 0.75 A |
| HP 6V | 298:1 | 100 rpm | 4.0 kg·cm | 1.6 A |
| HP 6V | 380:1 | 84 rpm | 5.5 kg·cm | 1.6 A |
| MP 6V | 380:1 | 57 rpm | 3.6 kg·cm | 0.67 A |

(Maximum output power listed is about 1.0-1.3 W for 6 V HP and HPCB, and 0.45-0.55 W for MP.)

Alternatives:
- **maxon GPX 10, 256:1 (4-stage):** 0.15 N·m maximum continuous, 0.2 N·m intermittent, 8 g gearhead **[MFR]**. — [maxon GPX10 256:1 product page](https://www.maxongroup.net.au/maxon/view/product/gear/planetary/GPX/GPX10/GPX10A4ST0256)
- **Faulhaber 10/1 planetary:** 10 mm diameter, ratios 4-4096, continuous torque from 5 mN·m (1 stage) to 100 mN·m (4+ stages); 4:1 version 6 g **[MFR]**. — [Faulhaber Series 10/1 datasheet](https://www.faulhaber.com/fileadmin/Import/Media/EN_10-1_FMM.pdf)
- **Faulhaber 1024 SR (10 mm DC motor):** 1.5 mN·m continuous at 7500 rpm; up to 300 mN·m with the 12/4 planetary gearhead **[MFR, press release]**. — [Medical Device Network / MICROMO press release](https://www.medicaldevice-network.com/contractors/motors-and-motion-control/micromo/pressreleases/pressfaulhaber-1024-sr-series/)
- **Actuonix L12 micro linear actuator:** generic datasheet gives 42 N maximum force and 13 mm/s no-load for 100:1, and 80 N and 6.5 mm/s for 210:1 (peak power points 31 N at 7 mm/s and 62 N at 3.2 mm/s). One 210:1 6 V listing shows 45 N at 2.5 mm/s peak power, 450 mA stall, 117 x 17 x 14.5 mm, 39 g; a 12 V 30 mm listing shows 34 g **[MFR/retailer; listings disagree]**. — [Actuonix L12 datasheet (chipdip mirror)](https://static.chipdip.ru/lib/429/DOC039429161.pdf); [RobotShop L12 6V 50mm 210:1](https://www.robotshop.com/en/actuonix-l12-6v-50mm-2101-plc-rc-miniature-linear-actuator.html)
- Xu et al. (T-RO 2023) used 380:1 and 1000:1 micro gearmotors in a wearable glove and reached 5-8 N per fingertip; they did not name the motor model. — [PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/)

### Inferences
**Requirement [CALC]:** +20-30 N over 4 fingers is 5-7.5 N per finger. At 10x that is 50-75 N of finger-side tension, and at x1.5 friction **75-113 N at the spool** (80-120 N at x1.6; 100-150 N at x2.0). At r = 3 mm, 75 N needs 0.225 N·m (2.3 kg·cm) and 113 N needs 0.34 N·m (3.5 kg·cm).

**Gearbox ceiling [CALC]:** tension at Pololu's instantaneous limit = limit torque / r:

| Spool radius | 2.0 kg·cm limit (most ratios) | 2.5 kg·cm limit (380:1, 1000:1) |
|---|---|---|
| 3.0 mm | 65 N | 82 N |
| 2.5 mm | 78 N | 98 N |
| 2.0 mm | 98 N | 123 N |

So with 10x and x1.5, a 3 mm N20 spool supports at most about 82/1.5/10 ≈ **5.5 N added per finger (~22 N total), right at the instantaneous limit with no margin.** To reach 30 N total you need lower tension per newton of grip (better routing, i.e., a larger tendon moment arm), a smaller spool, or a bigger gearhead.

**Speed [CALC]:** 20 mm of travel at r = 3 mm is 1.06 output revolutions. That needs an average of 127 rpm for 0.5 s or 64 rpm for 1 s. At r = 2.5 mm it is 1.27 rev (153 or 76 rpm); at r = 2 mm, 1.59 rev (191 or 95 rpm).

**Performance on 2S [CALC]:** assumes linear scaling of speed and stall torque with voltage, r = 3 mm, 7.4 V nominal (8.4 V full charge is about 14% higher still):

| Motor at 7.4 V | No-load | Stall torque (→ tension) | Stall I | Speed at gearbox limit | I at limit | 20 mm, free | 20 mm, at limit | Tension at 25% stall I |
|---|---|---|---|---|---|---|---|---|
| HPCB 6V 210:1 | 197 rpm | 3.45 kg·cm (113 N) | 1.85 A | 83 rpm @65 N | 1.15 A | 0.32 s | 0.77 s | 28 N |
| HPCB 6V 250:1 | 160 rpm | 3.95 kg·cm (129 N) | 1.85 A | 79 rpm @65 N | 1.03 A | 0.40 s | 0.80 s | 32 N |
| HPCB 6V 298:1 | 136 rpm | 4.19 kg·cm (137 N) | 1.85 A | 71 rpm @65 N | 0.98 A | 0.47 s | 0.90 s | 34 N |
| **HPCB 6V 380:1** | 105 rpm | 6.17 kg·cm (202 N) | 1.85 A | 62 rpm @82 N | 0.86 A | 0.61 s | 1.02 s | 50 N |
| HPCB 6V 1000:1 | 41 rpm | 13.6 kg·cm (443 N) | 1.85 A | 33 rpm @82 N | 0.49 A | 1.56 s | 1.92 s | 111 N |
| HPCB 12V 380:1 | 52 rpm | 3.08 kg·cm (101 N) | 0.46 A | 10 rpm @82 N | 0.38 A | 1.21 s | 6.4 s | 25 N |
| HPCB 12V 1000:1 | 22 rpm | 6.17 kg·cm (202 N) | 0.46 A | 13 rpm @82 N | 0.22 A | 2.95 s | 5.0 s | 50 N |

- **The 6 V HPCB motors stall well above the gearbox limit on 2S** (e.g., 380:1 stalls at about 6.2 kg·cm against a 2.5 kg·cm limit). Without a current limit they *will* strip gears at stall. Setting each driver's current limit near the "I at limit" column (~0.85-1.0 A) makes the current limit double as a torque (gearbox) limit and a battery-current limit.
- The **12 V HPCB versions are a poor fit for 2S:** at 7.4 V they run at about 62% speed and torque, so 380:1 is too slow (≥1.2 s free closing).
- **Recommended N20 configuration:** 6 V HPCB 380:1 (steel plates, higher 2.5 kg·cm limit) with r ≈ 2.5-3 mm, current-limited and PWM-capped near a 6 V equivalent to protect brushes. Free closing takes about 0.6-0.75 s, then a squeeze to 82-98 N. If speed matters more, use 298:1 or 250:1 at r = 3 mm (0.4-0.5 s free, 65 N cap). Control should be two-phase: high-speed, low-current closing until contact (detected by encoder speed drop or current rise), then a force phase that needs only a few mm of travel.
- **Power check [CALC]:** 82 N over 20 mm in 0.5 s is 3.3 W per motor. N20 maximum output is about 1-1.3 W at 6 V (≈1.5-2 W at 7.4 V), so full force over full travel is impossible. Full force is only needed over the last few mm (tissue and object compliance plus tendon stretch), which is why two-phase control works.
- **Holding [CALC]:** at Pololu's ≤25%-of-stall continuous guidance (≈0.46 A at 7.4 V), 380:1 holds about 50 N and 298:1 about 34 N at r = 3 mm, while turning about 3.4-4.4 W per motor into winding heat (stalled, so no mechanical output). Dynamic grip should last seconds, not minutes, which supports the carry-lock design. Do not use the motors as a static brake.
- **Encoder resolution [CALC]:** 12 CPR x 380 ≈ 4,560 counts per spool revolution, about 0.004 mm of tendon per count at r = 3 mm. That is ample for position control, but it measures spool position, not fingertip force.
- **Spool radius tradeoff:** a smaller r raises available tension but sharpens the bend on the Dyneema. D/d at r = 2 mm with a 0.6 mm tendon is about 6.7, which lowers braid strength and life (Section 4). Do not go below r ≈ 2.5 mm without testing. Keep the 20 mm stroke in one layer (≈1-1.3 turns) so the effective radius does not grow as tendon stacks.
- **Alternatives ranked for this pack:**
  1. **10 mm precision planetary (maxon GPX10 or Faulhaber 10/1):** 0.1-0.15 N·m *continuous* (33-50 N at 3 mm), 0.2 N·m intermittent for maxon. These are not stronger than the N20's instantaneous rating but are rated for continuous duty with better efficiency and life, at far higher cost.
  2. **12-16 mm planetary class (e.g., Faulhaber 1024 SR + 12/4, up to 0.3 N·m ≈ 100 N at 3 mm, [MFR]):** the class that actually meets 75-113 N at r = 3 mm. Four will not fit a 4.6 x 5 x 1.5 cm pack; one or two plus a differential might.
  3. **One larger motor plus differential or whiffletree** (as in HERO, Gerez et al., Alicea et al.): fewer, stronger actuators; loses independent finger control.
  4. **Actuonix L12:** 80 N max at 210:1 but 6.5 mm/s no-load, so 20 mm takes ≥3 s. Too slow; the 100:1 version (42 N, ≥1.5 s) is also marginal.
  5. Coreless or brushless micro drives (Maxon DCX/EC, Faulhaber SR) improve efficiency and life, but the gearhead torque rating stays the binding constraint at this size.

### Gaps
- **Mass:** the Pololu category page lists none. Individual product pages (not fetched) are commonly quoted at about 9.5 g (10.5 g for 1000:1); unverified here.
- No Pololu *continuous* gearbox torque or lifetime-vs-load data. Only the instantaneous limit and the 25%-of-stall-current guidance are published.
- Real stall current at 7.4-8.4 V includes brush and contact effects; the linear scaling above is first-order only.
- DCX 10 motor mass and 1024 SR + 10/1 combined continuous torque were not found.

---

## 4. Tendon materials: Dyneema/UHMWPE vs Spectra vs Kevlar vs steel at 0.5-0.8 mm

### Takeaway
8-strand HMPE (Dyneema/Spectra) fishing braid at about 0.5 mm is rated at roughly 40-56 kg (≈390-550 N) **[MFR]**. That margin shrinks fast: knots cut HMPE to about 40-50% of rated strength, and catalog ratings vary by about 20%. Creep is the material's real weakness for a zero-power carry lock. It is load- and temperature-dependent and much worse in common grades (SK75 class) than in creep-optimized grades (SK78, DM20). Use 0.6-0.8 mm, terminate with splices, crimps or capstan wraps rather than knots, and design the lock to be re-tensioned.

### Cited Findings
- **Braid strength at diameter [MFR]:** Beyond Braid 8X rates 0.48 mm at 80 lb, 0.5 mm at 90 lb (~41 kg) and 0.55 mm at 100 lb — [Beyond Braid listing](https://flip.shop/beyond-braid-8x-strand-braid-20lb-white). Daiwa J-Braid Grand X8 rates 0.42 mm at 46.8 kg and 0.51 mm at 55.8 kg — [Daiwa J-Braid Grand](https://www.daiwa.com/scandinavia/product/euv4gla). Retailers list Shimano Kairiki 8 at 0.42 mm as both 46.7 kg and 56.0 kg, about a 20% disagreement — [search summary of retailer listings; e.g., Go Outdoors Kairiki listing](https://www.gooutdoors.co.uk/products/shimano-kairiki-pe-braid-0-20mm-17kg-mantis-green-150m-black-426019).
- **Knot strength:** a knot in HMPE holds only about 40-50% of line strength, vs. 90-100% for a splice. Knots in HMPE also slip. — [US Sailing, Dyneema/Spectra lifeline guidance (2014)](https://www.ussailing.org/wp-content/uploads/2018/01/Dyneema-Spectra-Lifeline-Revision-Jan-2014.pdf)
- **Creep, rope-industry data:** at 20% of rated breaking strength, an SK75 line creeps about 0.1% per month (retire after ~8 years); SK78 creeps at about one-third that rate. Creep rises with load, temperature and time. — [Samson Rope, "Understanding Creep" (2012)](https://www.samsonrope.com/docs/default-source/technical-bulletins/tb_understanding-creep_mar2012_web.pdf)
- DSM says HMPE elongates irreversibly under static load and that high load or temperature speeds this up. At equal load (200 kN) and 20 C, SK78 is estimated at 8 years of creep life vs. under 3 years for other HMPE. — [DSM Dyneema SK78 mooring whitepaper](https://www.dsm.com/content/dam/dsm/dyneema/en_gb/documents/whitepaper-sk78-selecting-the-right-fiber-for-mooring-lines.pdf) **[MFR]**
- Sources disagree on SK99 creep: one says SK99 keeps SK78's creep behavior ([Sailing Scuttlebutt](https://www.sailingscuttlebutt.com/2014/11/06/much-know-rope/)); another says SK99 creeps somewhat less than SK78 ([Upffront](https://www.upffront.com/blog/guides-4/dyneema-sk78-vs-dyneema-sk99-a-technical-comparison-for-sailing-ropes-360)); Marlow says its SK99 rope creeps less than its SK75 rope but more than SK78 or DM20 products ([Marlow D12 Max 99 datasheet](https://shop.marlowropes.com/content/files/d12%20max%2099%20.pdf)).
- A DSM creep-optimized-fiber patent reports a minimum creep rate of 1.3 x 10^-6 %/s for DM20 yarn at 900 MPa and 30 C. — [US patent, creep-optimized UHMWPE fiber](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9534066) [SECONDARY: the value came via a search summary, and its mapping to this exact patent number is not verified]
  - [CALC] That is about 0.0047 %/h, or ≈0.11 %/day, for the *creep-optimized* grade at high stress near skin temperature.
- **Temperature:** UHMWPE melts at about 130-136 C; DSM advises against long-term use above about 80-100 C. — [Wikipedia, UHMWPE](https://en.wikipedia.org/wiki/Ultra-high-molecular-weight_polyethylene)
- **What gloves use:** Alicea et al. used 0.5 mm braided Dyneema in PTFE tubing ([PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)). DOGlove used 0.6 mm braided stainless wire ([arXiv 2502.07730](https://arxiv.org/pdf/2502.07730)). A Bowden robotic hand used 0.75 mm nylon-coated stainless in 1 mm ID PTFE ([arXiv 2512.24657](https://arxiv.org/pdf/2512.24657)).

### Inferences
- [CALC] Safety factor with a 0.5 mm braid (~400 N rated): knotted ≈160-200 N, so against a 113 N peak tendon load the factor is only about 1.4-1.8. A 0.6-0.8 mm braid (rated higher, but check the specific product) with spliced, crimped or capstan-wrap terminations gives more room. Bending over a 2-3 mm spool radius and fabric guides lowers strength further (not quantified here).
- Capstan wraps on the spool (2-3 turns before the anchor) cut the load at the anchor knot by e^(mu*theta) (friction value for PE on the spool material not sourced). This is a cheap way to keep knot strength loss from governing.
- **Carry lock and creep:** at a stress near 900 MPa and 30-35 C, even DM20 creeps on the order of 0.1%/day ([CALC] from the patent figure), and generic fishing braid (often SK71/SK75 class, not verified per product) creeps faster. Over a ~300-400 mm tendon, a 0.1-1% change is 0.3-4 mm. That is negligible within one carry but matters over days or weeks of stored tension: tendons will lengthen permanently and need re-zeroing. Release tension when idle and auto-recalibrate spool zero from the encoder.
- [CALC] Rough fiber stress: 100 N on a 0.6 mm braid with about 0.15 mm² of fiber (assumed packing) is ≈670 MPa, the same order as the patent test stress. Carry-lock loads may therefore sit in the regime where creep is noticeable.
- Material comparison (general knowledge, not sourced in this pass, so verify): steel cable has negligible creep and is abrasion-tough but is stiffer in bending, wears PTFE liners and can fatigue on tiny spools. Kevlar (aramid) has low creep but poor abrasion, UV and flex-fatigue resistance. HMPE has the best strength-to-weight and low friction against PTFE but creeps. For this application HMPE remains the right default, with creep managed by design.

### Gaps
- No primary data found for HMPE **knot strength by specific knot** at fishing-line diameters, for **abrasion of Dyneema against PTFE liners**, or for **elastic stretch** of 0.5-0.8 mm braid under 50-100 N.
- No sourced creep-rate numbers for fishing braid (fiber grade unknown) at 20-40% of breaking strength and 30-35 C.
- No sourced Kevlar or steel data at 0.5-0.8 mm in this pass.
- Fishing-line diameters and ratings are manufacturer claims and vary by retailer. Tensile-test the actual spool lot.

---

## 5. Battery: power draw, daily energy, runtime, LiPo safety

### Takeaway
Published powered gloves draw about 1.7 W idle and up to about 4.7 W during active grasping. Runtime claims range from about 1 h to several hours on packs of 3-16 Wh. A 2S 350 mAh LiPo holds only about 2.6 Wh (≈2.0-2.2 Wh usable), about 25-35 minutes of continuous "active" use at published draw levels. It is enough for a day only if motors run in short bursts, holding goes through the zero-power carry lock, and the electronics sleep at milliwatt level. Peak current must be limited: four 6 V HPCB motors stalled on 2S would draw about 7.4 A (≈21C).

### Cited Findings
- **Xu et al., T-RO 2023 glove:** 4.7 W during active grasping, 1.7 W idle. Battery of three Li-ion cells in series (3.7 V, 1050 mAh each; 11.1 V, ~11.7 Wh). Runtime up to 2.5 h continuous active, 6.7 h idle. Whole system 759 g. — [PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/)
- A four-servo osteoarthritis glove estimated about **2.1 W** under typical loads, from component current draw (an estimate, not a measurement). — [Actuators 2026, doi 10.3390/act15010042](https://doi.org/10.3390/act15010042) (search summary)
- Flexo-glove: 330 g including battery; about 4 h of grasping tasks reported. — [Flexo-glove (ResearchGate)](https://www.researchgate.net/publication/328991119_Flexo-glove_A_3D_Printed_Soft_Exoskeleton_Robotic_Glove_for_Impaired_Hand_Rehabilitation_and_Assistance) (search summary)
- A motorized tendon exo-glove reported more than 6,000 grasp cycles per charge. — [SECONDARY: search summary, attributed to the adaptive exo-glove paper](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement)
- Pololu motor data relevant to battery current: 6 V HPCB stall current 1.5 A at 6 V; 12 V HPCB 0.75 A at 12 V. Continuous operation recommended at ≤25% of stall current. — [Pololu](https://www.pololu.com/category/60/micro-metal-gearmotors) **[MFR]**
- Bioservo Carbonhand ships with a separate power-and-control unit and batteries; battery life is in the user manual, which was not retrievable. — [Exoskeleton Report](https://exoskeletonreport.com/product/carbonhand/)

### Inferences
- [CALC] **Pack energy:** 2S 350 mAh is 7.4 V x 0.35 Ah ≈ 2.6 Wh, about 2.0-2.2 Wh usable at 80-85% depth.
  - At Xu et al.'s 4.7 W active level, that is ≈26-28 min of continuous active use; at their 1.7 W idle level, ≈1.2-1.3 h. Their 11.7 Wh pack is about 4.5x larger.
- [CALC] **Per-grasp energy (assumptions: 4 motors, ~0.9 A each at 7.4 V for ~0.6 s of closing and squeeze; then ~2 s of dynamic hold at ~0.5 A each):** closing ≈16 J and hold ≈30 J, so ≈45 J per grasp, giving **≈160-180 grasps per charge** with motors alone. Without the hold (lock engages immediately) the closing cost alone allows ≈450-500 grasps.
- [CALC] **Standby budget dominates a full day.** Electronics at an assumed 0.1-0.3 W (MCU, encoders, drivers, radio) for 8 h would use 0.8-2.4 Wh, which is most or all of the pack. A full day needs deep sleep (motor drivers disabled, encoders unpowered) at ≤10-20 mW between grasps, or a larger pack (a 2S 600-1000 mAh pack gives 4.4-7.4 Wh). Encoders must be powered whenever the motor might move; if position must survive sleep, re-home on wake.
- [CALC] **Peak current:** four HPCB 6 V motors stalled at 7.4 V draw ≈4 x 1.85 = 7.4 A (≈21C for 350 mAh; ≈24C at 8.4 V). Per-motor current limiting at ≈0.9-1.0 A (which also protects the gearbox, Section 3) caps the total at ≈3.6-4 A (≈10-11C). That stays within a typical small pack's continuous rating and reduces voltage sag and MCU brown-outs. Staggering the four motors' start-up further cuts inrush.
- **LiPo safety for a forearm-worn pack** (general engineering practice, not sourced in this pass):
  - Use a pack with a protection circuit (overcharge, overdischarge, overcurrent and short-circuit), plus balance charging for 2S.
  - Add an NTC thermistor near the cells and a fuse or PTC in series.
  - Enclose the pack rigidly to prevent puncture or bending against the forearm.
  - Keep it away from motor heat.
  - Do not charge while worn.
  - Add an undervoltage cutoff (≈3.3-3.5 V per cell under load).
  - Consider a 2S Li-ion pouch or 18350/14500 cells if puffing or crush risk is a concern.

### Gaps
- No primary source found for **LiPo safety standards or guidance specific to wearables** (e.g., IEC 62133 or UL 2054 requirements for body-worn packs). This needs a dedicated search.
- No published **per-grasp energy or daily-use duty cycle** for tendon gloves in daily-living use, and no closing-time-vs-power data.
- Bioservo Carbonhand and Ironhand battery capacity and runtime were not retrieved (manual returned 403).
- The 2S 350 mAh C-rating is product-specific; check the chosen pack's continuous and burst ratings.
