# Actuation

Sizing of the motors, Bowden sheaths, tendons and battery for a tendon-driven grip-augmentation glove. Literature notes, collected on 21 December 2026.

Labels: **[MFR]** marks a manufacturer or retailer claim that is not independently verified. **[SECONDARY]** marks a number from a citing source or search summary, not from the primary paper's text.

## Contents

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
- **Creep matters for long holds.** A tendon under constant load slowly grows longer and has to be tightened again.
- **A 2S 350 mAh pack is small.** It holds about 2.6 Wh, or about 25–35 minutes of continuous active use.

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

## Tendon Materials

Scope: Dyneema/UHMWPE, Spectra, Kevlar and steel at 0.5–0.8 mm.

- **Strength:** 8-strand HMPE (Dyneema/Spectra) fishing braid at about 0.5 mm is rated at roughly 40–56 kg (≈390–550 N) [MFR].
- **Margin:** knots cut HMPE to about 40–50% of rated strength, and catalog ratings vary by about 20%.
- **Creep:** it depends on load and temperature, and is much worse in common grades (SK75 class) than in creep-optimized grades (SK78, DM20).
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

### Material Comparison

General knowledge, not sourced, so verify:

| Material | Strengths | Weaknesses |
|---|---|---|
| Steel cable | Negligible creep, abrasion-tough | Stiffer in bending, wears PTFE liners, can fatigue on tiny spools |
| Kevlar (aramid) | Low creep | Poor abrasion, UV and flex-fatigue resistance |
| HMPE | Best strength-to-weight, low friction against PTFE | Creeps |

HMPE remains the right default for this application, with creep managed by design.

## Battery and Runtime

- **Power draw:** published powered gloves draw about 1.7 W idle and up to about 4.7 W during active grasping.
- **Runtime claims:** about 1 h to several hours on packs of 3–16 Wh.
- **This pack:** a 2S 350 mAh LiPo holds only about 2.6 Wh (≈2.0–2.2 Wh usable), about 25–35 minutes of continuous "active" use at published draw levels.
- **All-day use** needs motors running in short bursts, holding without motor power and electronics sleeping at milliwatt level.
- **Peak current must be limited:** four 6 V HPCB motors stalled on 2S would draw about 7.4 A (≈21C).

| Device | Reported power and runtime | Source |
|---|---|---|
| Xu et al. glove, T-RO 2023 | 4.7 W active grasping, 1.7 W idle. Three Li-ion cells in series (3.7 V, 1050 mAh each; 11.1 V, ~11.7 Wh). Up to 2.5 h continuous active, 6.7 h idle. Whole system 759 g. | [PMC10079272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/) |
| Four-servo osteoarthritis glove | About **2.1 W** under typical loads, estimated from component current draw, not measured (search summary). | [Actuators 2026, doi 10.3390/act15010042](https://doi.org/10.3390/act15010042) |
| Flexo-glove | 330 g including battery; about 4 h of grasping tasks (search summary). | [ResearchGate](https://www.researchgate.net/publication/328991119_Flexo-glove_A_3D_Printed_Soft_Exoskeleton_Robotic_Glove_for_Impaired_Hand_Rehabilitation_and_Assistance) |
| Motorized tendon exo-glove | More than 6,000 grasp cycles per charge. [SECONDARY] Search summary, attributed to the adaptive exo-glove paper. | [Academia.edu](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement) |
| Bioservo Carbonhand | Separate power-and-control unit and batteries. Battery life is in the manual, which was not retrievable. | [Exoskeleton Report](https://exoskeletonreport.com/product/carbonhand/) |

- **Motor current data [MFR]:** 6 V HPCB stall current 1.5 A at 6 V; 12 V HPCB 0.75 A at 12 V. Continuous operation recommended at ≤25% of stall current. ([Pololu](https://www.pololu.com/category/60/micro-metal-gearmotors))

### LiPo Safety

For a forearm-worn pack. General engineering practice, not sourced.

- Use a pack with a protection circuit (overcharge, overdischarge, overcurrent and short-circuit), plus balance charging for 2S.
- Add an NTC thermistor near the cells and a fuse or PTC in series.
- Enclose the pack rigidly to prevent puncture or bending against the forearm.
- Keep it away from motor heat.
- Do not charge while worn.
- Add an undervoltage cutoff (≈3.3–3.5 V per cell under load).
- Consider a 2S Li-ion pouch or 18350/14500 cells if puffing or crush risk is a concern.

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
