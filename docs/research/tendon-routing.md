# Tendon Routing

How a tendon's path over the hand sets joint torque, grip force, comfort and friction in tendon-driven soft gloves: dorsal and lateral routing, twin tendons and capless anchoring. MCP is the knuckle, PIP the middle joint and DIP the end joint. Literature notes, collected on 21 December 2026.

## Contents

- [TL;DR](#tldr)
- [Moment Arms](#moment-arms)
- [Tension per Newton of Grip](#tension-per-newton-of-grip)
- [Twin and Lateral Tendons](#twin-and-lateral-tendons)
- [Driving the Knuckle](#driving-the-knuckle)
- [Anchoring Without Fingertip Caps](#anchoring-without-fingertip-caps)
- [Friction at Guides](#friction-at-guides)
- [Sharing Force Between Fingers](#sharing-force-between-fingers)
- [References](#references)

## TL;DR

- **Lateral moment arms are short near extension.** Eyelets 4–5 mm below the joint axis start at roughly one-third to one-half of the anatomical arm at PIP and MCP. The human FDP arm is about 15 / 11 / 8 mm at MCP / PIP / DIP.
- **Soft gloves lose most tendon force.** Measured gloves deliver only about 16–37% of tendon (or motor-side) force as grasp force, or 2.7–6 N of tension per newton.
- **Twin lateral tendons are established.** The main documented risk is side-to-side tension imbalance, which produces unwanted ab/adduction.
- **MCP flexion needs a palmar path.** The tendon segment crossing the MCP must run palmar to the MCP axis, set by a guide fixed to the hand frame.
- **Capless anchoring is largely unvalidated.** Circumferential compression is painful at about 20–42 kPa (healthy) or 10–18 kPa (patients).
- **Friction is a first-order problem.** One routing showed up to 63% positional hysteresis loss. Reported friction coefficients span 0.04 to 0.65.
- **Underactuation measurably evens out finger force.** One routing change cut the index–middle fingertip force difference from 3.85 N to 1.97 N at a 20 N total.

## Moment Arms

Moment arms at MCP / PIP / DIP: human anatomy compared with palmar, lateral and dorsal glove routings. Published glove papers almost never report moment arms in mm for lateral routing, so the evidence here is thin.

### Human Anatomy

Index finger, cadaver, excursion method, n = 6 hands (Franko et al., J Biomech 2011). FDS does not cross the DIP.

| Muscle | MCP (mm) | PIP (mm) | DIP (mm) | Source |
|---|---|---|---|---|
| FDP | 15.48 ± 1.52 | 10.71 ± 0.34 | 7.71 ± 0.78 | [Franko et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3124620) |
| FDS | 16.78 ± 1.65 | 9.07 ± 0.45 | n/a | [Franko et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3124620) |

- **Classic reference:** An et al. 1983 (J Biomech 16:419–425) established the excursion method (moment arm = d(excursion)/d(angle)). See the [An et al. 1983 record](https://scilit.com/publications/e0618aa6ef1ce00e367f87cebb900d3b).
- **Joint-moment ratios,** as quoted by [Lee, Landers & Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326): normalized FDP DIP:PIP:MCP = 18:35:47, EDC −13:−24:−61. Torque therefore increases toward the proximal joints.

### Palmar-Routed Exotendons

BiomHED glove, measured on the device by excursion, n = 5. Positive values flex, negative values extend.

| Exotendon | DIP (mm) | PIP (mm) | MCP (mm) | Source |
|---|---|---|---|---|
| FDP-like | +6.0 (1.2) | +14.3 (1.1) | +21.0 (1.6) | [Lee, Landers & Park, IEEE TNSRE 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326) |
| EDC-like (dorsal) | −5.4 | −6.1 | −9.4 | [Lee, Landers & Park, IEEE TNSRE 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326) |
| Interossei-like (palmar at MCP, dorsal at IP joints) | −3.4 | −0.8 | +16.9 (7.2) | [Lee, Landers & Park, IEEE TNSRE 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326) |

The interossei-like exotendon flexes the MCP while slightly extending the IP joints.

### Dorsal and Lateral Routings

- **Dorsal (extension) arm set by spacer thickness:** a soft glove adjusts the MCP extension moment arm between 14 mm and 24 mm by changing the thickness of the strap anchor on the back of the hand. The paper's text and figure caption disagree on which way the change went. [Lee & Park, Biomimetics 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Lateral (radial/ulnar) routing exists, with no mm moment arms reported:** Abdelhafiz et al. 2023 route the flexion exotendon along the ulnar and radial sides of the finger through bead guides (1.5 mm hole, 3 mm OD) with 0.3 mm wire. The tendon wraps the dorsum of the middle phalanx and the distal tip, going around the finger twice as a compound pulley. [Abdelhafiz et al., Sensors 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Exo-Glove (SNU):** the flexor passes each finger twice, once on each side (the "dual" sections 1 and 2 per finger). The 2025 paper notes that joint torque "highly depends on the moment arm" but gives no mm values. [Kim, Jeong & Cho, RA-L 2025 (Dual-Tendon Routing)](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Exo-Glove 2015** (from search summary only; full text blocked, HTTP 403): the original Exo-Glove used inextensible fabric straps so that tendon moment arms stay constant. A closed tendon path keeps the tendon from slipping off its route. [In, Kang, Sin & Cho, IEEE RAM 2015 (nxtbook)](https://nxtbook.com/nxtbooks/ieee/roboticsautomation_march2015/index.php?startid=99); [bibliographic record](https://researchr.org/publication/InKSC15/bibtex)

### Changes With Deformation and Posture

- **Glove deformation shrinks moment arms:** unwanted deformation of the soft structure "induces inaccurate posture by reducing the tendon moment arm." [Kim et al., Exo-Glove Shell, Soft Robotics 2024/25](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf)
- **Moment arms vary with posture:** tendon pull length versus joint angle is nonlinear because the flexor moment arm changes with finger posture. [In et al., IEEE/ASME TMech 2017 (slack-enabling tendon drive)](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)

## Tension per Newton of Grip

Tendon tension needed per newton of fingertip or grasp force, with force-transmission measurements.

- Measured soft gloves deliver only about 16–37% of tendon (or motor-side) force as grasp force. They need roughly 2.7–6 N of tendon tension per newton of grasp force.
- Palmar or compound-pulley designs reach about 0.7 N fingertip force per N of tendon.
- Reported tendon tensions of 25–70 N are typical for 10–15 N functional grasps.
- A lateral design with 4–5 mm arms should be expected at the poor end of this range unless bowstringing or a 2:1 pulley is used.

### Measured Gloves

| Glove | Routing | Reported results | Source |
|---|---|---|---|
| Bagneschi et al. 2023 | Lateral/side-folded, dorsal actuator | Average grasp force / motor output force: 37%. Maximum assisted grasp 12.8 N and 118.4 mbar on a sensorized bottle. Actuator: 25 N traction (10 mm pulley radius at 9 V), about 1/3 per finger. | [Bagneschi et al., IEEE ToH 2023 (author preprint)](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |
| Abdelhafiz et al. 2023 | Lateral compound pulley | Model: fingertip force = 0.35 × 2 × tendon force, about 0.7 N per N. The 40 N wire limit gives about 28 N maximum fingertip force. ADL target 10–15 N fingertip force. | [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426) |
| Lee & Park 2024 | Palmar flexion cable plus intrinsic cable | Required flexion-cable tension up to 70.2 N (light-tool grasp), intrinsic cable up to 20.4 N. Servos limited to 35 N. Assisted pinch 10.4 N, including the user's voluntary force. | [Lee & Park 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285) |
| Exo-Glove II | Dual tendon | Tension test: tendon pulled until the four glove-side branch tensions summed to 100 N. Fingertip test: flexor pulled until index plus middle fingertip forces summed to 20 N. Flexor stroke in hysteresis tests: 80 mm. | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |
| Exo-Glove Shell (SCI user) | Not stated here | Power grasp 15.16 N with the glove vs. 1.87 N without. Lateral pinch 4.08 N vs. 2.18 N. | [Exo-Glove Shell](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf) |
| Alicea et al. 2021 | Palmar, dorsal-tip anchors | Device torque saturates above about 15 N. Forearm FDS EMG dropped 22.8% in healthy users, with a smaller benefit above 15 N. Tendon tensions not reported in N. | [Alicea et al., Wearable Technologies 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |

- **Comparison with other gloves:** by the Bagneschi authors' estimates, comparable tendon gloves (Exo-Glove, HERO grip glove, Popov et al.) achieve 16–35%.
- **Why tension exceeds fingertip force:** the Bagneschi authors state that, because of finger geometry and tendon placement, "the tendon has to be pulled with a considerably higher loading force" than the fingertip force.
- **Torque-amplified routing** (Lee & Park): one cable end anchored to the palmar structure and the other pulled. It halves the required tension and doubles the stroke.

## Twin and Lateral Tendons

Twisting, ab/adduction torque, ring slip and inter-finger pinching in gloves with two tendons per finger.

- Twin lateral tendons per finger are an established architecture. Exo-Glove, Exo-Glove Poly II, Exo-Glove II, Bagneschi et al. 2023 and Abdelhafiz et al. 2023 all use them.
- The main documented risk is tension imbalance between the two sides of a finger, which SNU calls "torsional balance". Imbalance produces unwanted ab/adduction and deformation of the tendon path.
- Open rings that clench only under load are the main documented benefit.
- Inter-finger pinching is mentioned only qualitatively.

### Findings

- **Torsional-balance metric:** in Exo-Glove II the same tendon runs on both sides of each finger. The authors define I_tor-bal = max(|T1 − T2|, |T3 − T4|), where T1 and T2 are the two branch tensions on one finger. A large side-to-side difference makes "the robot... make unwanted motions such as abduction or adduction" and "can cause significant failure by applying deformation at the tendon path." [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Open rings with two parallel tendons:** Exo-Glove and Exo-Glove Poly II introduced open-ring supports around the finger with "two parallel pulling tendons," which "tighten... the soft supports around fingers only when the tendon transmission is loaded." Bagneschi adopted this with two parallel flexion and two parallel extension tendons per finger, for stability, comfort and relaxed clenching when unloaded. [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Bagneschi open rings** ([Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)):
  - TPU 95A, ID 19 mm, 1.6 mm radial × 3 mm axial.
  - Deliberately compliant laterally (to fit finger diameters) and stiff vertically (to carry tendon loads).
  - PTFE tubes embedded at the ring tips and mid-ring where the tendons run.
  - FEM peak ring stress 4.6 MPa under an overestimated 10 N load (TPU yield 8.6 MPa).
  - Ring positions "were observed stable during the repeated closing-opening cycles."
  - At full closure the lower tips of adjacent rings on the same finger "might come in contact one each other, eventually limiting the maximum hand closure."
- **Ring or router tilt is a recognized failure mode:** Exo-Glove Shell includes a dedicated experiment measuring "how much the router tilts against the finger when repeating the flexion/extension." Its metal router was designed for anchoring ability. [Exo-Glove Shell](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf)
- **Guides slip on soft fabric:** in the lateral bead-guide glove, the soft fabric made keeping guides in place under load "a challenge." [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Collisions between fingers:** a hand-exoskeleton requirements review notes that "lateral-placed devices may collide between fingers when MCP abduction/adduction is allowed." Interface forces should be perpendicular to the phalanx because "tangential forces might cause finger connections to slip from the finger." [Design requirements of generic hand exoskeletons, arXiv 1911.06408](https://arxiv.org/pdf/1911.06408)
- **Modeling assumption:** the Exo-Glove II model explicitly neglects ab/adduction ("assume that the fingers perform only flexion/extension motions"). [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)

## Driving the Knuckle

Whether a dorsum-origin tendon through web-space eyelets can flex the MCP, and what joint torque and finger trajectory result.

- Yes, but only if the tendon segment crossing the MCP runs palmar to the MCP axis, and the guide that sets it is fixed to the hand (metacarpal) frame.
- Precedents (BiomHED interossei-like exotendon, Lee & Park's intrinsic cable, Bagneschi's routing folded around the hand) all achieve MCP flexion by bringing the tendon palmar of the MCP on a hand-fixed structure.
- A web-space band that rides on the proximal-phalanx bases, or is pulled dorsally by tension, can give a near-zero or even extension moment at the MCP.
- Near-equal moment arms at the three joints, plus the stiffest joint at the MCP, predict a distal-first "curl/hook" trajectory.

### Findings

- **MCP flexion from a palmar-of-MCP lateral path:** BiomHED's interossei-like exotendon produces +16.9 (7.2) mm of MCP flexion moment arm with slight IP extension. It produces "small extension moments at DIP and PIP but larger flexion at MCP." [Lee, Landers & Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)
- **Intrinsic-style cable:** Lee & Park's intrinsic cable starts on the dorsal side of the PIP and runs beside the proximal phalanx toward the palm. It flexes the MCP and extends the PIP. [Lee & Park 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Dorsal actuator with routing folded around the hand:** Bagneschi et al. separate the transmission branches at the palm and fold them around the sides of the hand to reach the actuator on the dorsum. This "adds clenching forces," keeps the palm plate and tendons close to the hand, and reduces slippage. The design does use a semi-rigid ABS palm plate to guide the PTFE sheaths. [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)

| Palm-plate displacement (p < 0.001) | Conventional routing | Folded routing | Source |
|---|---|---|---|
| Tangential | 2 to −5 mm | 1 to 2 mm | [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |
| Normal | −1 to −0.5 mm (plate lifting off) | +0.5 to +1.5 mm (tightening) | [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |

- **MCP location:** the surface markings of the index, long and ring MCP joints lie along the distal palmar crease. The finger web spaces are distal to this crease. [Hand Surgery Resource, surface anatomy](https://www.handsurgeryresource.net/surface-anatomy)
- **The MCP is the stiffest joint passively:** linearized extension passive stiffness is reported as DIP 1.1, PIP 5.2, MCP 7.4 "Nmm/rad". The unit as printed looks implausibly small and may be per-degree. [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Natural flexion coupling targets:** θDIP = 0.65·θPIP and θMCP = 1.05·θPIP. With the DIP blocked, the lateral compound-pulley glove reached PIP 62 ± 4° and MCP 79 ± 4°. [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **The MCP is most sensitive to antagonist pre-tension and friction** ([In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)). Exo-Glove extension coverage:

  | Flexor pre-tension | MCP | PIP | DIP |
  |---|---|---|---|
  | 0.2 N | 37% | 88% | 80% |
  | 1 N | 14% | 54% | 35% |

- **Torque distribution sets posture** ([Lee, Landers & Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)): loading BiomHED's FDP-like exotendon alone produced concurrent flexion of all three joints. DIP:PIP:MCP angle-per-force ratios were 33:40:26 in controls. Stroke survivors reached about 42° PIP and 35° MCP mid-range.
- **The opposite failure is also documented:** when the MCP moment arm is large relative to the extension assist, "the MCP tends to flex before the PIP reaches 50°." The suggested fix is to increase the MCP extension moment arm. [Lee & Park 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Joint closing order by stiffness grading** (robot hand, not a glove; search summary only): a softer MCP return spring than the distal springs makes the MCP close first, then PIP and DIP. [Aero Hand Open, arXiv 2608.28578](https://arxiv.org/pdf/2608.28578)

## Anchoring Without Fingertip Caps

Anchor methods, ring migration and slip, and limits on skin shear and pressure.

- Almost every reviewed glove anchors at the fingertip with thimbles, wraps around the distal tip, or uses dorsal-tip or fingertip metal anchors. Capless ring anchoring is therefore largely unvalidated.
- Even with thimbles, users report the tendon load as "highly perceivable" at the fingertips.
- Published skin limits: finger pressure-pain threshold above 0.4 MPa (acute, small probe), painful circumferential compression at about 20–42 kPa (healthy) or 10–18 kPa (patients), and sustained pre-tension linked to pressure-sore risk.

### Anchor Methods in the Literature

| Glove | Anchor | Source |
|---|---|---|
| Bagneschi | TPU thimble with screw terminals for tendon length adjustment, plus open rings | [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |
| Alicea | Tendons anchored "to the dorsal tips of the thumb, index, and middle fingers" | [Alicea et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |
| Abdelhafiz | Tendon wraps the distal phalanx tip; Bowden-sheath pieces where it wraps each phalanx; non-stretch fabric sewn on each phalanx | [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426) |
| Lee & Park | Palmar flexion cable "anchored to each phalanx" | [Lee & Park 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285) |
| Liarokapis group body-powered glove | Tendon ends on a stainless-steel structure at each fingertip | [New Dexterity GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove) |
| Exo-Glove II | Flexor's fixed end on the thumb fixation unit, which "can sufficiently support reaction force applied by the tension" | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |

### Comfort and Skin Limits

- **Users feel the load at the fingertips:** subjects "reported forces applied by tendons were highly perceivable especially along the axial finger direction and at the fingertips." [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
  - The authors call for "a different and more compliant design for the thimbles."
  - They expect that in prolonged use the maximum grasp force "might be imposed by the comfort of the user rather than by the dimensions of the actuators."
  - Low friction of TPU thimbles also compromised firm grasping.
- **Ring-on-phalanx contact pressure, Bagneschi FEM** ([Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)):
  - Load case: 4.16 N per tendon on the first proximal ring; soft tissue modeled at 70 kPa, bone 11.5 GPa.
  - Peak skin contact pressure "below 0.15 MPa."
  - Compared against finger pressure-pain thresholds "above 0.4 MPa" (Brennum et al., Pain 1989).
  - The FEM shows a portion of the ring slipping on the skin under load.
  - Measured palm-plate interface pressure: up to 154 mbar (15.4 kPa) on the index side and 59 mbar (5.9 kPa) on the little-finger side.
- **Circumferential compression limits** (cuff algometry systematic review; read only through a search-engine summary because the PubMed page was cookie-blocked). Sources: [Kermavnar et al. 2018 (PubMed 29412078)](https://www.pubmed.gov/29412078/); [patient-population review, Univ. Limerick](https://pure.ul.ie/en/publications/cuff-pressure-algometry-in-patients-with-chronic-pain-as-guidance/)

  | Population | Painful | Unbearable |
  |---|---|---|
  | Healthy subjects | about 20–42 kPa | about 34–84 kPa |
  | Patient populations | about 10–18 kPa | can be below 25 kPa |

- **Pre-tension and skin:** "pre-tensioning leads to continuous pressure on the skin and the joints, which can cause injuries such as pressure sores and arthritis." [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Clinical marks:** an SCI patient using a palmar-routed tendon glove had "mild and localized pressure marks on his hand due to the fit of the glove." [Alicea et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- **Slip mechanism:** tangential interface forces cause finger attachments to slip, so forces should be applied perpendicular to the phalanx. [arXiv 1911.06408](https://arxiv.org/pdf/1911.06408)

## Friction at Guides

Friction at eyelets and guides (PTFE liners, capstan effect) and bowstringing trade-offs.

- Friction in soft-glove tendon paths follows the capstan law.
- It causes hysteresis (up to 63% positional hysteresis loss), dead zones, uneven tension between fingers and the need for stiffer return springs.
- Changing the routing to reduce wrap cut hysteresis to 28%, and to 4.65% with a soft passive extensor.
- Reported friction coefficients vary by more than an order of magnitude (0.04 to 0.65, depending on the definition and the system). Each design should measure its own.
- Bowstringing raises moment arms and reduces friction at guides, but moves the tendon out of the finger profile.

### Findings

- **No bearings in soft gloves:** "In soft robots, tendon tension induces high friction forces owing to the absence of ball bearings." Pulleys "are difficult to implement in soft wearable robots." Tension change along the route follows the capstan equation. [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **PTFE conduits stand in for pulleys:** wearable robots use PTFE tube conduits as fixed pulleys "due to size limitation." Their friction "was not negligible," and friction "undermines under-actuation efficiency by leading to uneven tension distribution." [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)

**Exo-Glove II routing results.** Measured Bowden-cable friction coefficient: 0.651. The passive extensor is a 0.7 mm PU cord at 0.18 N/mm (minimum needed 0.096 N/mm over 40 mm).

| Routing | Hysteresis loss | Source |
|---|---|---|
| Previous Exo-Glove routing | 63.27% (joint angle returned from 0.49 rad only to 0.31 rad) | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |
| New dual-tendon routing | 27.91% | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |
| New routing plus passive extensor | 4.65% | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |

**Materials and friction values.**

| System | Details | Source |
|---|---|---|
| Bagneschi | PTFE tubes in TPU rings where tendons pass. Tendon stiffness 0.15 N/mm per meter of length; index branch about 20 cm. At maximum load each tendon stretched about 23 mm, giving useful inter-finger compliance. | [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) |
| Alicea | 0.5 mm braided Dyneema in 1.5 mm ID PTFE tubing inside 4 mm helical Bowden sheaths. Friction "increased under increased loading," with a dead zone at load onset and unload. | [Alicea et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/) |
| Cable-driven exosuit model | Adopted μ = 0.04 for cable–sheath friction in the capstan equation, based on prior Bowden studies (from search summary). A much lower model value than the measured 0.651. | [Sensorless model-based tension control for a cable-driven exosuit, Wearable Technologies](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/05655EA5E1B685824928A869172A4041/S2631717624000215a.pdf/sensorless-model-based-tension-control-for-a-cable-driven-exosuit.pdf) |

- **Pre-tension increases friction:** pre-tension "induces a friction force along the tendon route that increases the level of resistance to movement." [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Wrist rotation:** wrist motion can disturb finger actuation when the Bowden insertion point is near the wrist. A dorsal sheath stop or actuator avoids this. [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)

## Sharing Force Between Fingers

Whiffletree, differential and floating-pulley distribution between fingers or between two branches.

- Underactuated tendon routings are standard in soft gloves because adaptive finger closure adds contact points and grasp stability.
- They can use fixed PTFE "pulleys" on the glove, differentials or movable pulleys at the actuator, or spring-loaded whiffletrees.
- Measured benefits: index–middle fingertip-force imbalance cut from 3.85 N to 1.97 N (19.25% → 9.85% of a 20 N total), and up to 75 mm of fingertip-position difference absorbed when one finger is blocked.
- Friction and tendon stretch are the main limits.

### Underactuated Routing Types

Grouping from the 2025 SNU paper ([Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)):

| Type | Description | Trade-off | Source |
|---|---|---|---|
| UTR-M | Movable pulleys | Needs pulley travel; "has not been used in hand wearable robots." | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |
| UTR-F | Fixed PTFE-conduit pulleys on the glove (also called soft tendon routing or adaptive synergy) | Non-negligible friction | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |
| UTR-S | Differentials or movable pulleys at the remote actuator (e.g. Gerez et al. 2019) | Long-tendon elongation causes hysteresis, dead zones and reduced stiffness | [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |

### Findings

- **Why underactuate:** adaptive motion "increases the number of contact points and, therefore, allows a more stable grasp by enhancing force closure" (citing Birglen & Gosselin 2006). [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Measured benefit of better routing (Exo-Glove II):** [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
  - Index–middle fingertip force difference at a 20 N total: 3.85 N (SD 0.14) with the previous routing vs. 1.97 N (SD 0.11) with the new one (p < 0.01).
  - Hysteresis loss: 63.27% → 27.91%.
  - The routing also allowed a passive extensor and a compact tension sensor at the glove.
- **Exo-Glove differential:** the index and middle flexors "form a differential mechanism so that the index and middle fingers can flex adaptively to the shape of the grasped object." [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Spring-loaded whiffletree (Liarokapis group body-powered exo-glove):** [New Dexterity GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
  - The whiffletree "distributes grasping force evenly among the participating fingers," combined with a ratchet clutch and a linear ratchet that locks tension.
  - UHMWPE tendons, fingertip stainless anchors.
  - Under 400 g, under 100 USD, 0.87 mm length-adjustment precision.
- **Related Gerez & Liarokapis papers** (search summaries only): [researchr: Gerez & Liarokapis 2019](https://researchr.org/publication/GerezL19)
  - RA-L 2019 adaptive, tendon-driven exo-gloves: body-powered 335 g / $92, motorized 562 g / $369.
  - EMBC 2019: "four-output differential mechanism" glove tested with fingertip-force and tendon-tension experiments.
- **Bagneschi 1-DoF multi-groove pulley (no explicit differential):** [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
  - Flexion groove diameters: 10.5 / 11.2 / 12.2 mm for thumb, index and middle, sized to each finger's stroke.
  - Inter-finger compliance came from glove softness and tendon stretch. With the middle finger blocked, the index still traveled about 80 mm vs. about 20 mm, a 75 mm fingertip difference at maximum load.
  - The blocked finger produced 2.5 N at 50% voltage.
- **Unequal force on purpose:** routing the tendon from one finger to another through a Bowden cable creates large deliberate tension differences and sequential motion, useful for lateral pinch (high thumb force). [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Three fixed pulleys:** this routing gives the highest force transmission ratio but the most friction. GRIPIT, a manually pulled glove, used it. [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)

## References

### Papers

- **Franko et al. 2011** (PMC3124620), *J Biomech*, 2011. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC3124620)
- **An et al. 1983 record**, *J Biomech* 16:419–425, 1983. [[Record]](https://scilit.com/publications/e0618aa6ef1ce00e367f87cebb900d3b)
- **Lee, Landers & Park 2014** (PMC4096326), *IEEE TNSRE*, 2014. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)
- **Lee & Park 2024** (PMC10968285), *Biomimetics*, 2024. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Abdelhafiz et al. 2023** (PMC9960426), *Sensors*, 2023. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- Kim, Jeong & Cho, **Dual-Tendon Routing**, *RA-L*, 2025. [[Paper]](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- In, Kang, Sin & Cho, **Exo-Glove**, *IEEE RAM*, 2015. [[Paper]](https://nxtbook.com/nxtbooks/ieee/roboticsautomation_march2015/index.php?startid=99) [[Record]](https://researchr.org/publication/InKSC15/bibtex)
- Kim et al., **Exo-Glove Shell**, *Soft Robotics*, 2024/25. [[Paper]](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf)
- In et al., **Slack-enabling tendon drive**, *IEEE/ASME TMech*, 2017. [[Paper]](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- Bagneschi et al., **A Soft Hand Exoskeleton With a Novel Tendon Layout to Improve Stable Wearing in Grasping Assistance**, *IEEE ToH* (author preprint), 2023. [[Paper]](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Alicea et al. 2021** (PMC10936321), *Wearable Technologies*, 2021. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- **Design requirements of generic hand exoskeletons**, *arXiv* 1911.06408. [[Paper]](https://arxiv.org/pdf/1911.06408)
- **Aero Hand Open**, *arXiv* 2608.28578 (search summary only). [[Paper]](https://arxiv.org/pdf/2608.28578)
- Brennum et al., cited in Bagneschi et al. 2023, *Pain*, 1989.
- **Kermavnar et al. 2018**, PubMed 29412078. [[Paper]](https://www.pubmed.gov/29412078/)
- **Patient-population cuff pressure algometry review**, *Univ. Limerick*. [[Paper]](https://pure.ul.ie/en/publications/cuff-pressure-algometry-in-patients-with-chronic-pain-as-guidance/)
- **Sensorless model-based tension control for a cable-driven exosuit**, *Wearable Technologies*. [[Paper]](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/05655EA5E1B685824928A869172A4041/S2631717624000215a.pdf/sensorless-model-based-tension-control-for-a-cable-driven-exosuit.pdf)
- **Gerez & Liarokapis 2019**, *RA-L* and *EMBC*, 2019. [[Record]](https://researchr.org/publication/GerezL19)

### Other

- **Hand Surgery Resource, surface anatomy**. [[Page]](https://www.handsurgeryresource.net/surface-anatomy)
- New Dexterity, **Body-Powered Exoskeleton Glove**, GitHub. [[Repository]](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
