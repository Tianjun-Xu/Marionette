# Prior Art

Existing grip-assist gloves and tendon-driven soft hand exoskeletons, gloves with locks, and what is new about a back-routed glove. Literature notes, collected on 21 December 2026.

> [!NOTE]
> These notes are older than the current design. The glove now drives only the middle joint of each finger, with the tendon looped over a band on the middle segment, and it has no lock: the motors' gears hold the grip. The points about a zero-power lock apply to the earlier ratchet version. See [Design Decisions](../design-decisions.md).

Source labels:

- **[MFR]**: figure from a manufacturer manual, press release or reseller.
- **[MEAS]**: figure from a peer-reviewed or lab measurement.
- **[snippet]**: figure seen only in a search-engine summary, without opening the page. Check before quoting it in a report.

Unit conversions in square brackets are added here and are not from the sources.

## Contents

- [TL;DR](#tldr)
- [Device Comparison](#device-comparison)
- [Gloves With Locks](#gloves-with-locks)
- [Novelty Check](#novelty-check)
- [Gaps Named by Review Papers](#gaps-named-by-review-papers)
- [References](#references)

## TL;DR

- **Commercial grip gloves add the most force.** Bioservo Ironhand/Carbonhand (derived from the SEM Glove and NASA/GM RoboGlove) add roughly 15–20 N per finger, or 80 N total. System mass is 0.7–2.1 kg. Tendons run on the **palmar** side.
- **Research tendon gloves are light but weak.** The Exo-Glove family, Tenoexo, Graspy, SSSA and Aalborg gloves put about 100–150 g on the hand and give about 5–25 N. Several already use **twin tendons per finger along both sides, through phalanx rings**.
- **Field evidence is weak.** Independent studies of Ironhand show small or inconsistent reductions in muscle activity.
- **Zero-power hold exists only in passive or body-powered ratchet gloves.** No source found claims a zero-power hold rated near 10 kg in a motorized soft glove.
- **Twin lateral tendons are not novel.** SNU Exo-Glove (2015), Exo-Glove Poly II (2019) and SSSA (2023) already use them.
- **Three things were not found:** a floating yoke, a dorsal knuckle band with web-space eyelets, and this routing combined with a per-spool zero-power carry lock.
- **Reviews repeat the same limits:** mass on the hand (~200–450 g tolerated), endurance (≥6 h wanted), tendon friction and backlash, slippage and donning time.

## Device Comparison

| Device (year) | Added or assist force | Mass | Actuators | Routing | Battery, runtime | Control | Source |
|---|---|---|---|---|---|---|---|
| Bioservo Ironhand A1/A2 (manual 2024) | 80 N max total added [MFR] | 2.1 kg power pack + battery + glove; backpack +0.6 kg [MFR] | Electric motors in back/hip pack, cords to glove (count not stated in manual) | Palmar (RoboGlove/SEM lineage); not stated in manual | 15 V Li-ion, ~8 h [MFR] | Fingertip sensors, "Smart Assist" learning profile, force levels [MFR] | [Manual](https://www.bioservo.com/assets/documents/Ironhand_A1_REV08_EN.pdf) |
| Bioservo Carbonhand (C0) | Up to 20 N per finger [MFR]; ~15 N per finger "under optimal conditions" in an older manual [MFR] | 1,060 g incl. carry solution (C0); older: 85 g glove + 600 g unit [MFR] | Motor unit, cable transmission | Palmar (SEM lineage) | 8.2 V Li-ion, 3.35 Ah, 24 Wh [MFR]; hours not found | Fingertip pressure sensors | [C0 manual](https://www.bioservo.com/assets/documents/Carbonhand-2_Rev09_ENG.pdf) |
| NASA/GM RoboGlove (c. 2014–15) | 15–20 lbf continuous [67–89 N], ~50 lbf peak [~222 N] [MEAS, NASA] | ~1.7 lb [~0.77 kg] total, all on forearm/glove | 3 brushless DC motors + ball-screw linear actuators on forearm | Palmar, ends at middle phalanx (fingers) / distal phalanx (thumb) | Battery pack in forearm (capacity not given) | FSR fingertip sensors with thresholds and force control; EMG explored | [NTRS](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf) |
| SNU Exo-Glove (2015) | 20 pinch / 40 wrap (units not stated, likely N) [MFR-type spec page] | 194 (likely g) glove | Remote motor, Bowden | **Twin lateral**: tendons through Teflon tubes at the left and right ends of dorsal straps on each phalanx; fingertip thimble anchors | Remote | Wrist bend sensor (tenodesis), admittance control | [Wevolver](https://www.wevolver.com/specs/exo.glove) |
| SNU Exo-Glove Poly II (2019) | 21 N max grasp; 1.2 s open/close; objects up to 450 g [MEAS] | Conflicting: glove 104 g + actuator 1.14 kg, or 250 g wearable / 340 g total | Remote tendon actuator (desk or wheelchair) | Open rings + **two parallel pulling tendons per finger**; palm left free | Remote | Switch/EMG etc. | [Paper](https://dx.doi.org/10.1089/soro.2018.0006) |
| ETH RELab Tenoexo (2021) | ~6.4 N max fingertip [MEAS]; 5–6 N per finger elsewhere | Hand module ~148 g (<150 g); back module 720 g; later 120 g + 492 g | Motors in backpack, Bowden; later version <270 g with motors on hand | Layered spring-blade mechanism (not a pure glove) | Battery in backpack; capacity not found | Buttons; Myo EMG armband | [Paper](https://journals.sagepub.com/doi/full/10.1089/soro.2019.0135) |
| Graspy Glove (Popov, Gaponov, Ryu; 2014 workshop, 2017 TMech) | 16 N max pinch [MEAS] | Not found | 4 DC motors (thumb, index, middle, ring); actuators on hand dorsum | Exotendons with semi-rigid Velcro bands around phalanges | 3,000 mAh battery, ~4 h continuous grasping [MEAS] | Not confirmed | [KAIST record](https://iris.kaist.ac.kr/publication/portable-exoskeleton-glove-with-soft-structure-for-hand-assistance-in-activities-of-daily-living/) |
| SSSA Pisa glove (Bagneschi et al., IEEE ToH 2023) | 25 N motor traction; grasp/motor force ratio 37%; grasp pressure 72–126 mbar [MEAS] | 124 ± 1 g incl. actuator, excl. battery | 1 servo (Lynxmotion ST1, 1.37 N·m) on **hand dorsum** | **Two parallel flexion + two parallel extension tendons per finger** through TPU open rings; branches **folded laterally around the sides of the hand** to the dorsum | Remote battery | Open loop (voltage) in tests | [Paper](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |
| Synergy glove (Alicea et al., Wearable Technologies 2021) | Torque saturates above ~15 N; FDS EMG −22.8% [MEAS] | Actuator <1 kg (desktop); glove "well under" 450 g | 1 Maxon EC-i 40, multi-groove synergy pulley | Palmar, anchored at dorsal fingertips (thumb, index, middle) | Not stated | Thumb joystick | [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |
| Aalborg biomimetic glove (Sensors 2023) | 28 N fingertip, **calculated, not measured** | Not reported | 1 Maxon 22 mm motor + power screw | Flexion exotendon along **radial and ulnar sides** of finger, wraps distal/middle phalanges | Not reported | Current-limited | [Paper](https://www.mdpi.com/1424-8220/23/4/2272) |
| Harvard soft robotic glove (Polygerinos et al., hydraulic; contrast) | Not found | Glove ~285 g; waist pack ~3.3 kg | Hydraulic elastomeric actuators | No tendons | Waist pack | Not listed | [Review](https://www.mdpi.com/2218-6581/10/1/40) |
| Myomo MyoPro 2+/2x (contrast) | Grasp motor ~1.1 N·m, 3-jaw chuck [MFR, snippet] | Not found | Powered elbow + grasp motor (rigid brace) | Rigid orthosis | Not listed | sEMG sensing (no stimulation) | [FAQ](https://myomo.com/wp-content/uploads/2026/07/28671-Rev-003-MyoPro-2-General-FAQs.pdf) |
| Nuada glove (Portugal, startup) | "Supports up to 40 kg" [MFR claim] | Not found | Wrist-worn drive mechanism, "electronic tendons" | Not found | Not found | User-activated | [CORDIS](https://cordis.europa.eu/project/id/872922) |

Prices are listed below for Ironhand, Carbonhand and MyoPro. Nuada: not found. Other devices: n/a (RoboGlove was licensed to Bioservo in 2016).

#### Bioservo Ironhand

- **Manual (A1/A2, © 2024):** max total added force **80 N**; 15 V DC Li-ion battery, **approx. 8 h** "depending on usage"; **2.1 kg (4.6 lb)** for power pack, battery and glove, plus 0.6 kg backpack or 0.4 kg hip carry; IP4X; use temperature −5 to +40 °C [MFR]. ([Manual](https://www.bioservo.com/assets/documents/Ironhand_A1_REV08_EN.pdf))
- **Warranty and radio:** power pack 1 year or 1,000,000 cycles; glove 3 months or 100,000 cycles; Wi-Fi/BT 5.1 plus 3G/4G/GNSS radio [MFR].
- **Function:** the glove "mimics the user's grasp movements and gives extra strength and endurance to the grasp". Finger sensors feed the power pack. A "Smart Assist" profile learns from the movements, and a remote selects force levels. A red "quick stop" handle releases the grasp and shuts the system down. A warning limits loads to objects the wearer could otherwise carry [MFR].
- **Ironhand 2.0 listings:** "maximum additional force 16 N per finger", system mass approx. 2.75 kg (or ~2.5 kg), 6–8 h battery [MFR/reseller, snippet]. ([New Equipment Digest](https://www.newequipment.com/product-directory/safety/ergonomics/exoskeletons/product/55121676/72880-bioservo-technologies-ironhand-20), [exoskelette.com](https://www.exoskelette.com/en/exoskeletons/bio-servo-ironhand-2-0/))
- **Price:** Bioservo "sells Ironhand for $6,500 per unit" (~US$6,500; single source, date not checked). ([ASME](https://asme.org/topics-resources/content/soft-robotic-glove-boosts-workers-grip))
- **Lineage:** in July 2016, GM, NASA and Oceaneering licensed RoboGlove technology to Bioservo, to combine with its SEM Glove into an industrial grasp-assist product, with GM as an early customer. Financial terms were not disclosed. ([Fortune, 2016-07-06](https://fortune.com/2016/07/06/general-motors-nasa-robot-hand-bioservo/), [PR Newswire](https://prnewswire.com/news-releases/gm-nasa-space-robot-partnership-brings-power-glove-to-life-585821781.html))
- **SEM Glove (predecessor):** a DC motor drives a leadscrew/nut in a back-worn satchel, with cable transmission to the **thumb, middle and ring fingers**. ([Review, *Robotics* 2021](https://www.mdpi.com/2218-6581/10/1/40))
- **Automotive manual-weld field study:** "minor, if any, reductions in muscle activity". One forearm muscle increased in one glove position and another fell by about 21% in a different one. Responses varied between individuals [MEAS]. ([PubMed 41674148](https://pubmed.ncbi.nlm.nih.gov/41674148/))
- **Industrial assembly grips at 25% MVC (2022):** flexor digitorum superficialis (FDS) EMG fell significantly only for male subjects in the full-grip condition. For female subjects in the two-finger condition, FDS activity *increased* significantly with the glove on [MEAS]. ([PubMed 35694945](https://pubmed.ncbi.nlm.nih.gov/35694945/))
- **Earlier ironHand ADL evaluation (c. 2016):** pinch grip strength increased with the glove, but functional tasks were **slower** [MEAS]. ([ResearchGate](https://www.researchgate.net/publication/309092788_Preliminary_Evaluation_of_a_Wearable_Soft-Robotic_Glove_Supporting_Grip_Strength_in_ADL))

#### Bioservo Carbonhand

The assistive/medical sibling of Ironhand.

- **C0 manual:** "up to 20 Newtons (N) per finger"; power pack + glove + carry solution 1,060 g; battery 8.2 VDC Li-ion, 3.35 Ah, 24 Wh [MFR]. ([C0 manual](https://www.bioservo.com/assets/documents/Carbonhand-2_Rev09_ENG.pdf))
- **Older manual:** approx. **15 N per finger under optimal conditions**; 85 g glove and 600 g control unit [MFR]. ([Manual Rev2](https://www.bioservo.com/assets/documents/Carbonhand_EN_Rev2.pdf))
- **Press release:** approx. 700 g total, driven by two rechargeable batteries [MFR]. ([Bioservo](https://www.bioservo.com/press-releases/bioservo-technologies-ab-publ-releases-a-new-version-of-its-popular-bionic-healthcare-glove-carbonhand-and-the-carbonhand-app))
- **Price:** not published. One outlet estimated ~US$7,000 from earlier Swedish sales. US sales were initially limited to veterans. ([Notebookcheck](https://www.notebookcheck.net/Bioservo-opens-sales-of-Carbonhand-assistive-grip-strengthening-robotic-glove-to-everyone-in-the-US.872673.0.html), [New Atlas](https://newatlas.com/health-wellbeing/bioservo-carbonhand-us/))

#### NASA/GM RoboGlove

- **Loads (Diftler et al., NASA JSC + GM):** steady-state **15–20 lbf** and peaks approaching **50 lbf** across all five fingers. RoboGlove "weighs approximately 1.7 lbs" and comes in three sizes [MEAS/design paper]. ([NTRS 20150010420](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf))
- **Actuators:** three linear actuators on the palmar forearm flex all five digits. Each uses a small brushless DC servomotor and ball screw derived from the Robonaut 2 finger drive. One tendon per finger.
- **Routing:** the tendon runs in a conduit across the wrist to a rigid anchor in the **palmar** half of the glove, proximal to the MCP joints. It runs "along the palm side of the finger" to the **medial (middle) phalanx** (fingers) or distal phalanx (thumb).
- **Termination:** an eye-splice "loops around the dorsal side of the user's finger" with a rigid saddle. Inelastic fabric bands on the proximal and middle phalanges keep the tendon close to the finger.
- **Control:** FSR fingertip sensors with thresholds (close above, open below) or force-feedback modes, including one that offloads grasp force "completely from the user". EMG triggering was explored. All power, control and drive electronics are in the forearm section.
- **Patent US8255079B2** (GM + NASA, filed 2009-09-22, granted 2012-08-28): a glove with **distal, medial and proximal phalange rings**. Tendons run through the medial rings and are "terminated at the distal phalange rings", attached to the **palm side** of the rings. One tendon per digit (5 total), optionally merged by a concentrator; forearm actuator (servo + ball screw). ([Google Patents](https://patents.google.com/patent/US8255079B2/en))

#### SNU Exo-Glove and Exo-Glove Poly II (Kyu-Jin Cho Lab)

- **Exo-Glove (In, Kang, Sin, Cho, IEEE RAM 2015):** the "pulleys" are fabric straps on the **dorsal side**, with both ends on the **left and right sides of the phalanges**. Tendons pass through Teflon tubes stitched into those ends, so they run along both sides of each finger. ([Wevolver](https://www.wevolver.com/specs/exo.glove), [ResearchGate](https://www.researchgate.net/publication/273474861_Exo-Glove_A_Wearable_Robot_for_the_Hand_with_a_Soft_Tendon_Routing_System))
- **Anchors and sheath:** inextensible-fabric fingertip thimbles anchor the tendons. The Bowden sheath is fixed on the hand between the MCP and wrist joints.
- **Spec page:** weight 194, pinch force 20, wrap force 40 (units not stated).
- **Review summary (2021):** **two tendons per finger and the thumb**, routed through Teflon tubes stitched into a fabric glove. ([*Robotics* 10(1):40](https://www.mdpi.com/2218-6581/10/1/40))
- **Poly II (Kang, Choi, Lee, Cho, *Soft Robotics* 6(2):214-227, 2019):** max grasping force **21 N**, open/close 1.2 s, objects up to **450 g**. A custom tendon routing leaves the **palm free**. Target users: SCI [MEAS]. ([DOI](https://dx.doi.org/10.1089/soro.2018.0006), [ResearchGate](https://www.researchgate.net/publication/329791201_Exo-Glove_Poly_II_A_Polymer-Based_Soft_Wearable_Robot_for_the_Hand_with_a_Tendon-Driven_Actuation_System))
- **Poly II mass conflict:** one listing gives glove 104 g + actuation system 1.14 kg (the system can sit on a desk or wheelchair). Another gives 250 g wearable / 340 g whole system. ([Sejong Univ. listing](https://sejong.elsevierpure.com/en/publications/exo-glove-poly-ii-a-polymer-based-soft-wearable-robot-for-the-han/), [ResearchGate](https://www.researchgate.net/publication/329791201_Exo-Glove_Poly_II_A_Polymer-Based_Soft_Wearable_Robot_for_the_Hand_with_a_Tendon-Driven_Actuation_System))
- **As described by Bagneschi et al. (2023):** "open ring supports around the finger and two parallel pulling tendons", which tighten around the finger only when the tendons are loaded. ([Paper](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf))
- **2026 topology-optimized Poly II:** grasping force up an average **15.3%** over the previous version [MEAS, snippet]. ([*Advanced Intelligent Systems* 2026](https://advanced.onlinelibrary.wiley.com/doi/10.1002/aisy.202500411))

#### ETH Zurich RELab Tenoexo

- **Design (Bützer, Lambercy, Arata, Gassert, *Soft Robotics* 2021):** the hand module connects through Bowden cables, with a clip-on connector, to a backpack holding motors, electronics and battery. ([Paper](https://journals.sagepub.com/doi/full/10.1089/soro.2019.0135), [project page](https://relab.ethz.ch/research/current-research-projects/robotic-hand-orthosis-for-therapy-and-assistance-in-activities-of-daily-living.html), [*Sensors* 2021 follow-up](https://www.mdpi.com/1424-8220/21/20/6900))
- **Figures:** max fingertip force about **6.4 N**; an ETH page gives 5 N per finger. Hand module **148 g** (orthosis 69 g; actuators 228 g in one table footnote), back module **720 g** [MEAS, mix of snippet and page].
- **Control:** buttons, or a Myo EMG armband worn on the other arm.
- **ETH Globe:** <150 g on the hand. An igus case study quotes ~6 N per finger. ([RELab news](https://relab.ethz.ch/relab-channel/2020/03/tenoexo-on-eth-globe-magazine.html), [igus](https://www.igus.eu/info/3d-printing-application-exoskeleton))
- **SCI usability study version:** hand module 120 g, back module 492 g. ([ResearchGate](https://www.researchgate.net/publication/376165411_Mixed_methods_usability_evaluation_of_an_assistive_wearable_robotic_hand_orthosis_for_people_with_spinal_cord_injury))
- **Later redesign:** below 270 g with the motors integrated in the hand module [snippet]. ([Project page](https://relab.ethz.ch/research/current-research-projects/robotic-hand-orthosis-for-therapy-and-assistance-in-activities-of-daily-living.html))

#### Graspy Glove (GraspyGlove)

- **Citation:** Popov, Gaponov and Ryu, "Portable Exoskeleton Glove With Soft Structure for Hand Assistance in ADL", *IEEE/ASME TMech* 22:865-875 (2017), as cited by a 2023 Aalborg paper. ([*Sensors* 23(4):2272](https://www.mdpi.com/1424-8220/23/4/2272))
- **Abstract:** max pinch force **16 N**. A **3,000 mAh** battery ran a grasping task continuously for about **4 h** [MEAS]. ([KAIST record](https://iris.kaist.ac.kr/publication/portable-exoskeleton-glove-with-soft-structure-for-hand-assistance-in-activities-of-daily-living/))
- **Earlier workshop version:** cable-driven soft exoskeleton with DC motors. ([Popov et al.](https://www.eecs.northwestern.edu/~argall/14rar/submissions/popov.pdf))
- **Layout:** 4 actuators flex the thumb, index, middle and ring fingers. A wide semi-rigid material (VELCRO) around the phalanges stops the glove stretching under exotendon pull. ([Aalborg PhD thesis](https://vbn.aau.dk/ws/portalfiles/portal/561786178/PHD_MMHMA.pdf))
- **Bagneschi et al.:** "an interesting prototype where the actuators are located on the dorsal part of the hand".

#### SSSA Pisa Compact Glove

Bagneschi, Chiaradia, Righi, Del Popolo, Frisoli, Leonardis; *IEEE Trans. Haptics* 2023. ([Author version](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf), [IEEE Xplore](https://ieeexplore.ieee.org/document/10122623/))

- **Main novelty:** "a different tendon routing, folded laterally on both sides of the hand", which adds clenching forces when active. A single actuator sits on the **hand dorsum**, with no remote cable transmission.
- **Finger units:** 3D-printed TPU (95A) **open rings** with PTFE tubes at the ring tips, plus a **thimble** with screw terminals that anchors the tendons. **Two parallel flexion and two parallel extension tendons per finger.** The number of rings per phalanx can vary.
- **Transmission:** two branches (index+middle; thumb) are "routed laterally around the hand palm to reach the hand dorsum". A 6-groove pulley drives flexion and extension. Each groove holds **the pair of cables from one finger**, so there is no floating equalizer. Palm and dorsum plates guide the PTFE sheaths.
- **Numbers:** total **124 ± 1 g** including actuator, excluding battery; actuator module 76.8 × 60.1 × 25.5 mm. Lynxmotion ST1 servo (12 V, 1.37 N·m static torque, 360°/s); traction force **25 N** at 9 V with a 10 mm pulley. Average grasping force / motor output force **37%**. Max grasp pressure 72–126 mbar across healthy subjects [MEAS].
- **Scope:** three digits actuated (thumb, index, middle). Preliminary tests with 2 SCI patients.

#### Other Tendon Gloves (2015–2026)

- **Synergy-based glove** (Alicea, Xiloyannis, Chiaradia, Barsotti, Frisoli, Masia; *Wearable Technologies* 2021): three Bowden cables along the **palmar** side, anchored at the dorsal fingertips of thumb, index and middle (Dyneema 0.5 mm in PTFE). One Maxon EC-i 40 motor drives a multichannel pulley; the actuation unit is <1 kg and desk-mounted. Healthy subjects (n=2) showed a **22.8%** FDS EMG reduction, with less benefit above **15 N**, where torque saturates. One C7 SCI case improved Box and Block from 4 to 6 blocks. Donning took ~5 min with assistance [MEAS]. ([PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/))
- **Aalborg biomimetic glove** (*Sensors* 2023): one flexion exotendon per finger along the **radial and ulnar sides**, wrapping the distal and middle phalanges, and two extension exotendons. One 25 W brushless Maxon motor + power screw drives the whole system. Fingertip force "expected to be 28 N" (calculated, not measured). Motor current limited to 550 mA; no locking mechanism. ([*Sensors* 23(4):2272](https://www.mdpi.com/1424-8220/23/4/2272))
- **SPAR glove** (Rose and O'Malley, RA-L 2018): hybrid rigid-soft design that prevents hyperextension. ([Reference list](https://www.mdpi.com/1424-8220/23/4/2272))
- **FLEXotendon Glove-III** (Tran et al., TMech 2022): 5 active DoF (index, middle, thumb, flexion and extension), voice control and admittance grasp control. ([IEEE](https://ieeexplore.ieee.org/document/9560993/))
- **New Dexterity** (Univ. of Auckland) adaptive tendon-driven exo-glove: max force **13.9 N** body-powered, **16.4 N** motorized [MEAS, snippet]. ([academia.edu](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement), [GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove))
- **Nuada** (Portuguese startup, EU-funded): "electronic tendons" connected to a "patented, specially designed system" worn on the wrist. Claims support "up to 40kg" and a stable grasp once activated. Promotional claims, not independently verified. ([CORDIS 872922](https://cordis.europa.eu/project/id/872922), [Rehabmart](https://www.rehabmart.com/product/nuada-exo-glove-58711.html), [TechCrunch 2017](https://techcrunch.com/2017/09/18/the-nuada-smart-glove-gives-your-hand-bionic-powers))

#### Contrast Devices

- **SSSA/EPFL "Ergonomic, Customizable Soft Robotic Glove"** (arXiv 2604.00768, Apr/Jun 2026): fabric inflatable actuators (5 dual-action + 1 thumb abduction), CNC heat-sealed. Reduced forearm EMG in 10 healthy subjects; pilot with 3 cervical SCI. No force numbers on the abstract page. ([arXiv](https://arxiv.org/abs/2604.00768))
- **Harvard hydraulic glove** (Polygerinos et al.): glove about 285 g, waist pack about 3.3 kg, jointless elastomeric chambers. ([*Robotics* 10(1):40](https://www.mdpi.com/2218-6581/10/1/40))
- **Myomo MyoPro 2+/2x:** powered elbow plus powered 3-jaw-chuck grasp, grasp motor approx. **1.1 N·m** [MFR, snippet]. Senses but does not stimulate sEMG. No list price: provided through O&P clinics and billed to insurers. Myomo says the 2+ is lighter than the MyoPro 2; no number found. ([MyoPro 2 FAQ, 2026](https://myomo.com/wp-content/uploads/2026/07/28671-Rev-003-MyoPro-2-General-FAQs.pdf), [MyoPro 2x manual](https://myomo.com/wp-content/uploads/2026/03/30159-Rev-003-User-Manual-All-MyoPro-2x-Models.pdf), [ODT Magazine 2022](https://www.odtmag.com/contents/view_breaking-news/2022-01-07/myomo-releases-myopro-2-powered-brace/))

### Estimates

*Own calculations, not measurements.*

- **Force needed:** a 10 kg hook-grip carry needs about 98 N of total finger flexion force, roughly 25 N per finger if shared evenly across 4 fingers (ignoring friction and load distribution).
- **Compared with published gloves:** this is **above** Carbonhand's 20 N per finger rating and Ironhand's 80 N total, comparable to RoboGlove's 67–89 N continuous, and 4–15x above the research gloves (6–25 N).
- **Position:** a glove that *holds* 10 kg would sit at the top of the published force range. Holding that at zero power is not documented for any of them.
- **Transmission:** the 37% grasp/motor force ratio (Bagneschi 2023) and torque saturation above 15 N (Alicea 2021) suggest N20-class motors need a large spool reduction. A lock that bypasses the motor would help with heavy static loads.
- **Evaluation niche:** industrial adoption evidence for powered grip gloves is weak. Muscle-activity benefits are small and depend on grip and sex, and task speed drops. Evaluate **holding endurance and fatigue in a carry task**, which existing evaluations do not cover.

### Open Questions

- Ironhand: number of actuated fingers, per-finger force and tendon routing are not in the 2024 manual text. 16 N/finger × 5 = 80 N would fit five actuated digits (unverified). No official price page.
- Carbonhand battery runtime in hours: not found.
- Exo-Glove Poly II mass: sources conflict (104 g/1.14 kg vs. 250 g/340 g). Full paper not accessible (Liebert/Wiley 403).
- Graspy Glove mass and control method: not found (abstract only).
- Harvard glove force output and MyoPro mass: not found.
- Not covered, for lack of budget: Neofect NeoMano (reportedly derived from SNU work); KAIST, Imperial, Bristol and NUS tendon gloves; Festo/Panasonic/Daiya pneumatic power-assist gloves.
- Tenoexo battery capacity: not found.
- A search summary said a related source cites about 10 N fingertip force to lift 1 kg. The figure could not be attributed to a specific page.

## Gloves With Locks

Existing gloves with a lock, clutch or brake that holds grip without motor power.

- **Zero-power hold** exists today **only in passive or body-powered ratchet gloves** (US9750290B2; New Dexterity's body-powered glove).
- **Motorized research gloves** use **powered** clutches (NTU electromagnetic clutch; 2025 MR-clutch exoskeleton). These cut holding power but do not remove it.
- **Flagship commercial and agency gloves** (Ironhand manual, RoboGlove) have **no lock**. RoboGlove is deliberately backdrivable when unpowered, for safety.
- **Not found:** any claim of a zero-power hold rated near 10 kg in a motorized soft glove.

| Device | Holding method | Holding force and power | Source |
|---|---|---|---|
| US9750290B2 / US20170071272A1 | Passive ratchet at a **dorsal** location | Force not found; no motor | [US9750290B2](https://patents.google.com/patent/US9750290B2/en), [US20170071272A1](https://patents.google.com/patent/US20170071272A1/en) |
| New Dexterity body-powered exo-glove | Spring-loaded lever in a **linear ratchet** | Max force 13.9 N body-powered vs. 16.4 N motorized [MEAS, snippet]; no external power | [academia.edu](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement), [ResearchGate](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement) |
| NTU synergy-based glove (Xiloyannis et al., c. 2016) | **Electromechanical clutch** on a motorized spool array | Max torque **0.68 N·m** (from search summary); "very low power consumption" | [NTU PDF](https://dr.ntu.edu.sg/server/api/core/bitstreams/a41193a5-53f3-4b1f-8b87-35e4f9d63e63/content), [ResearchGate](https://www.researchgate.net/publication/305331320_Modelling_and_Design_of_a_Synergy-based_Actuator_for_a_Tendon-driven_Soft_Robotic_Glove) |
| MR-clutch hand exoskeleton (Li et al., 2025) | Magnetorheological clutch | Peak **381.15 N at 2 V** vs. 7 N unpowered; **1.38 W** | [arXiv 2503.15915](https://arxiv.org/abs/2503.15915) |
| SMA stepper drive (EMBC 2025) | **Ratchet detent** | Holds "without further power supply" [snippet] | [IEEE EMBC 2025](https://doi.org/10.1109/embc58623.2025.11253159) |
| GRIPIT | Small structure that keeps tendon tension | Force not found [snippet] | [ResearchGate](https://www.researchgate.net/publication/313863277_Development_and_assessment_of_a_hand_assist_device_GRIPIT) |
| McMaster thesis glove (2010) | Solenoid-actuated **cable-loop lock** | Not listed [snippet] | [Thesis PDF](https://macsphere.mcmaster.ca/bitstream/11375/14465/1/fulltext.pdf) |

#### Passive Ratchet Patent

- "Passive mechanical exoskeleton to reduce hand fatigue": tendon-driven, with cables anchored to the fingers and routed through guides.
- The ratchet "primarily functions as a tendon retract and locking mechanism". Disengaged, it allows free motion. Engaged, it permits flexion and blocks extension.
- Stated purpose: holding objects without continuous effort.

#### New Dexterity Ratchet

- A differential mechanism handles tendon termination, tensioning and locking.
- A spring presses a locking lever into the ratchet, locking the tendon "in one position until the mechanism is used again".

#### NTU Clutch Glove

- A DC motor drives an array of spools sized by the first postural synergy.
- The clutch (Inertia Dynamics SO11 magnetic clutch, 3:1 spur reduction) "can be engaged, thereby locking the system in its current configuration" [MEAS/design].
- A feeder mechanism prevents tendon slack on the spool.

#### MR-Clutch Exoskeleton

- arXiv, Mar/Oct 2025. Claimed force-to-power ratio 256.75 N/W, "2.35 times" the best previously reported hand-exoskeleton actuator.
- Internal inconsistency in the source figures: 381.15/1.38 ≈ 276 N/W.
- Approx. **419.79 N** grip support.
- Static grip-endurance and dynamic carrying/lifting tests were run. No numerical results on the abstract page. Mass and routing not reported.

#### SMA Stepper and McMaster Glove

- SMA drive: two SMA actuators drive a bidirectional stepper that winds and unwinds the tendon.
- McMaster: locks the wearer's joint positions so the wearer cannot let go until a release signal.

#### Gloves and Patents Without a Lock

- **RoboGlove, by design:** when actuator velocity drops to zero, "the motor command required to hold the grasp can be lowered … due to the additional holding force provided by the internal static friction of the actuation system". ([NTRS 20150010420](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf))
- **RoboGlove safety:** "backdrivability of the drivetrain when the power is removed". The gearhead ratio was reduced partly for emergency backdrivability. On a fault the glove "will automatically open completely".
- **RoboGlove current:** motor current was reduced after grasp completion "to avoid overheating" [snippet]. ([NTRS 20140005956](https://ntrs.nasa.gov/api/citations/20140005956/downloads/20140005956.pdf?attachment=true))
- **GM patent US8255079B2:** no lock, brake or ratchet. To release, the motor goes to a low-power state or reverses to create slack. ([Google Patents](https://patents.google.com/patent/US8255079B2/en))
- **Ironhand:** the 2024 manual text describes force levels, Smart Assist and a mechanical red "quick stop" handle that "releases the grip". No hold, lock or brake mode appears. ([Manual](https://www.bioservo.com/assets/documents/Ironhand_A1_REV08_EN.pdf))
- **Nuada:** claims to "maintain[s] a stable grasp" once activated and to support "up to 40kg". Holding mechanism (lock or motor) not documented publicly [MFR claim]. ([Rehabmart](https://www.rehabmart.com/product/nuada-exo-glove-58711.html), [CORDIS 872922](https://cordis.europa.eu/project/id/872922))
- **Synergy glove (Alicea et al., 2021):** states no clutch, brake or non-backdrivability for itself. Notes that tendon designs impose "very soft constraints" when unpowered, and describes the HERO glove as non-backdrivable. ([PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/))
- **Robot-hand analogue (not a glove):** US12017346, "Articulated actuated finger with self-locking joints", uses spring-engaged ratchet pawls, released by an actuator, to hold without consuming power. ([USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12017346))

### Estimates

*Own calculations, not measurements.*

- **Combination:** a per-spool ratchet, brake or clutch that holds at **zero** motor power in a **motorized** glove joins two families that so far appear separate: passive/body-powered ratchet gloves (zero-power hold, no motor assist) and motorized gloves with powered clutches (low but non-zero holding power).
- **Differentiator:** a **normally-locked** (power-to-release) ratchet or brake per spool would separate the design most clearly from the NTU power-on clutch and the MR clutch.
- **Safety** is the main counter-argument in the prior art. RoboGlove is deliberately backdrivable and auto-opens on fault, and Ironhand has a mechanical quick-release. A zero-power lock therefore needs a fail-safe manual release (compare Ironhand's red handle) and a defined behavior on low battery.
- **Data point:** no holding-force rating was found for any passive ratchet glove, so a measured "kg held at 0 W" figure would be new and citable.

### Open Questions

- Holding-force ratings for US9750290B2, GRIPIT and the New Dexterity ratchet: not found.
- Any undocumented hold mode in Ironhand firmware, and Nuada's internal mechanism: not found.
- Assignee and legal status of US9750290B2: not checked.
- Bioservo's own SEM Glove / Ironhand patents: not reviewed for lock claims.

## Novelty Check

Subject: a dorsally routed glove with twin lateral tendons per finger through phalanx rings, a per-tendon carry lock, or both.

- **Not novel:** twin parallel (lateral) tendons per finger through phalanx rings. SNU Exo-Glove (2015) and Exo-Glove Poly II (2019) introduced them. SSSA's 2023 glove reused them, with branches folded laterally around the hand to a dorsal actuator. Aalborg (2023) routes a flexion tendon along both radial and ulnar sides.
- **Not novel:** anchoring on a distal phalanx ring (GM/NASA patent US8255079B2, 2009).
- **Not found** in any source reviewed:
  1. A **floating yoke** that splits one dorsal tendon into equal-tension twin branches.
  2. A **dorsal knuckle band with web-space eyelets** that brings tendons below the MCP axis.
  3. This routing combined with a **per-spool zero-power carry lock** in a motorized grip-augmentation glove.
- **Defensible claim:** that combination plus its quantitative carry-hold evaluation, not the lateral routing itself.

### Closest Matches

| Match | What it has | Differences from this design | Source |
|---|---|---|---|
| SSSA Pisa glove (Bagneschi et al. 2023), closest overall | Two flexion + two extension tendons per finger, TPU open rings, dorsal actuator | Thimble fingertip anchor vs. distal ring; palm plate vs. none; tendons wrap the palm edges vs. web-space eyelets on a knuckle band; no yoke; single motor; no carry lock | [Paper](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |
| SNU Exo-Glove (2015) / Poly II (2019) | Dorsal straps or open rings with tendons on both sides of the phalanges | Fingertip thimble anchors; remote actuator; Bowden entry between MCP and wrist; assistive (SCI) target; no lock; yoke/differential not documented in the sources read | [Wevolver](https://www.wevolver.com/specs/exo.glove), [Poly II](https://dx.doi.org/10.1089/soro.2018.0006) |
| GM/NASA US8255079B2 (filed 2009) | Three phalange rings per finger, anchor on the distal ring | Single palmar tendon per finger; no web-space routing; no lock | [Patent](https://patents.google.com/patent/US8255079B2/en) |
| Aalborg biomimetic glove (2023) | Flexion exotendon on radial and ulnar sides | Single looped tendon, not yoke-split branches; no rings as such; no lock | [Paper](https://www.mdpi.com/1424-8220/23/4/2272) |

#### Details

- **SSSA Pisa:** tendon branches are "folded laterally on both sides of the hand" to an actuator on the **hand dorsum**. A **thimble** with screw terminals anchors them; palm plate and dorsum plate. Each finger's cable pair winds in one pulley groove (displacement-coupled, no floating yoke). One motor drives 3 digits. Target users are SCI patients (assistive, not augmentation).
- **SNU:** tendons pass through Teflon/PTFE tubes at the strap or ring ends and anchor at **fingertip thimbles**. Poly II leaves the palm free; its actuator is on a wheelchair or desk. Bagneschi et al. also describe these two gloves (their refs 19 and 22).
- **US8255079B2:** tendon "terminated at the distal phalange rings", attached to the **palm side** of the rings; forearm servo + ball-screw actuators. It is **prior art for "anchor on a distal-phalanx ring, no fingertip cap"**. A nominal 20-year term from the 2009 filing runs to about 2029, unless it lapsed earlier or got a term adjustment. Legal status not checked.
- **Aalborg:** the tendon wraps the distal and middle phalanges (pulley-like), starting at the first metacarpal before the MCP joint. One motor.

#### Other Related Work

- **Dorsal routing in patents:** US8849453B2 / US20130219585A1 (GM, grasp assist with exoskeleton) say the tendons "may be routed on the back of the glove" to help release the grasp. These are dorsal tendons for extension, not dorsal-origin flexion tendons. WO2017062755A1 (wearable hand orthotic) routes tendons on the **dorsal side** of all digits except the thumb [snippet; tendon function not verified]. ([US8849453B2](https://patents.google.com/patent/US8849453B2/en), [US20130219585A1](https://patents.google.com/patent/US20130219585A1/en), [WO2017062755A1](https://patents.google.com/patent/WO2017062755A1/en))
- **Dorsal actuator placement:** Graspy (Popov et al. 2017) puts actuators on the hand dorsum, with Velcro phalanx bands. Routing details not confirmed; no lock found. ([Bagneschi et al., ref 24](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf), [Aalborg thesis](https://vbn.aau.dk/ws/portalfiles/portal/561786178/PHD_MMHMA.pdf))
- **Lateral folding, ICNR 2018 (ETH/Pisa):** a search summary attributes a routing "folded laterally on both sides of the hand", adding clenching forces, to a soft tendon-driven glove (preliminary evaluation). This may be a mis-attribution of the Bagneschi abstract text; unverified. ([ResearchGate](https://www.researchgate.net/publication/327307386_A_Soft_Tendon-Driven_Robotic_Glove_Preliminary_Evaluation))
- **Carry lock:** closest are US9750290B2 (passive ratchet at a dorsal location, no motor), the New Dexterity body-powered linear ratchet, the NTU power-on magnetic clutch on a motorized multi-spool glove, and the 2025 MR clutch (381 N at 1.38 W). None combines motor assist, a **per-tendon/per-spool** lock and **zero holding power** in a soft glove. See [Gloves With Locks](#gloves-with-locks). ([US9750290B2](https://patents.google.com/patent/US9750290B2/en), [NTU PDF](https://dr.ntu.edu.sg/server/api/core/bitstreams/a41193a5-53f3-4b1f-8b87-35e4f9d63e63/content), [arXiv 2503.15915](https://arxiv.org/abs/2503.15915))

### Search Terms

Web search, plus Google Patents through web search:

- "dorsal tendon routing glove"
- "lateral tendons both sides phalanx rings grasp assist" (patent)
- "tendon-driven glove locking mechanism … ratchet clutch"
- "powered glove tendon spool brake ratchet lock … carrying load"
- "electromagnetic clutch brake tendon spool hold grasp zero power"
- "novel tendon layout … lateral tendons"

No hits for "floating yoke"/whiffletree splitting in gloves. Web-space eyelet routing was not searched separately; its absence rests on the papers read.

### Estimates

*Own calculations, not measurements.*

| Element | Verdict | Basis |
|---|---|---|
| Twin lateral tendons through phalanx rings | **Prior art** | Exo-Glove 2015, Poly II 2019, Bagneschi 2023 |
| Rings with eyelets below the joint axis | **Prior art in effect** | Implied by all ring/strap designs that produce flexion |
| Distal-ring anchor, no fingertip cap | **Prior art** | US8255079B2. RoboGlove also used a dorsal eye-splice loop with no cap, at the middle phalanx |
| No palm plate | **Weak novelty** | Exo-Glove Poly II already leaves the palm free |
| Dorsal-origin tendons through web-space eyelets on a knuckle band, passing below the MCP axis | **Not found**; possibly novel detail | Gloves reviewed |
| Floating yoke splitting one spool tendon into tension-equalized twin branches | **Not found**; possibly novel detail | Gloves reviewed. Bagneschi winds both cables on one groove |
| Four N20 motors in a forearm pack, 2S LiPo, fingertip-force proportional control | **Standard** | RoboGlove used FSR-based force control and forearm actuators |
| Per-spool zero-power carry lock in a motorized augmentation glove sized for a ~10 kg hook carry | **Not found**; strongest novelty candidate | Gloves reviewed |

Recommended framing: "a lightweight dorsal-routed, yoke-equalized twin-lateral-tendon glove with per-finger zero-power carry lock, evaluated on hook-grip holding endurance". Cite Exo-Glove, Bagneschi and US8255079B2 explicitly as the routing prior art.

### Open Questions

- Not an exhaustive freedom-to-operate review.
- Google Patents was reached only through web-search snippets plus one full patent page. CPC classes (for example A61H1/0288, B25J9/0006, A61F5/01) were not browsed systematically.
- Bioservo, Nuada and Neofect patent families: not read.
- Full text of Exo-Glove (RAM 2015) and Exo-Glove Poly II: not read. Unconfirmed whether the twin tendons join at a yoke/differential or run separately to the actuator.
- Chinese and Korean utility models (often relevant for glove mechanisms): not searched.

## Gaps Named by Review Papers

Review papers and recent device papers (2018–2026) keep returning to these problems:

- Mass on the hand (~200–450 g tolerated) and a body-worn pack under ~3 kg
- Endurance (users want ≥6 h)
- Bowden/tendon friction, backlash and low transmission efficiency
- Glove slippage and tendon "bow-stringing" away from the palm
- Donning time (~5 min, rarely reported)
- Sensing drift and intention detection
- Little clinical or field evidence

**Holding endurance** at high static loads is flagged indirectly (motor overheating; MR-clutch work motivated by the high power draw of sustained gripping). This supports the case for a carry lock.

#### Reviews

- **Chu and Patterson, *JNER* 15:9 (2018):** "there is little clinical evidence to support any particular design solution over another". "More work needs to be done in actuator design, safety, and implementation" before clinical trials. The analysis framework covers portability, safety features, feedback augmentation, actuation, active DoF, device weight and evaluation metrics. ([PMC5816520](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5816520/))
- **Review of active hand exoskeletons (*Robotics* 10(1):40, 2021)** ([MDPI](https://www.mdpi.com/2218-6581/10/1/40)):
  - Patients indicated **~200 g on the hand** is manageable, and a waist-worn unit **<3 kg** acceptable.
  - Users want to hold a **750 mL mug** and operate **≥6 h**.
  - Tendon/Bowden friction causes power losses; cables can break; routing is complex; each tendon pulls in only one direction.
  - Misaligned forces can cause discomfort.
  - Few devices report donning time (~5 min for one).
  - sEMG depends on electrode placement and skin condition; flex sensors drift.
  - Most designs remain prototypes; affordability and size adaptability are open.

#### Device Papers and Field Studies

- **Alicea et al. 2021:** "transmission backlash remains a major problem in soft, wearable exosuits". Glove torque saturates above ~15 N. Cites ~450 g as a limit for mass on the hand. Donning ~5 min with assistance, with mild pressure marks. ([PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/))
- **Bagneschi et al. 2023:** conventional soft exoskeletons suffer slippage, and tendons detach from the palm into the grasping workspace, "worsened by the high tendon forces required". A dorsum-embedded actuator makes the hand "more cumbersome". Ring tips can collide at full closure, limiting closure. Grasp/motor force ratio only 37%. ([Paper](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf))
- **Hand bulk:** a later paper notes that the Bagneschi embedded actuator adds bulk and reduces dexterity in tight spaces [snippet]. ([Canterbury Christ Church Univ.](https://pure.canterbury.ac.uk/ws/portalfiles/portal/18174357/Camery%20Ready-CC-087-Tendon%20Driven%20Assistive%20hand%20for%20Mirror%20Based%20Robotic%20Therapy.pdf))
- **Palm contact:** a 2023 IEEE paper found that low friction between the object and the TPU parts of the soft exoskeleton impeded firm grasping (a palm-contact/coverage issue) [snippet]. ([IEEE Xplore 10122623](https://ieeexplore.ieee.org/document/10122623/))
- **Routing complexity:** cable-driven gloves "often require complex routing and introduce friction and backlash, limiting scalability and ease of personalization" [snippet; 2026 arXiv]. ([arXiv 2607.07968](https://arxiv.org/pdf/2607.07968))
- **Holding endurance and power:** the 2025 MR-clutch paper cites the limited output force and high power draw of motor-driven hand exoskeletons, and targets grip endurance and carrying tasks. ([arXiv 2503.15915](https://arxiv.org/abs/2503.15915)) RoboGlove lowered holding current to avoid overheating. ([NTRS 20150010420](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf))
- **Field evidence:** Ironhand showed minor or no EMG reductions in welding and grip- and sex-dependent effects in assembly. The earlier ADL evaluation found slower functional task performance. ([PubMed 41674148](https://pubmed.ncbi.nlm.nih.gov/41674148/), [PubMed 35694945](https://pubmed.ncbi.nlm.nih.gov/35694945/), [ResearchGate](https://www.researchgate.net/publication/309092788_Preliminary_Evaluation_of_a_Wearable_Soft-Robotic_Glove_Supporting_Grip_Strength_in_ADL))
- **Stroke:** for severely paralyzed patients, soft robotic gloves mainly give passive assistance and struggle to promote active muscle engagement. FES pairing is being explored (2026 review). ([*Biomimetics* 11(2):104](https://www.mdpi.com/2313-7673/11/2/104))

### Estimates

*Own calculations, not measurements.*

Problems the design addresses directly:

- **Mass on the hand:** no palm plate or caps; motors on the forearm.
- **Palm coverage and sensory feedback:** palm left bare.
- **Holding endurance and motor heating:** zero-power lock.
- **Tendon bow-stringing:** lateral twin tendons, as Exo-Glove and Bagneschi showed.

Unaddressed risks to plan for:

- Bowden friction and efficiency with N20 motors
- Fail-safe release of a locked grip
- Ring migration under 25 N per finger
- An honest measurement of donning time

Suggested evaluation metrics, aligned with the review frameworks:

| Metric | Target or comparison |
|---|---|
| Added force per finger (N) | |
| Load held at 0 W (kg), and for how long | |
| Mass on hand (g) | 200–450 g tolerated |
| Runtime (h) | 6 h |
| Donning time (min) | |
| EMG reduction in a carry task | |

### Open Questions

- Not found: a 2023–2026 review dedicated to **industrial grip-augmentation** gloves (as opposed to rehabilitation/SCI). Most reviews focus on rehab.
- The 2022 SCI narrative review (PMC9245887) and newer 2024–2026 soft-glove reviews were not read in full.
- No source quantified sensory loss from palm coverage in powered gloves. The claim that palm coverage reduces sensation rests on design rationale (Exo-Glove Poly II "palm free"), not measurement.

## References

### Papers

- Diftler et al., **NTRS 20150010420** (RoboGlove design paper), *NASA NTRS*. [[Paper]](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf)
- **NTRS 20140005956**, *NASA NTRS*. [[Paper]](https://ntrs.nasa.gov/api/citations/20140005956/downloads/20140005956.pdf?attachment=true)
- **Review of active hand exoskeletons**, *Robotics* 10(1):40, 2021. [[Paper]](https://www.mdpi.com/2218-6581/10/1/40)
- Chu and Patterson, **PMC5816520**, *JNER* 15:9, 2018. [[Paper]](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5816520/)
- **PubMed 41674148** (in-field automotive manual-weld study). [[Paper]](https://pubmed.ncbi.nlm.nih.gov/41674148/)
- **PubMed 35694945** (industrial assembly grips), 2022. [[Paper]](https://pubmed.ncbi.nlm.nih.gov/35694945/)
- **Preliminary Evaluation of a Wearable Soft-Robotic Glove Supporting Grip Strength in ADL**, c. 2016. [[Paper]](https://www.researchgate.net/publication/309092788_Preliminary_Evaluation_of_a_Wearable_Soft-Robotic_Glove_Supporting_Grip_Strength_in_ADL)
- In, Kang, Sin, Cho, **Exo-Glove: A Wearable Robot for the Hand with a Soft Tendon Routing System**, *IEEE RAM*, 2015. [[Paper]](https://www.researchgate.net/publication/273474861_Exo-Glove_A_Wearable_Robot_for_the_Hand_with_a_Soft_Tendon_Routing_System)
- Kang, Choi, Lee, Cho, **Exo-Glove Poly II: A Polymer-Based Soft Wearable Robot for the Hand with a Tendon-Driven Actuation System**, *Soft Robotics* 6(2):214-227, 2019. [[DOI]](https://dx.doi.org/10.1089/soro.2018.0006) [[ResearchGate]](https://www.researchgate.net/publication/329791201_Exo-Glove_Poly_II_A_Polymer-Based_Soft_Wearable_Robot_for_the_Hand_with_a_Tendon-Driven_Actuation_System) [[Sejong listing]](https://sejong.elsevierpure.com/en/publications/exo-glove-poly-ii-a-polymer-based-soft-wearable-robot-for-the-han/)
- **Topology-optimized Exo-Glove Poly II**, *Advanced Intelligent Systems*, 2026. [[Paper]](https://advanced.onlinelibrary.wiley.com/doi/10.1002/aisy.202500411)
- Bagneschi, Chiaradia, Righi, Del Popolo, Frisoli, Leonardis, **A Soft Hand Exoskeleton With a Novel Tendon Layout to Improve Stable Wearing in Grasping Assistance**, *IEEE Trans. Haptics*, 2023. [[Paper]](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) [[IEEE Xplore]](https://ieeexplore.ieee.org/document/10122623/)
- Bützer, Lambercy, Arata, Gassert, **Tenoexo**, *Soft Robotics*, 2021. [[Paper]](https://journals.sagepub.com/doi/full/10.1089/soro.2019.0135)
- **Tenoexo follow-up**, *Sensors*, 2021. [[Paper]](https://www.mdpi.com/1424-8220/21/20/6900)
- **Mixed methods usability evaluation of an assistive wearable robotic hand orthosis for people with spinal cord injury**. [[Paper]](https://www.researchgate.net/publication/376165411_Mixed_methods_usability_evaluation_of_an_assistive_wearable_robotic_hand_orthosis_for_people_with_spinal_cord_injury)
- **Aalborg biomimetic tendon glove**, *Sensors* 23(4):2272, 2023. [[Paper]](https://www.mdpi.com/1424-8220/23/4/2272)
- **Aalborg PhD thesis**. [[Thesis]](https://vbn.aau.dk/ws/portalfiles/portal/561786178/PHD_MMHMA.pdf)
- Popov, Gaponov, Ryu, **Portable Exoskeleton Glove With Soft Structure for Hand Assistance in ADL**, *IEEE/ASME TMech* 22:865-875, 2017. [[Record]](https://iris.kaist.ac.kr/publication/portable-exoskeleton-glove-with-soft-structure-for-hand-assistance-in-activities-of-daily-living/)
- Popov et al., **Workshop paper (cable-driven soft exoskeleton)**, 2014. [[Paper]](https://www.eecs.northwestern.edu/~argall/14rar/submissions/popov.pdf)
- Alicea, Xiloyannis, Chiaradia, Barsotti, Frisoli, Masia, **PMC10936321** (synergy-based glove), *Wearable Technologies*, 2021. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- Tran et al., **FLEXotendon Glove-III**, *IEEE TMech*, 2022. [[Paper]](https://ieeexplore.ieee.org/document/9560993/)
- **On the Development of Adaptive Tendon-Driven Wearable Exo-Gloves for Grasping Capabilities Enhancement** (New Dexterity). [[academia.edu]](https://www.academia.edu/42712846/On_the_Development_of_Adaptive_Tendon_Driven_Wearable_Exo_Gloves_for_Grasping_Capabilities_Enhancement) [[ResearchGate]](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement)
- **Ergonomic, Customizable Soft Robotic Glove** (SSSA/EPFL), *arXiv* 2604.00768, 2026. [[Paper]](https://arxiv.org/abs/2604.00768)
- Xiloyannis et al., **Modelling and Design of a Synergy-based Actuator for a Tendon-driven Soft Robotic Glove**, c. 2016. [[NTU PDF]](https://dr.ntu.edu.sg/server/api/core/bitstreams/a41193a5-53f3-4b1f-8b87-35e4f9d63e63/content) [[ResearchGate]](https://www.researchgate.net/publication/305331320_Modelling_and_Design_of_a_Synergy-based_Actuator_for_a_Tendon-driven_Soft_Robotic_Glove)
- Li et al., **Magnetorheological-clutch hand exoskeleton for grip endurance**, *arXiv* 2503.15915, 2025. [[Paper]](https://arxiv.org/abs/2503.15915)
- **SMA stepper drive for a hand exoskeleton**, *IEEE EMBC*, 2025. [[Paper]](https://doi.org/10.1109/embc58623.2025.11253159)
- **Development and assessment of a hand assist device: GRIPIT**. [[Paper]](https://www.researchgate.net/publication/313863277_Development_and_assessment_of_a_hand_assist_device_GRIPIT)
- **McMaster thesis (locking exoskeleton glove)**, 2010. [[Thesis]](https://macsphere.mcmaster.ca/bitstream/11375/14465/1/fulltext.pdf)
- **A Soft Tendon-Driven Robotic Glove: Preliminary Evaluation**, *ICNR*, 2018. [[Paper]](https://www.researchgate.net/publication/327307386_A_Soft_Tendon-Driven_Robotic_Glove_Preliminary_Evaluation)
- **Tendon Driven Assistive Hand for Mirror Based Robotic Therapy**, Canterbury Christ Church Univ. [[Paper]](https://pure.canterbury.ac.uk/ws/portalfiles/portal/18174357/Camery%20Ready-CC-087-Tendon%20Driven%20Assistive%20hand%20for%20Mirror%20Based%20Robotic%20Therapy.pdf)
- **arXiv 2607.07968**, 2026. [[Paper]](https://arxiv.org/pdf/2607.07968)
- **Soft robotic gloves review (stroke)**, *Biomimetics* 11(2):104, 2026. [[Paper]](https://www.mdpi.com/2313-7673/11/2/104)

### Patents

- **US8255079B2** (GM + NASA). [[Patent]](https://patents.google.com/patent/US8255079B2/en)
- **US9750290B2**, Passive mechanical exoskeleton to reduce hand fatigue. [[Patent]](https://patents.google.com/patent/US9750290B2/en)
- **US20170071272A1**, Passive mechanical exoskeleton to reduce hand fatigue. [[Patent]](https://patents.google.com/patent/US20170071272A1/en)
- **US8849453B2** (GM). [[Patent]](https://patents.google.com/patent/US8849453B2/en)
- **US20130219585A1** (GM). [[Patent]](https://patents.google.com/patent/US20130219585A1/en)
- **WO2017062755A1** (wearable hand orthotic). [[Patent]](https://patents.google.com/patent/WO2017062755A1/en)
- **US12017346**, Articulated actuated finger with self-locking joints. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12017346)

### Datasheets and Manuals

- Bioservo, **Ironhand A1/A2 user manual**, 2024. [[Manual]](https://www.bioservo.com/assets/documents/Ironhand_A1_REV08_EN.pdf)
- Bioservo, **Carbonhand C0 manual**. [[Manual]](https://www.bioservo.com/assets/documents/Carbonhand-2_Rev09_ENG.pdf)
- Bioservo, **Carbonhand manual Rev2**. [[Manual]](https://www.bioservo.com/assets/documents/Carbonhand_EN_Rev2.pdf)
- Myomo, **MyoPro 2 General FAQs**, 2026. [[FAQ]](https://myomo.com/wp-content/uploads/2026/07/28671-Rev-003-MyoPro-2-General-FAQs.pdf)
- Myomo, **MyoPro 2x user manual**. [[Manual]](https://myomo.com/wp-content/uploads/2026/03/30159-Rev-003-User-Manual-All-MyoPro-2x-Models.pdf)

### Other

- **Bioservo press release** (Carbonhand). [[Link]](https://www.bioservo.com/press-releases/bioservo-technologies-ab-publ-releases-a-new-version-of-its-popular-bionic-healthcare-glove-carbonhand-and-the-carbonhand-app)
- **New Equipment Digest listing** (Ironhand 2.0). [[Link]](https://www.newequipment.com/product-directory/safety/ergonomics/exoskeletons/product/55121676/72880-bioservo-technologies-ironhand-20)
- **exoskelette.com** (Ironhand 2.0). [[Link]](https://www.exoskelette.com/en/exoskeletons/bio-servo-ironhand-2-0/)
- **ASME** (Ironhand price). [[Link]](https://asme.org/topics-resources/content/soft-robotic-glove-boosts-workers-grip)
- **Fortune**, 2016-07-06. [[Link]](https://fortune.com/2016/07/06/general-motors-nasa-robot-hand-bioservo/)
- **PR Newswire** (GM and NASA partnership). [[Link]](https://prnewswire.com/news-releases/gm-nasa-space-robot-partnership-brings-power-glove-to-life-585821781.html)
- **Notebookcheck** (Carbonhand US sales). [[Link]](https://www.notebookcheck.net/Bioservo-opens-sales-of-Carbonhand-assistive-grip-strengthening-robotic-glove-to-everyone-in-the-US.872673.0.html)
- **New Atlas** (Carbonhand US). [[Link]](https://newatlas.com/health-wellbeing/bioservo-carbonhand-us/)
- **Wevolver Exo-Glove spec**. [[Link]](https://www.wevolver.com/specs/exo.glove)
- **ETH RELab project page**. [[Link]](https://relab.ethz.ch/research/current-research-projects/robotic-hand-orthosis-for-therapy-and-assistance-in-activities-of-daily-living.html)
- **ETH RELab news** (ETH Globe). [[Link]](https://relab.ethz.ch/relab-channel/2020/03/tenoexo-on-eth-globe-magazine.html)
- **igus case study**. [[Link]](https://www.igus.eu/info/3d-printing-application-exoskeleton)
- **GitHub: Body-Powered Exoskeleton Glove** (New Dexterity). [[Link]](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
- **CORDIS project 872922** (Nuada). [[Link]](https://cordis.europa.eu/project/id/872922)
- **Rehabmart listing** (Nuada). [[Link]](https://www.rehabmart.com/product/nuada-exo-glove-58711.html)
- **TechCrunch**, 2017. [[Link]](https://techcrunch.com/2017/09/18/the-nuada-smart-glove-gives-your-hand-bionic-powers)
- **ODT Magazine**, 2022. [[Link]](https://www.odtmag.com/contents/view_breaking-news/2022-01-07/myomo-releases-myopro-2-powered-brace/)
