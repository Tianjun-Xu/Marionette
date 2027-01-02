# Actuation

Sizing of the motors, Bowden sheaths, tendons and battery for a tendon-driven grip-augmentation glove. Literature notes, collected on 21 December 2026.

> [!NOTE]
> These notes are older than the current design. The glove now uses four 6 V 380:1 low-power (LP) gearmotors instead of the HPCB version discussed here, a 2S 450 mAh battery, and greased 0.6 mm braided tendons in PTFE-lined spring housings. See [Design Decisions](../design-decisions.md).

Labels: **[MFR]** marks a manufacturer or retailer claim that is not independently verified. **[SECONDARY]** marks a number from a citing source or search summary, not from the primary paper's text.

## Contents

- [Assumptions Checked](#assumptions-checked)
- [Bowden Friction](#bowden-friction)
- [Actuators in Existing Gloves](#actuators-in-existing-gloves)
- [Micro Gearmotors](#micro-gearmotors)
- [Tendon Materials](#tendon-materials)
- [Battery and Runtime](#battery-and-runtime)
- [References](#references)

## TL;DR

- **The x1.5 friction budget is optimistic at high bend.** At 270 deg, µ = 0.10 already gives x1.6. Plan for about x1.6 nominal and x2.0 worst case.
- **Most soft tendon gloves share one actuator across several fingers.** They deliver roughly 6–16 N fingertip or pinch force.
- **The N20 gearbox limits tendon tension.** At a 3 mm spool radius the instantaneous cap is about 65 N (most ratios) or about 82 N (380:1 and 1000:1).
- **6 V HPCB 380:1 is the best N20 fit on 2S.** Current-limit each motor to about 0.9–1.0 A and close in two phases.
- **HMPE braid strength margin shrinks fast.** A 0.5 mm braid is rated at roughly 40–56 kg [MFR], but knots cut it to about 40–50%.
- **Creep is the weak point for a zero-power carry lock.** Use 0.6–0.8 mm tendon and design the lock to be re-tensioned.
- **A 2S 350 mAh pack is small.** It holds about 2.6 Wh, or about 25–35 minutes of continuous active use.

## Assumptions Checked

| Item | Assumption |
|---|---|
| Actuators | Four N20 micro gearmotors with encoders, one per finger |
| Spool radius | ~3 mm |
| Tendon | 0.5–0.8 mm Dyneema |
| Sheath | Short PTFE-lined Bowden sheaths over the wrist |
| Added grip | +20–30 N across four fingers |
| Tendon tension | ~10x added fingertip force |
| Sheath friction budget | x1.5 for ~180–270 deg total bend |
| Battery | 2S ~350 mAh LiPo |
| Static loads | Zero-power carry lock |

## Bowden Friction

Question checked: whether x1.5 is a reasonable budget for ~180–270 deg total bend.

- **x1.5 holds only for clean, low-friction PTFE at the low end of the bend range.** It implies an effective friction coefficient of µ <= 0.13 at 180 deg, or µ <= 0.086 at 270 deg.
- **Published coefficients run from about 0.04 to 0.2.** One measured value is about 0.10.
- **Treat the capstan model as approximate.** One thesis found that real Bowden cables do not follow it.

### Measured and Reported Friction

| Finding | Caveat | Source |
|---|---|---|
| Bowden efficiency (output/input tension) falls from 1 to about 0.53 as total sheath bend goes from 0 to 2π (360 deg). µ came from input and output tension with the sheath held at 2π. | The excerpt does not name the sheath material. Search snippet; full text was unreachable. | [CMU-hosted PDF](http://www.cs.cmu.edu/~cga/c/0273.pdf) |
| Exoskeleton coefficients used or measured: 0.055 (knee), 0.126 (elbow, same cable), 0.04 (from earlier Bowden studies). One source says even PTFE sheaths leave µ at roughly 0.04–0.2, depending on conditions. | [SECONDARY] Search summaries. Not verified: which number comes from which paper. | [Elbow-sideWINDER](https://pmc.ncbi.nlm.nih.gov/articles/PMC10369055/), [wrist mechanism](https://arxiv.org/pdf/2604.20893), [reflected motor inertia](https://pmc.ncbi.nlm.nih.gov/articles/PMC7546429/) |
| Lightweight, low-force Bowden cables do **not** follow the capstan equation. Efficiency still falls as wrap angle grows (a 360 deg configuration was tested). | Search summary. Numeric efficiencies were not readable (HTTP 403). | [UMN thesis](https://conservancy.umn.edu/handle/11299/243040) |
| Low-friction pairings are recommended (PTFE-coated steel cable in a PTFE liner). Friction changes with the accumulated bend angle of the sheath. | Search summary. Schiele et al. | [ResearchGate](https://www.researchgate.net/publication/224685346_Bowden_Cable_Actuator_for_Force-Feedback_Exoskeletons) |
| A patent says efficiency can drop as low as 25% for large-angle bends. | No test conditions given. | [US 10655670](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10655670) |

### Comparable Builds

- **Alicea et al., 2021 (close to this design):** 0.5 mm braided Dyneema in 1.5 mm ID PTFE tubing inside 4 mm OD helical Bowden sheaths (Asahi). ([PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/))
  - The authors call friction "nontrivial". It grows with load (tested up to 50 N).
  - Backlash appeared as a near-constant position error, with a dead zone at the start of loading and during unloading.
  - Tendon and Bowden coil both showed stiffness hysteresis, larger in the coil. Numeric values appear only in figures.
- **Lightweight Bowden robotic hand:** 0.75 mm nylon-coated stainless wire in PTFE tube (1 mm ID / 2 mm OD). Tight curvature raises friction losses, so the authors recommend large bend radii. No efficiency numbers in the excerpt. ([arXiv 2512.24657](https://arxiv.org/pdf/2512.24657))

### Hysteresis and Compensation

- **Cause:** nonlinear friction between inner cable and sheath is described as a major source of hysteresis and phase delay in Bowden-driven exoskeletons. ([PMC9611146](https://pmc.ncbi.nlm.nih.gov/articles/PMC9611146/))
- **Endoscopic robots:** Do et al. also model tendon-sheath friction and backlash hysteresis. ([arXiv 1702.02063](https://arxiv.org/pdf/1702.02063))
- **Published compensation methods.** [SECONDARY] These citations come from the related-work list of [PRTL](https://arxiv.org/pdf/2605.16870) or from search summaries.
  - Normalized Bouc-Wen backlash-hysteresis models (used on a Bowden soft exosuit).
  - A Preisach-based recurrent neural network for configuration-specific hysteresis (Kim et al., IEEE RA-L 2022).
  - Vibration-assisted hysteresis reduction (Park et al., IROS 2025).
  - A proxy return tendon loop for configuration-dependent compensation (2026).
  - A BOA sensor embedded in the Bowden system measures sheath bend angle to compensate friction (Jeong & Cho, IEEE TIE 2019).
- **Loop routing:** a separate feedforward compensation method. ([CMU PDF](http://www.cs.cmu.edu/~cga/c/0273.pdf))

### Spool Slack

A tendon on a spool must stay under tension or it can derail. SNU's slack-enabling mechanism (used on Exo-Glove) keeps the motor-side tendon tensioned while the glove-side tendon goes slack. ([SNU Biorobotics lab paper](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf))

### Estimates

*Own calculations, not measurements.*

The CMU efficiency of 0.53 at 2π gives µ = -ln(0.53)/(2π) ≈ 0.10.

Capstan factor T_motor/T_finger = e^(µθ):

| µ | 90 deg | 180 deg | 270 deg | 360 deg |
|---|---|---|---|---|
| 0.05 | 1.08 | 1.17 | 1.27 | 1.37 |
| 0.08 | 1.13 | 1.29 | 1.46 | 1.65 |
| 0.10 (≈ CMU measured) | 1.17 | 1.37 | 1.60 | 1.87 |
| 0.13 | 1.23 | 1.50 | 1.85 | 2.26 |
| 0.15 | 1.27 | 1.60 | 2.03 | 2.57 |
| 0.20 | 1.37 | 1.87 | 2.57 | 3.51 |

- **Budget:** x1.5 is reasonable at about 180 deg with clean PTFE and Dyneema. At 270 deg, budget **x1.6 nominal and x2.0 worst case** (tight radii, sweat or grit, high load, aged liner).
- **Total bend:** include every place the tendon slides: wrist sheath bends, the turn into the spool, and especially glove-side guides over the knuckles and fingers. In soft gloves those guides often add more friction than the sheath itself (see the 37% overall efficiency under [Actuators in Existing Gloves](#actuators-in-existing-gloves)).
- **Carry lock:** when the hand loads the tendon and the lock holds at the motor end, sheath friction resists tendon movement toward the hand. The lock sees roughly finger tension / e^(µθ), not more. Friction helps holding and hurts driving.
- **Position control:** when the motor pays out tendon, finger-side tension lags. This produces the dead zone and hysteresis that Alicea et al. observed. Encoder position control at the motor will not equal fingertip force control without a force sensor or a hysteresis model.
- **Sheath type (reasoning, not measured):** plain PTFE tube compresses and shortens under load, causing lost motion and hysteresis. A coil-wound, compression-resistant housing with a PTFE liner (the Alicea build, or bicycle *brake* housing) keeps length better. Bicycle *shift* housing (longitudinal strands) is compressionless but stiff to bend.
- **Bend radius:** keep it large, at least ~20–30 mm if possible, given the guidance above. This radius is engineering judgment, not a sourced figure.
- **Preload:** in the ideal capstan model friction is proportional to tension, so efficiency does not depend on load. Real data (Alicea; UMN thesis) deviate, with a dead zone at low load. A small standing preload (a few N) removes slack and dead zone at the cost of constant friction and spool torque.

### Open Questions

- Not found: a paper that directly measures efficiency vs. bend angle for Dyneema in PTFE-lined sheaths at glove-scale loads (10–100 N).
- Best follow-ups, not retrieved (connection refused, 403, binary PDF): the CMU, UMN and ETH texts (Hofmann, "Bowden cable based remote actuation system for wearables") and "Sensorless model-based tension control for a cable-driven exosuit" (arXiv 2406.18412).
- Not found: quantitative data on **speed** dependence (viscous or Stribeck effects) for PTFE-Dyneema pairs.
- A search snippet reported that tension-control error fell from 5.21 N to 0.50 N over 0–400 deg sheath bend with bend-angle compensation. The attribution is unclear (possibly Jeong & Cho 2019), so it is not treated as fact.
- Not found: a Harvard soft-exosuit Bowden efficiency number.

## Actuators in Existing Gloves

- **One actuator for several fingers is the norm.** Most published soft tendon gloves use underactuation, differentials or synergies: HERO, Gerez et al.'s four-output differential, Alicea et al. (one Maxon EC-i 40 for three tendons) and the Exo-Glove / Exo-Glove Poly family. They deliver roughly 6–16 N fingertip or pinch force.
- **Per-finger actuation is less common.** Where reported (e.g., Xu et al.), it uses 380:1 and 1000:1 micro gearmotors and reaches only 5–8 N per fingertip.
- **Losses can be large.** Overall tendon-to-grasp efficiency in soft gloves can be as low as 37%.
- **Closing-time data is almost absent.**

| Device | Actuation | Reported performance | Source |
|---|---|---|---|
| Alicea et al. 2021, synergy glove | One Maxon EC-i 40 brushless motor drives all three tendons. 0.5 mm braided Dyneema in PTFE-lined helical sheaths. Actuation unit under 1 kg. | Fingertip force rises linearly with motor current. Flexor (FDS) EMG fell 22.8% on average, with less benefit above 15 N. | [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |
| HERO glove (Yurkewich et al., 2019) | One non-backdrivable motor for all five digits, mounted on the hand. | Alicea et al. note it "adds significant bulk and mass to the hand." | [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |
| Gerez et al., EMBC 2019 (New Dexterity) | One motor drives a four-output differential. | Calculated maximum about 135 N per tendon; measured tendon tension 39 N (search summary). | [Paper](https://doi.org/10.1109/EMBC.2019.8856517) |
| Adaptive tendon-driven exo-gloves (same group) | Motorized and body-powered versions. | Maximum power-grasp force 16.4 N motorized, 13.9 N body-powered (search summary). | [Academia.edu](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement) |
| Graspy Glove (Popov, Gaponov & Ryu, IEEE/ASME TMECH 2017) | Cable-driven soft exoskeleton with DC motors. Motor count and model not retrieved. | Measured maximum pinch force 16 N. The authors call its power-to-weight ratio one of the highest among portable hand-assist devices. | [KAIST record](https://koasas.kaist.ac.kr/handle/10203/264233?mode=full) |
| Exo-Glove Poly II (Kang et al., Soft Robotics 2019) | Polymer glove, sheathed tendons, off-hand actuation unit. Same underactuation and dual-slack-enabling mechanism as Exo-Glove and Exo-Glove Poly. [SECONDARY] | No force figure given here. | [SNU Biorobotics lab PDF](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf) |
| Exo-Glove | Not stated. | 20 N pinch and 40 N grasp, as cited in a student report [SECONDARY]. | [UW-Madison BME design report](https://bmedesign.engr.wisc.edu/projects/f24/get_a_grip/file/view/30b4d18b-2bc1-45e0-8d07-52b7a16359db/Preliminary%20Report.pdf) |
| Soft hand exoskeleton, novel tendon layout (IEEE Trans. Haptics 2023) | Tendon driven. | Average grasping force was **37%** of motor output force. The authors partly blame low friction between the object and TPU parts (search summary). | [DOI 10.1109/TOH.2023.3273908](https://doi.org/10.1109/toh.2023.3273908) |
| Assistive hand for mirror therapy | Tendon driven. | At most 6.4 N fingertip force per finger, short of its 10 N target. | [Canterbury Christ Church Univ. PDF](https://pure.canterbury.ac.uk/ws/portalfiles/portal/18174357/Camery%20Ready-CC-087-Tendon%20Driven%20Assistive%20hand%20for%20Mirror%20Based%20Robotic%20Therapy.pdf) |
| Brachial plexus glove (Xu, Guo, Bravo & Ben-Tzvi, IEEE T-RO 2023) | Seven gearmotors: 380:1 in linear series-elastic actuators (leadscrew), 1000:1 in rotary SEAs, with Pololu motor drivers. Linkage-driven, not tendon-driven. | 10 N per-finger design target; 5–8 N measured static fingertip force. Whole system 759 g, glove 383 g. | [PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/) |
| Bioservo Carbonhand (commercial) | Glove, transmission cables, power-and-control unit. Mimics the wearer's grip and adds force. | Total about 700 g per a 2020 report. Grip-force and battery figures are in the manual (p. 30), which returned 403. | [Exoskeleton Report](https://exoskeletonreport.com/product/carbonhand/) |

- **Alicea comparison table:** fingertip force of about 15 N for its own glove, 6–8 N for Exo-Glove Poly II, 10 N for HERO and 15 N for the SEM glove. [SECONDARY] The extracted table was garbled, so verify against the original. ([SSSA repository PDF](https://www.iris.sssup.it/retrieve/0ed37e5e-563a-4ea8-9aab-531e458dbb5e/03_p_2021_a-soft-synergy-based-robotic-glove-for-grasping-assistance.pdf))
- **Conflicting Exo-Glove figures:** the 20 N pinch and 40 N grasp figures conflict with the 6–8 N fingertip figure. The two likely measure different things (pinch or grasp vs. per fingertip).

### Estimates

*Own calculations, not measurements.*

- **Benchmark:** a fingertip addition of **5–7.5 N per finger** (the project target of 20–30 N over four fingers) matches or exceeds most published soft tendon gloves (6–16 N). Achievable, but not conservative.
- **The 10x tension multiplier is plausible for lateral or low-moment-arm routing but pessimistic for palmar routing.** The Haptics 2023 glove's 37% grasp/motor ratio means motor force was about 2.7x total grasp force *including* all friction, with a different routing and force definition.
- **Rough biomechanics (not sourced):** with a joint moment arm r_t and a 40–90 mm lever L to the contact point, F_tip/T ≈ r_t/L. That is about 1/4 to 1/10 for r_t of 8–10 mm, and 1/10 to 1/20 for r_t of 3–5 mm (lateral routing).
- **Highest-value test:** measure tendon tension vs. fingertip force on the real glove early. It scales every motor and battery number below.
- **One motor per finger** buys independent control and redundancy at the cost of four motors' mass, current and wiring. The literature favors one stronger motor plus a differential or whiffletree for grasping-only assist. That is a viable fallback if four N20s fall short (see [Micro Gearmotors](#micro-gearmotors)).

### Open Questions

- Not found: closing time or speed in any retrieved source.
- RoboGlove (NASA/GM) actuator specs were not retrieved. Patents for its "grasp assist system" surfaced but were not read.
- Motor model and ratio for Graspy Glove, Exo-Glove Poly II and Bioservo were not retrieved.

## Micro Gearmotors

Target: 60–100 N tendon tension and 20 mm travel in 0.5–1 s.

- **The gearbox is the limit.** At a 3 mm spool radius, the Pololu micro metal gearmotor gearbox caps tension at **about 65 N (most ratios) or about 82 N (380:1 and 1000:1)**. These *instantaneous* limits are below the 75–113 N spool-side tension implied by the 10x and x1.5 assumptions.
- **Best fit on 2S:** **6 V HPCB 380:1** (steel plates, 2.5 kg·cm limit), or 250:1 to 298:1 if speed matters more.
- **Drive method:** PWM or current limit at about 0.9–1.0 A per motor, with fast free closing followed by a short high-force squeeze.
- **12 V HPCB versions are too slow at 7.4 V.**
- **~100 N continuous at 3 mm needs a 12–16 mm planetary drive** (e.g., Faulhaber 12/4 class). 10 mm planetary heads are no stronger.

### Pololu Specifications

All [MFR], from the [Pololu micro metal gearmotor category page](https://www.pololu.com/category/60/micro-metal-gearmotors).

- **Size:** gearbox cross-section 10 x 12 mm, 9 mm long, 3 mm D-shaft. The 1000:1 gearbox is 3.5 mm longer.
- **Gear plates:** brass, except 380:1, which uses steel "for durability under radial loads."
- **Recommended instantaneous torque limit:** 2 kg·cm (0.196 N·m) for most ratios; 2.5 kg·cm (0.245 N·m) for 380:1 and 1000:1. Pololu "strongly advises" keeping loads well under these limits.
- **Overload warning:** "Stalling or overloading gearmotors can greatly decrease their lifetimes and even result in immediate damage," including fast thermal damage to windings and brushes, especially in HP and HPCB versions.
- **Continuous use:** run brushed motors at "25% or less of the stall current."
- **Encoder option:** 12 CPR quadrature on an extended motor shaft (back or side connector). An extended 1 mm rear shaft is available for custom encoders.
- **Overvoltage:** possible but "may shorten motor life."
- **Mass:** not listed on the category page for any version.
- **Maximum output power:** about 1.0–1.3 W for 6 V HP and HPCB, 0.45–0.55 W for MP.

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

### Alternative Actuators

| Part | Rating | Size and mass | Source |
|---|---|---|---|
| maxon GPX 10, 256:1 (4-stage) | 0.15 N·m max continuous, 0.2 N·m intermittent [MFR] | 8 g gearhead | [maxon product page](https://www.maxongroup.net.au/maxon/view/product/gear/planetary/GPX/GPX10/GPX10A4ST0256) |
| Faulhaber 10/1 planetary | Ratios 4–4096; continuous torque from 5 mN·m (1 stage) to 100 mN·m (4+ stages) [MFR] | 10 mm diameter; 4:1 version 6 g | [Datasheet](https://www.faulhaber.com/fileadmin/Import/Media/EN_10-1_FMM.pdf) |
| Faulhaber 1024 SR (10 mm DC motor) | 1.5 mN·m continuous at 7500 rpm; up to 300 mN·m with the 12/4 planetary gearhead [MFR, press release] | 10 mm motor | [MICROMO press release](https://www.medicaldevice-network.com/contractors/motors-and-motion-control/micromo/pressreleases/pressfaulhaber-1024-sr-series/) |
| Actuonix L12 micro linear actuator | Generic datasheet: 42 N max and 13 mm/s no-load (100:1); 80 N and 6.5 mm/s (210:1). Peak power points 31 N at 7 mm/s and 62 N at 3.2 mm/s. [MFR/retailer; listings disagree] | See listings below | [Datasheet (chipdip mirror)](https://static.chipdip.ru/lib/429/DOC039429161.pdf), [RobotShop L12 6V 50mm 210:1](https://www.robotshop.com/en/actuonix-l12-6v-50mm-2101-plc-rc-miniature-linear-actuator.html) |

- **Actuonix L12 listings:** one 210:1 6 V listing shows 45 N at 2.5 mm/s peak power, 450 mA stall, 117 x 17 x 14.5 mm, 39 g. A 12 V 30 mm listing shows 34 g. [MFR/retailer]
- **Micro gearmotors in a wearable:** Xu et al. used 380:1 and 1000:1 units and reached 5–8 N per fingertip. The motor model is not named. ([PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/))

### Estimates

*Own calculations, not measurements.*

**Requirement.** +20–30 N over 4 fingers is 5–7.5 N per finger. At 10x that is 50–75 N of finger-side tension. At x1.5 friction it is **75–113 N at the spool** (80–120 N at x1.6; 100–150 N at x2.0). At r = 3 mm, 75 N needs 0.225 N·m (2.3 kg·cm) and 113 N needs 0.34 N·m (3.5 kg·cm).

**Gearbox ceiling.** Tension at Pololu's instantaneous limit = limit torque / r:

| Spool radius | 2.0 kg·cm limit (most ratios) | 2.5 kg·cm limit (380:1, 1000:1) |
|---|---|---|
| 3.0 mm | 65 N | 82 N |
| 2.5 mm | 78 N | 98 N |
| 2.0 mm | 98 N | 123 N |

With 10x and x1.5, a 3 mm N20 spool supports at most about 82/1.5/10 ≈ **5.5 N added per finger (~22 N total), right at the instantaneous limit with no margin**. Reaching 30 N total needs less tension per newton of grip (better routing, i.e., a larger tendon moment arm), a smaller spool or a bigger gearhead.

**Speed.** 20 mm of travel at r = 3 mm is 1.06 output revolutions: an average of 127 rpm for 0.5 s or 64 rpm for 1 s. At r = 2.5 mm it is 1.27 rev (153 or 76 rpm). At r = 2 mm it is 1.59 rev (191 or 95 rpm).

**Performance on 2S.** Assumes speed and stall torque scale linearly with voltage, r = 3 mm and 7.4 V nominal (8.4 V full charge is about 14% higher still).

| Motor at 7.4 V | No-load | Stall torque (→ tension) | Stall current | Speed at gearbox limit | Current at limit | 20 mm, free | 20 mm, at limit | Tension at 25% stall current |
|---|---|---|---|---|---|---|---|---|
| HPCB 6V 210:1 | 197 rpm | 3.45 kg·cm (113 N) | 1.85 A | 83 rpm @65 N | 1.15 A | 0.32 s | 0.77 s | 28 N |
| HPCB 6V 250:1 | 160 rpm | 3.95 kg·cm (129 N) | 1.85 A | 79 rpm @65 N | 1.03 A | 0.40 s | 0.80 s | 32 N |
| HPCB 6V 298:1 | 136 rpm | 4.19 kg·cm (137 N) | 1.85 A | 71 rpm @65 N | 0.98 A | 0.47 s | 0.90 s | 34 N |
| **HPCB 6V 380:1** | 105 rpm | 6.17 kg·cm (202 N) | 1.85 A | 62 rpm @82 N | 0.86 A | 0.61 s | 1.02 s | 50 N |
| HPCB 6V 1000:1 | 41 rpm | 13.6 kg·cm (443 N) | 1.85 A | 33 rpm @82 N | 0.49 A | 1.56 s | 1.92 s | 111 N |
| HPCB 12V 380:1 | 52 rpm | 3.08 kg·cm (101 N) | 0.46 A | 10 rpm @82 N | 0.38 A | 1.21 s | 6.4 s | 25 N |
| HPCB 12V 1000:1 | 22 rpm | 6.17 kg·cm (202 N) | 0.46 A | 13 rpm @82 N | 0.22 A | 2.95 s | 5.0 s | 50 N |

- **The 6 V HPCB motors stall well above the gearbox limit on 2S** (e.g., 380:1 stalls at about 6.2 kg·cm against a 2.5 kg·cm limit). Without a current limit they *will* strip gears at stall.
- **Current limit:** set each driver near the "Current at limit" column (~0.85–1.0 A). It then also limits gearbox torque and battery current.
- **12 V HPCB versions fit 2S poorly.** At 7.4 V they run at about 62% speed and torque, so 380:1 is too slow (≥1.2 s free closing).
- **Recommended N20 configuration:** 6 V HPCB 380:1 (steel plates, higher 2.5 kg·cm limit) with r ≈ 2.5–3 mm, current-limited and PWM-capped near a 6 V equivalent to protect brushes. Free closing takes about 0.6–0.75 s, then a squeeze to 82–98 N.
- **Faster option:** 298:1 or 250:1 at r = 3 mm (0.4–0.5 s free, 65 N cap).
- **Two-phase control:** high-speed, low-current closing until contact (detected by encoder speed drop or current rise), then a force phase that needs only a few mm of travel.
- **Power check:** 82 N over 20 mm in 0.5 s is 3.3 W per motor. N20 maximum output is about 1–1.3 W at 6 V (≈1.5–2 W at 7.4 V), so full force over full travel is impossible. Full force is only needed over the last few mm (tissue and object compliance plus tendon stretch), so two-phase control works.
- **Holding:** at the ≤25%-of-stall continuous guidance (≈0.46 A at 7.4 V), 380:1 holds about 50 N and 298:1 about 34 N at r = 3 mm. Each motor turns about 3.4–4.4 W into winding heat (stalled, so no mechanical output). Dynamic grip should last seconds, not minutes, which supports the carry-lock design. Do not use the motors as a static brake.
- **Encoder resolution:** 12 CPR x 380 ≈ 4,560 counts per spool revolution, about 0.004 mm of tendon per count at r = 3 mm. Ample for position control, but it measures spool position, not fingertip force.
- **Spool radius tradeoff:** a smaller r raises available tension but sharpens the bend on the Dyneema. D/d at r = 2 mm with a 0.6 mm tendon is about 6.7, which lowers braid strength and life (see [Tendon Materials](#tendon-materials)). Do not go below r ≈ 2.5 mm without testing. Keep the 20 mm stroke in one layer (≈1–1.3 turns) so the effective radius does not grow as tendon stacks.

**Alternatives, ranked for this pack:**

1. **10 mm precision planetary (maxon GPX10 or Faulhaber 10/1):** 0.1–0.15 N·m *continuous* (33–50 N at 3 mm), 0.2 N·m intermittent for maxon. Not stronger than the N20's instantaneous rating, but rated for continuous duty with better efficiency and life, at far higher cost.
2. **12–16 mm planetary class (e.g., Faulhaber 1024 SR + 12/4, up to 0.3 N·m ≈ 100 N at 3 mm, [MFR]):** the class that actually meets 75–113 N at r = 3 mm. Four will not fit a 4.6 x 5 x 1.5 cm pack; one or two plus a differential might.
3. **One larger motor plus differential or whiffletree** (as in HERO, Gerez et al., Alicea et al.): fewer, stronger actuators, but no independent finger control.
4. **Actuonix L12:** 80 N max at 210:1 but 6.5 mm/s no-load, so 20 mm takes ≥3 s. Too slow. The 100:1 version (42 N, ≥1.5 s) is also marginal.
5. **Coreless or brushless micro drives** (Maxon DCX/EC, Faulhaber SR): better efficiency and life, but the gearhead torque rating stays the binding constraint at this size.

### Open Questions

- Mass: individual Pololu product pages (not fetched) are commonly quoted at about 9.5 g (10.5 g for 1000:1). Unverified.
- Not found: Pololu *continuous* gearbox torque or lifetime-vs-load data. Only the instantaneous limit and the 25%-of-stall-current guidance are published.
- Real stall current at 7.4–8.4 V includes brush and contact effects. The linear scaling above is first-order only.
- Not found: DCX 10 motor mass and 1024 SR + 10/1 combined continuous torque.

## Tendon Materials

Scope: Dyneema/UHMWPE, Spectra, Kevlar and steel at 0.5–0.8 mm.

- **Strength:** 8-strand HMPE (Dyneema/Spectra) fishing braid at about 0.5 mm is rated at roughly 40–56 kg (≈390–550 N) [MFR].
- **Margin:** knots cut HMPE to about 40–50% of rated strength, and catalog ratings vary by about 20%.
- **Creep:** the real weakness for a zero-power carry lock. It depends on load and temperature, and is much worse in common grades (SK75 class) than in creep-optimized grades (SK78, DM20).
- **Recommendation:** use 0.6–0.8 mm, terminate with splices, crimps or capstan wraps instead of knots, and design the lock to be re-tensioned.

### Braid Ratings

| Braid | Diameter | Rating [MFR] | Source |
|---|---|---|---|
| Beyond Braid 8X | 0.48 mm | 80 lb | [Listing](https://flip.shop/beyond-braid-8x-strand-braid-20lb-white) |
| Beyond Braid 8X | 0.5 mm | 90 lb (~41 kg) | [Listing](https://flip.shop/beyond-braid-8x-strand-braid-20lb-white) |
| Beyond Braid 8X | 0.55 mm | 100 lb | [Listing](https://flip.shop/beyond-braid-8x-strand-braid-20lb-white) |
| Daiwa J-Braid Grand X8 | 0.42 mm | 46.8 kg | [Daiwa](https://www.daiwa.com/scandinavia/product/euv4gla) |
| Daiwa J-Braid Grand X8 | 0.51 mm | 55.8 kg | [Daiwa](https://www.daiwa.com/scandinavia/product/euv4gla) |
| Shimano Kairiki 8 | 0.42 mm | 46.7 kg and 56.0 kg (retailers disagree by about 20%) | [Go Outdoors listing](https://www.gooutdoors.co.uk/products/shimano-kairiki-pe-braid-0-20mm-17kg-mantis-green-150m-black-426019) (search summary of retailer listings) |

### Knots, Creep and Temperature

- **Knot strength:** a knot in HMPE holds only about 40–50% of line strength, vs. 90–100% for a splice. Knots in HMPE also slip. ([US Sailing lifeline guidance, 2014](https://www.ussailing.org/wp-content/uploads/2018/01/Dyneema-Spectra-Lifeline-Revision-Jan-2014.pdf))
- **Rope-industry creep data:** at 20% of rated breaking strength, an SK75 line creeps about 0.1% per month (retire after ~8 years). SK78 creeps at about one-third that rate. Creep rises with load, temperature and time. ([Samson Rope, 2012](https://www.samsonrope.com/docs/default-source/technical-bulletins/tb_understanding-creep_mar2012_web.pdf))
- **DSM data [MFR]:** HMPE elongates irreversibly under static load, faster at high load or temperature. At equal load (200 kN) and 20 C, SK78 has an estimated 8 years of creep life vs. under 3 years for other HMPE. ([DSM SK78 mooring whitepaper](https://www.dsm.com/content/dam/dsm/dyneema/en_gb/documents/whitepaper-sk78-selecting-the-right-fiber-for-mooring-lines.pdf))
- **DM20 minimum creep rate:** 1.3 x 10^-6 %/s for yarn at 900 MPa and 30 C, from a DSM creep-optimized-fiber patent. [SECONDARY] The value came from a search summary, and its mapping to this patent number is not verified. ([US patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9534066))
- **Temperature:** UHMWPE melts at about 130–136 C. DSM advises against long-term use above about 80–100 C. ([Wikipedia](https://en.wikipedia.org/wiki/Ultra-high-molecular-weight_polyethylene))

Sources disagree on SK99 creep:

| Claim | Source |
|---|---|
| SK99 keeps SK78's creep behavior. | [Sailing Scuttlebutt](https://www.sailingscuttlebutt.com/2014/11/06/much-know-rope/) |
| SK99 creeps somewhat less than SK78. | [Upffront](https://www.upffront.com/blog/guides-4/dyneema-sk78-vs-dyneema-sk99-a-technical-comparison-for-sailing-ropes-360) |
| Marlow's SK99 rope creeps less than its SK75 rope but more than SK78 or DM20 products. | [Marlow D12 Max 99 datasheet](https://shop.marlowropes.com/content/files/d12%20max%2099%20.pdf) |

### Tendons in Existing Builds

| Build | Tendon | Source |
|---|---|---|
| Alicea et al. glove | 0.5 mm braided Dyneema in PTFE tubing | [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |
| DOGlove | 0.6 mm braided stainless wire | [arXiv 2502.07730](https://arxiv.org/pdf/2502.07730) |
| Bowden robotic hand | 0.75 mm nylon-coated stainless in 1 mm ID PTFE | [arXiv 2512.24657](https://arxiv.org/pdf/2512.24657) |

### Estimates

*Own calculations, not measurements.*

- **Safety factor:** a 0.5 mm braid (~400 N rated) holds ≈160–200 N when knotted, so the factor against a 113 N peak tendon load is only about 1.4–1.8.
- **Thicker braid:** 0.6–0.8 mm (rated higher, but check the specific product) with spliced, crimped or capstan-wrap terminations gives more room. Bending over a 2–3 mm spool radius and fabric guides lowers strength further (not quantified).
- **Capstan wraps:** 2–3 turns on the spool before the anchor cut the load at the anchor knot by e^(µθ) (friction value for PE on the spool material not sourced). A cheap way to keep knot strength loss from governing.
- **DM20 creep rate:** the patent figure is about 0.0047 %/h, or ≈0.11 %/day, for the *creep-optimized* grade at high stress near skin temperature.
- **Carry lock and creep:** at a stress near 900 MPa and 30–35 C, even DM20 creeps on the order of 0.1%/day. Generic fishing braid (often SK71/SK75 class, not verified per product) creeps faster.
- **Effect on length:** over a ~300–400 mm tendon, a 0.1–1% change is 0.3–4 mm. Negligible within one carry, but it matters over days or weeks of stored tension. Tendons will lengthen permanently and need re-zeroing. Release tension when idle and auto-recalibrate spool zero from the encoder.
- **Fiber stress:** 100 N on a 0.6 mm braid with about 0.15 mm² of fiber (assumed packing) is ≈670 MPa, the same order as the patent test stress. Carry-lock loads may sit in the regime where creep is noticeable.

### Material Comparison

General knowledge, not sourced, so verify:

| Material | Strengths | Weaknesses |
|---|---|---|
| Steel cable | Negligible creep, abrasion-tough | Stiffer in bending, wears PTFE liners, can fatigue on tiny spools |
| Kevlar (aramid) | Low creep | Poor abrasion, UV and flex-fatigue resistance |
| HMPE | Best strength-to-weight, low friction against PTFE | Creeps |

HMPE remains the right default for this application, with creep managed by design.

### Open Questions

- Not found: primary data for HMPE **knot strength by specific knot** at fishing-line diameters, **abrasion of Dyneema against PTFE liners**, or **elastic stretch** of 0.5–0.8 mm braid under 50–100 N.
- Not found: sourced creep rates for fishing braid (fiber grade unknown) at 20–40% of breaking strength and 30–35 C.
- Not found: sourced Kevlar or steel data at 0.5–0.8 mm.
- Fishing-line diameters and ratings are manufacturer claims and vary by retailer. Tensile-test the actual spool lot.

## Battery and Runtime

- **Power draw:** published powered gloves draw about 1.7 W idle and up to about 4.7 W during active grasping.
- **Runtime claims:** about 1 h to several hours on packs of 3–16 Wh.
- **This pack:** a 2S 350 mAh LiPo holds only about 2.6 Wh (≈2.0–2.2 Wh usable), about 25–35 minutes of continuous "active" use at published draw levels.
- **All-day use** needs motors running in short bursts, holding through the zero-power carry lock and electronics sleeping at milliwatt level.
- **Peak current must be limited:** four 6 V HPCB motors stalled on 2S would draw about 7.4 A (≈21C).

| Device | Reported power and runtime | Source |
|---|---|---|
| Xu et al. glove, T-RO 2023 | 4.7 W active grasping, 1.7 W idle. Three Li-ion cells in series (3.7 V, 1050 mAh each; 11.1 V, ~11.7 Wh). Up to 2.5 h continuous active, 6.7 h idle. Whole system 759 g. | [PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/) |
| Four-servo osteoarthritis glove | About **2.1 W** under typical loads, estimated from component current draw, not measured (search summary). | [Actuators 2026, doi 10.3390/act15010042](https://doi.org/10.3390/act15010042) |
| Flexo-glove | 330 g including battery; about 4 h of grasping tasks (search summary). | [ResearchGate](https://www.researchgate.net/publication/328991119_Flexo-glove_A_3D_Printed_Soft_Exoskeleton_Robotic_Glove_for_Impaired_Hand_Rehabilitation_and_Assistance) |
| Motorized tendon exo-glove | More than 6,000 grasp cycles per charge. [SECONDARY] Search summary, attributed to the adaptive exo-glove paper. | [Academia.edu](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement) |
| Bioservo Carbonhand | Separate power-and-control unit and batteries. Battery life is in the manual, which was not retrievable. | [Exoskeleton Report](https://exoskeletonreport.com/product/carbonhand/) |

- **Motor current data [MFR]:** 6 V HPCB stall current 1.5 A at 6 V; 12 V HPCB 0.75 A at 12 V. Continuous operation recommended at ≤25% of stall current. ([Pololu](https://www.pololu.com/category/60/micro-metal-gearmotors))

### Estimates

*Own calculations, not measurements.*

- **Pack energy:** 2S 350 mAh is 7.4 V x 0.35 Ah ≈ 2.6 Wh, about 2.0–2.2 Wh usable at 80–85% depth.
  - At Xu et al.'s 4.7 W active level: ≈26–28 min of continuous active use.
  - At their 1.7 W idle level: ≈1.2–1.3 h. Their 11.7 Wh pack is about 4.5x larger.
- **Per-grasp energy:** assumes 4 motors at ~0.9 A each and 7.4 V for ~0.6 s of closing and squeeze, then ~2 s of dynamic hold at ~0.5 A each.
  - Closing ≈16 J and hold ≈30 J, so ≈45 J per grasp: **≈160–180 grasps per charge** with motors alone.
  - Without the hold (lock engages immediately), closing cost alone allows ≈450–500 grasps.
- **Standby budget dominates a full day.** Electronics at an assumed 0.1–0.3 W (MCU, encoders, drivers, radio) would use 0.8–2.4 Wh over 8 h, most or all of the pack.
  - A full day needs deep sleep (motor drivers disabled, encoders unpowered) at ≤10–20 mW between grasps, or a larger pack (2S 600–1000 mAh gives 4.4–7.4 Wh).
  - Encoders must be powered whenever the motor might move. If position must survive sleep, re-home on wake.
- **Peak current:** four HPCB 6 V motors stalled at 7.4 V draw ≈4 x 1.85 = 7.4 A (≈21C for 350 mAh; ≈24C at 8.4 V).
  - Limiting each motor to ≈0.9–1.0 A (which also protects the gearbox, see [Micro Gearmotors](#micro-gearmotors)) caps the total at ≈3.6–4 A (≈10–11C).
  - That stays within a typical small pack's continuous rating and reduces voltage sag and MCU brown-outs.
  - Staggering motor start-up further cuts inrush.

### LiPo Safety

For a forearm-worn pack. General engineering practice, not sourced.

- Use a pack with a protection circuit (overcharge, overdischarge, overcurrent and short-circuit), plus balance charging for 2S.
- Add an NTC thermistor near the cells and a fuse or PTC in series.
- Enclose the pack rigidly to prevent puncture or bending against the forearm.
- Keep it away from motor heat.
- Do not charge while worn.
- Add an undervoltage cutoff (≈3.3–3.5 V per cell under load).
- Consider a 2S Li-ion pouch or 18350/14500 cells if puffing or crush risk is a concern.

### Open Questions

- Not found: a primary source for **LiPo safety standards or guidance specific to wearables** (e.g., IEC 62133 or UL 2054 requirements for body-worn packs). Needs a dedicated search.
- Not found: published **per-grasp energy or daily-use duty cycle** for tendon gloves in daily-living use, or closing-time-vs-power data.
- Bioservo Carbonhand and Ironhand battery capacity and runtime were not retrieved (manual returned 403).
- The 2S 350 mAh C-rating is product-specific. Check the chosen pack's continuous and burst ratings.

## References

### Papers

- **Feedforward Friction Compensation of Bowden-Cable Transmission Via Loop Routing**, CMU-hosted PDF. [[Paper]](http://www.cs.cmu.edu/~cga/c/0273.pdf)
- **Elbow-sideWINDER**, PMC10369055. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10369055/)
- **Tendon-driven wrist ab/adduction mechanism**, arXiv 2604.20893. [[Paper]](https://arxiv.org/pdf/2604.20893)
- **Model-based method for minimizing reflected motor inertia in off-board actuation**, PMC7546429. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC7546429/)
- **Characterization of Lightweight, Low-Force Cable and Hydraulic Transmission Systems**, University of Minnesota thesis. [[Paper]](https://conservancy.umn.edu/handle/11299/243040)
- Schiele et al., **Bowden Cable Actuator for Force-Feedback Exoskeletons**, ResearchGate. [[Paper]](https://www.researchgate.net/publication/224685346_Bowden_Cable_Actuator_for_Force-Feedback_Exoskeletons)
- Alicea et al., **A soft, synergy-based robotic glove for grasping assistance**, *Wearable Technologies*, 2021. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) [[SSSA PDF]](https://www.iris.sssup.it/retrieve/0ed37e5e-563a-4ea8-9aab-531e458dbb5e/03_p_2021_a-soft-synergy-based-robotic-glove-for-grasping-assistance.pdf)
- **Antagonistic Bowden-Cable Actuation of a Lightweight Robotic Hand**, arXiv 2512.24657. [[Paper]](https://arxiv.org/pdf/2512.24657)
- **Learning-Based Repetitive Control of a Bowden-Cable-Actuated Exoskeleton with Frictional Hysteresis**, PMC9611146. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC9611146/)
- Do et al., **Tendon-driven endoscopic robots**, arXiv 1702.02063. [[Paper]](https://arxiv.org/pdf/1702.02063)
- **PRTL: Proxy Return Tendon Loop**, arXiv 2605.16870. [[Paper]](https://arxiv.org/pdf/2605.16870)
- **SNU Biorobotics lab paper**. [[Paper]](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **An Underactuated, Tendon-Driven, Wearable Exo-Glove with a four-output differential**, *EMBC*, 2019. [[Paper]](https://doi.org/10.1109/EMBC.2019.8856517)
- **On the Development of Adaptive, Tendon-Driven, Wearable Exo-Gloves**, Academia.edu. [[Paper]](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement)
- Popov, Gaponov & Ryu, **Graspy Glove** (KAIST record), *IEEE/ASME TMECH*, 2017. [[Paper]](https://koasas.kaist.ac.kr/handle/10203/264233?mode=full)
- **Soft hand exoskeleton with a novel tendon layout**, *IEEE Trans. Haptics*, 2023. [[Paper]](https://doi.org/10.1109/toh.2023.3273908)
- **Tendon-driven assistive hand for mirror therapy**, Canterbury Christ Church University. [[Paper]](https://pure.canterbury.ac.uk/ws/portalfiles/portal/18174357/Camery%20Ready-CC-087-Tendon%20Driven%20Assistive%20hand%20for%20Mirror%20Based%20Robotic%20Therapy.pdf)
- Xu, Guo, Bravo & Ben-Tzvi, **Brachial plexus glove**, *IEEE T-RO*, 2023. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/)
- **DOGlove**, arXiv 2502.07730. [[Paper]](https://arxiv.org/pdf/2502.07730)
- **Four-servo osteoarthritis glove**, *Actuators*, 2026. [[Paper]](https://doi.org/10.3390/act15010042)
- **Flexo-glove: A 3D Printed Soft Exoskeleton Robotic Glove for Impaired Hand Rehabilitation and Assistance**, ResearchGate. [[Paper]](https://www.researchgate.net/publication/328991119_Flexo-glove_A_3D_Printed_Soft_Exoskeleton_Robotic_Glove_for_Impaired_Hand_Rehabilitation_and_Assistance)

### Patents

- **Efficient bowden cable system**, US 10655670. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10655670)
- **Creep-optimized UHMWPE fiber**, US patent, DSM. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9534066)

### Datasheets and Manuals

- **Pololu micro metal gearmotor category page**. [[Page]](https://www.pololu.com/category/60/micro-metal-gearmotors)
- **maxon GPX10 256:1 product page**. [[Page]](https://www.maxongroup.net.au/maxon/view/product/gear/planetary/GPX/GPX10/GPX10A4ST0256)
- **Faulhaber Series 10/1 datasheet**. [[Datasheet]](https://www.faulhaber.com/fileadmin/Import/Media/EN_10-1_FMM.pdf)
- **Actuonix L12 datasheet** (chipdip mirror). [[Datasheet]](https://static.chipdip.ru/lib/429/DOC039429161.pdf)
- **Marlow D12 Max 99 datasheet**. [[Datasheet]](https://shop.marlowropes.com/content/files/d12%20max%2099%20.pdf)
- Samson Rope, **Understanding Creep**, 2012. [[Bulletin]](https://www.samsonrope.com/docs/default-source/technical-bulletins/tb_understanding-creep_mar2012_web.pdf)
- DSM, **Dyneema SK78 mooring whitepaper**. [[Whitepaper]](https://www.dsm.com/content/dam/dsm/dyneema/en_gb/documents/whitepaper-sk78-selecting-the-right-fiber-for-mooring-lines.pdf)

### Other

- **UW-Madison BME design report**. [[Report]](https://bmedesign.engr.wisc.edu/projects/f24/get_a_grip/file/view/30b4d18b-2bc1-45e0-8d07-52b7a16359db/Preliminary%20Report.pdf)
- **Faulhaber 1024 SR press release**, MICROMO, Medical Device Network. [[Page]](https://www.medicaldevice-network.com/contractors/motors-and-motion-control/micromo/pressreleases/pressfaulhaber-1024-sr-series/)
- **Exoskeleton Report: Carbonhand**. [[Page]](https://exoskeletonreport.com/product/carbonhand/)
- US Sailing, **Dyneema/Spectra lifeline guidance**, 2014. [[PDF]](https://www.ussailing.org/wp-content/uploads/2018/01/Dyneema-Spectra-Lifeline-Revision-Jan-2014.pdf)
- **RobotShop L12 6V 50mm 210:1 listing**. [[Page]](https://www.robotshop.com/en/actuonix-l12-6v-50mm-2101-plc-rc-miniature-linear-actuator.html)
- **Beyond Braid 8X listing**. [[Page]](https://flip.shop/beyond-braid-8x-strand-braid-20lb-white)
- **Daiwa J-Braid Grand**. [[Page]](https://www.daiwa.com/scandinavia/product/euv4gla)
- **Go Outdoors Kairiki listing**. [[Page]](https://www.gooutdoors.co.uk/products/shimano-kairiki-pe-braid-0-20mm-17kg-mantis-green-150m-black-426019)
- **Sailing Scuttlebutt** on rope. [[Page]](https://www.sailingscuttlebutt.com/2014/11/06/much-know-rope/)
- **Upffront**, Dyneema SK78 vs. SK99. [[Page]](https://www.upffront.com/blog/guides-4/dyneema-sk78-vs-dyneema-sk99-a-technical-comparison-for-sailing-ropes-360)
- **Wikipedia, UHMWPE**. [[Page]](https://en.wikipedia.org/wiki/Ultra-high-molecular-weight_polyethylene)
