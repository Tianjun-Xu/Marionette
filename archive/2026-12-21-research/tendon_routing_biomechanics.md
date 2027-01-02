# Tendon Routing Biomechanics for Tendon-Driven Soft Gloves (dorsal/lateral routing, twin tendons, capless anchoring)

Scope note: the design being evaluated is a dorsal sheath stop, then a floating yoke per finger, then two branches through web-space eyelets on a knuckle band, then lateral eyelets on low rings at mid proximal and mid middle phalanx (about 4–5 mm below the joint axis), ending on a distal-phalanx ring. It has no palm plate and no fingertip caps. "Inference" bullets are my own reasoning or arithmetic from the cited numbers. They are not published results. Some sources were read only through search-engine summaries because the full text could not be opened; each such case is flagged.

## 1. Tendon moment arms (mm) at MCP / PIP / DIP: human anatomy vs. glove routings (palmar, lateral, dorsal)

### Takeaway
The human FDP moment arm is about 15 / 11 / 8 mm at MCP / PIP / DIP. A palmar-routed glove "exotendon" can match or exceed this (about 21 / 14 / 6 mm). Lateral eyelets 4–5 mm below the joint axis start at roughly one-third to one-half of the anatomical arm at PIP and MCP, and they give a near-uniform arm at every joint. Joint torque distribution therefore differs strongly from the biological pattern, where torque increases toward the proximal joints. Published glove papers almost never report moment arms in mm for lateral routing, so the evidence here is thin.

### Cited Findings
- **Human anatomy (cadaver, excursion method):** index FDP moment arm MCP 15.48 ± 1.52 mm, PIP 10.71 ± 0.34 mm, DIP 7.71 ± 0.78 mm. Index FDS: MCP 16.78 ± 1.65 mm, PIP 9.07 ± 0.45 mm; FDS does not cross the DIP. n = 6 hands (Franko et al., J Biomech 2011). — [Franko et al. 2011, PMC3124620](https://pmc.ncbi.nlm.nih.gov/articles/PMC3124620)
- **Classic reference:** An et al. 1983 (J Biomech 16:419–425) established the excursion method (moment arm = d(excursion)/d(angle)). As quoted by Lee et al. 2014, its normalized FDP joint-moment ratio is DIP:PIP:MCP = 18:35:47 and its EDC ratio is −13:−24:−61. Torque therefore increases toward the proximal joints. — [An et al. 1983 record](https://scilit.com/publications/e0618aa6ef1ce00e367f87cebb900d3b); ratios quoted in [Lee, Landers & Park 2014, PMC4096326](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)
- **Palmar-routed glove exotendon (BiomHED, measured on the device by excursion, n = 5):**
  - FDP-like exotendon: DIP +6.0 (1.2) mm, PIP +14.3 (1.1) mm, MCP +21.0 (1.6) mm.
  - EDC-like dorsal exotendon: DIP −5.4, PIP −6.1, MCP −9.4 mm.
  - Interossei-like exotendon, routed palmar to the MCP and dorsal at the IP joints: DIP −3.4, PIP −0.8, MCP +16.9 (7.2) mm. It flexes the MCP while slightly extending the IP joints.
  - Source: [Lee, Landers & Park, IEEE TNSRE 2014, PMC4096326](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)
- **Dorsal (extension) moment arm set by spacer thickness:** a soft glove adjusts the MCP extension moment arm between 14 mm and 24 mm by changing the thickness of the strap anchor on the back of the hand. The paper's text and figure caption disagree on which way the change went. — [Lee & Park, Biomimetics 2024, PMC10968285](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Lateral (radial/ulnar) routing exists, with no mm moment arms reported:** Abdelhafiz et al. 2023 route the flexion exotendon along the ulnar and radial sides of the finger through bead guides (1.5 mm hole, 3 mm OD) with 0.3 mm wire. The tendon wraps the dorsum of the middle phalanx and the distal tip, going around the finger twice as a compound pulley. — [Abdelhafiz et al., Sensors 2023, PMC9960426](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Exo-Glove (SNU):** the flexor passes each finger twice, once on each side (the "dual" sections 1 and 2 per finger). The 2025 paper notes that joint torque "highly depends on the moment arm" but gives no mm values. — [Kim, Jeong & Cho, RA-L 2025 (Dual-Tendon Routing)](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Exo-Glove 2015 (from search summary only; full text blocked, HTTP 403):** the original Exo-Glove used inextensible fabric straps so that tendon moment arms stay constant, and a closed tendon path keeps the tendon from slipping off its route. — [In, Kang, Sin & Cho, IEEE RAM 2015 (nxtbook)](https://nxtbook.com/nxtbooks/ieee/roboticsautomation_march2015/index.php?startid=99); [bibliographic record](https://researchr.org/publication/InKSC15/bibtex)
- **Glove deformation shrinks moment arms:** unwanted deformation of the soft structure "induces inaccurate posture by reducing the tendon moment arm." — [Kim et al., Exo-Glove Shell, Soft Robotics 2024/25](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf)
- **Moment arms vary with posture:** tendon pull length versus joint angle is nonlinear because the flexor moment arm changes with finger posture. — [In et al., IEEE/ASME TMech 2017 (slack-enabling tendon drive)](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)

### Inferences
- **Arm ratios at extension, lateral vs. anatomy:** a lateral eyelet h = 4–5 mm below the axis gives a moment arm of about h at full extension. That is roughly 0.30 of the anatomical FDP arm at MCP (15.5 mm), 0.42 at PIP (10.7 mm) and 0.58 at DIP (7.7 mm). Against a palmar exotendon (21 / 14.3 / 6 mm) the ratios are about 0.21 / 0.31 / 0.75.
- **Uniform arms change the torque pattern:** the result is a roughly 1:1:1 torque distribution across MCP:PIP:DIP. Anatomy gives about 2:1.4:1 (Franko) or 47:35:18 (An), and the palmar exotendon gives about 3.5:2.4:1.
- **Bowstringing increases the arm with flexion (my geometric calculation):** if the tendon runs freely between mid-segment eyelets with no guide at the joint, the effective arm grows as the joint flexes.
  - Assumptions: PIP joint, proximal eyelet 20 mm proximal and distal eyelet 12 mm distal of the joint, both 4.5 mm below the axis.
  - Moment arm vs. PIP angle: 4.5 mm (0°), 8.2 mm (30°), 9.8 mm (45°), 11.1 mm (60°), 12.8 mm (90°).
  - DIP with eyelets 12 mm and 8 mm from the joint: 4.5 mm (0°), 7.8 mm (45°), 9.2 mm (90°).
  - So the low-eyelet design is weakest exactly where grasps start (near extension) and approaches anatomical arms only once the tendon bowstrings away from the finger side.
- **Lateral offset matters too:** each branch sits laterally at roughly half the finger width plus eyelet standoff. That offset, not the 4–5 mm vertical offset, sets the abduction/adduction lever at the MCP (see Q3).

### Gaps
- No paper found reports measured mm moment arms for lateral (side-of-finger) glove routing at any joint. This includes Exo-Glove, Exo-Glove Poly II and Abdelhafiz et al. 2023.
- I could not open the full An et al. 1983 or Brook et al. 1995 tables. A search snippet attributed FDP values of DIP 4.1, PIP 7.9 and MCP 11.1 mm to a Lee & Kamper model, but I could not verify the source, so I did not cite it.
- RoboGlove (NASA/GM) and Bioservo (SEM/Carbonhand/Ironhand) moment arms or routing geometry: not found in this session.

## 2. Tendon tension needed per newton of fingertip / grasp force; force-transmission or efficiency measurements

### Takeaway
Measured soft gloves deliver only about 16–37% of tendon (or motor-side) force as grasp force. Put another way, they need roughly 2.7–6 N of tendon tension per newton of grasp force. Palmar or compound-pulley designs reach about 0.7 N fingertip force per N of tendon. Reported tendon tensions of 25–70 N are typical for 10–15 N functional grasps. A lateral design with 4–5 mm arms should be expected at the poor end of this range unless bowstringing or a 2:1 pulley is used.

### Cited Findings
- **Bagneschi et al. 2023 (lateral/side-folded routing, dorsal actuator):**
  - Average ratio of grasping force to motor output force: 37%.
  - By the authors' estimates, comparable tendon gloves (Exo-Glove, HERO grip glove, Popov et al.) achieve 16–35%.
  - Maximum assisted grasp: 12.8 N and 118.4 mbar on a sensorized bottle.
  - Actuator: 25 N traction (10 mm pulley radius at 9 V), about 1/3 per finger.
  - The authors state that, because of finger geometry and tendon placement, "the tendon has to be pulled with a considerably higher loading force" than the fingertip force.
  - Source: [Bagneschi et al., IEEE ToH 2023 (author preprint)](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Abdelhafiz et al. 2023 (lateral compound-pulley routing):**
  - The paper's model gives fingertip force = 0.35 × 2 × tendon force, about 0.7 N per N.
  - The 40 N wire limit gives about 28 N maximum fingertip force.
  - ADL target: 10–15 N fingertip force, which implies about 14–21 N of tendon tension (this mapping is my arithmetic from their formula).
  - Source: [PMC9960426](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Lee & Park 2024 (palmar flexion cable plus intrinsic cable):**
  - Maximum required flexion-cable tension up to 70.2 N (light-tool grasp); intrinsic cable up to 20.4 N.
  - Servos are limited to 35 N.
  - A "torque-amplified" routing, with one cable end anchored to the palmar structure and the other pulled, halves the required tension and doubles the stroke.
  - Assisted pinch: 10.4 N, including the user's voluntary force.
  - Source: [PMC10968285](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Exo-Glove II (dual-tendon routing):**
  - Tension test: tendon pulled until the four glove-side branch tensions summed to 100 N.
  - Fingertip test: flexor pulled until index plus middle fingertip forces summed to 20 N.
  - Flexor stroke used in hysteresis tests: 80 mm.
  - Source: [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Exo-Glove Shell (SCI user):** power grasp 15.16 N with the glove vs. 1.87 N without; lateral pinch 4.08 N vs. 2.18 N. — [Exo-Glove Shell](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf)
- **Alicea et al. 2021 (palmar routing, dorsal-tip anchors):**
  - Device torque saturates above about 15 N.
  - Forearm FDS EMG dropped 22.8% in healthy users, with a smaller benefit above 15 N.
  - Tendon tensions were not reported in N.
  - Source: [Alicea et al., Wearable Technologies 2021, PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)

### Inferences
- **Static estimate per joint:** T ≈ F × d_j / r_j, where d_j is the perpendicular distance from joint j to the fingertip force line and r_j is the tendon moment arm. The joint with the largest d_j / r_j limits the force.
  - Assumptions: fingertip force normal to the distal pad, d_DIP ≈ 15 mm, d_PIP ≈ 35–40 mm with the finger near straight.
  - Lateral eyelets near extension (r = 4.5 mm): T ≈ 3.3 F for DIP equilibrium and ≈ 8–9 F for PIP equilibrium.
  - Palmar exotendon (r_PIP 14.3 mm): T ≈ 2.5–2.8 F at PIP.
  - With bowstringing at 45–90° of flexion (r ≈ 10–13 mm), the PIP requirement drops to about 3 F.
  - These order-of-magnitude numbers agree with the measured 16–37% transmission ratios.
- **Twin branches:** with a yoke, total finger tension is split into two branches of about T/2 each, but the joint torque depends on the sum. Twinning does not reduce total tension. It halves the load per eyelet and per branch, and it centres the resultant.
- **2:1 pulley option:** a "torque-amplified" loop, with the far end anchored back on the hand frame, halves tension at the cost of twice the stroke (per Lee & Park). This is an option if actuator force, rather than stroke, is the limit.

### Gaps
- No head-to-head efficiency comparison of palmar vs. lateral vs. dorsal routing on the same glove was found. Bagneschi compared routings for stability (palm-plate displacement), not for force ratio.
- Bioservo and RoboGlove force-per-tension data were not found.

## 3. Gloves with lateral or twin/bilateral tendons per finger: twisting, ab/adduction torque, ring slip, inter-finger pinching

### Takeaway
Twin lateral tendons per finger are an established architecture. Exo-Glove, Exo-Glove Poly II, Exo-Glove II, Bagneschi et al. 2023 and Abdelhafiz et al. 2023 all use them. Their main documented risk is tension imbalance between the two sides of a finger, which SNU defines as "torsional balance." Imbalance produces unwanted ab/adduction and deformation of the tendon path. Open rings that clench only under load are the main documented benefit. Inter-finger pinching is mentioned only qualitatively.

### Cited Findings
- **Torsional-balance metric:** in Exo-Glove II the same tendon runs on both sides of each finger. The authors define I_tor-bal = max(|T1 − T2|, |T3 − T4|), where T1 and T2 are the two branch tensions on one finger. They state that a large side-to-side difference makes "the robot... make unwanted motions such as abduction or adduction" and "can cause significant failure by applying deformation at the tendon path." — [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Open rings with two parallel tendons:** Exo-Glove and Exo-Glove Poly II introduced open-ring supports around the finger with "two parallel pulling tendons," which "tighten... the soft supports around fingers only when the tendon transmission is loaded." Bagneschi adopted this with two parallel flexion tendons and two parallel extension tendons per finger. The reasons given were stability and comfort, plus the ability to relax clenching when unloaded. — [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Bagneschi open-ring details (TPU 95A, ID 19 mm, 1.6 mm radial × 3 mm axial):**
  - Rings are deliberately compliant laterally (to fit finger diameters) and stiff vertically (to carry tendon loads), with PTFE tubes embedded at the ring tips and mid-ring where the tendons run.
  - FEM peak ring stress: 4.6 MPa under an overestimated 10 N load (TPU yield 8.6 MPa).
  - Ring positions "were observed stable during the repeated closing-opening cycles."
  - At full closure the lower tips of adjacent rings on the same finger "might come in contact one each other, eventually limiting the maximum hand closure."
  - Source: [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Ring/router tilt is a recognised failure mode:** Exo-Glove Shell includes a dedicated experiment measuring "how much the router tilts against the finger when repeating the flexion/extension." Its metal router was designed for anchoring ability. — [Exo-Glove Shell](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_e899f776e8c045a0a8dbad16db53e5b3.pdf)
- **Guides slip on soft fabric:** in the lateral bead-guide glove, the soft fabric made keeping guides in place under load "a challenge." — [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Collisions between fingers:** a hand-exoskeleton requirements review notes that "lateral-placed devices may collide between fingers when MCP abduction/adduction is allowed." It also says interface forces should be perpendicular to the phalanx because "tangential forces might cause finger connections to slip from the finger." — [Design requirements of generic hand exoskeletons, arXiv 1911.06408](https://arxiv.org/pdf/1911.06408)
- **Modelling assumption:** the Exo-Glove II model explicitly neglects ab/adduction ("assume that the fingers perform only flexion/extension motions"). — [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)

### Inferences
- **The yoke answers the torsional-balance concern:** a floating yoke per finger (your whiffletree) equalises T_radial = T_ulnar at the yoke, which is the failure mode SNU measures. However, friction downstream of the yoke (web eyelet, ring eyelets) re-introduces imbalance. The branch with more wrap angle, for example the branch turning around the web on the outer border of the index or little finger, arrives at the distal ring with lower tension (capstan, Q6). Keep wrap angles symmetric between the two branches of each finger.
- **Ab/adduction moment from imbalance:** ΔT × w, with w ≈ 9–11 mm (lateral offset). For example, a 10% imbalance on a 30 N finger (ΔT = 3 N) gives about 0.03 N·m at the MCP. The MCP is the only finger joint with an ab/ad degree of freedom, so the PIP and DIP rings feel the same imbalance as ring roll/tilt about the phalanx axis instead.
- **Yoke travel:** finger abduction lengthens one branch and shortens the other, so the yoke must slide or rotate freely by about half the branch-length difference. A yoke on the dorsum has room for this, unlike movable pulleys at the fingers, which SNU says are impractical in wearables because they need travel length.
- **Pinching between adjacent fingers:** the inner branches of adjacent fingers share each web space, and when the tendons bowstring in flexion they leave the finger profile on the side facing the neighbour (Q1 calculation). Expect rubbing or pinching of the neighbour's skin in adducted power grasps unless eyelets are low-profile and the tendon is held close to the finger at the PIP. Bagneschi's ring-tip contact at full closure is a related within-finger interference.

### Gaps
- No quantitative measurement of finger twist angle, ring sideways slip (mm), or inter-finger skin pinching for twin lateral tendons was found. Bagneschi reports rings "stable" only qualitatively. Exo-Glove Shell measured router tilt, but the values were not extracted.
- Whether any glove uses a per-finger floating yoke between the radial and ulnar branches was not confirmed. Exo-Glove uses one continuous tendon passing both sides, which balances only if friction is low.

## 4. Can a dorsum-origin tendon passed through web-space eyelets flex the MCP? MCP difficulty, joint-torque distribution, and finger trajectory (hooking/curling)

### Takeaway
Yes, but only if the tendon segment that crosses the MCP runs palmar to the MCP axis and the guide that sets it is fixed to the hand (metacarpal) frame. Precedents (BiomHED interossei-like exotendon, Lee & Park's intrinsic cable, Bagneschi's routing folded around the hand) all achieve MCP flexion by bringing the tendon palmar of the MCP on a hand-fixed structure. A web-space band that rides on the proximal-phalanx bases, or is pulled dorsally by tension, can give a near-zero or even extension moment at the MCP. Near-equal moment arms at the three joints, combined with the MCP being the stiffest joint, predict a distal-first "curl/hook" trajectory.

### Cited Findings
- **MCP flexion from a palmar-of-MCP lateral path:** BiomHED's interossei-like exotendon produces +16.9 (7.2) mm of MCP flexion moment arm with slight IP extension. It produces "small extension moments at DIP and PIP but larger flexion at MCP." — [Lee, Landers & Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)
- **Intrinsic-style cable for MCP flexion:** Lee & Park's intrinsic cable starts on the dorsal side of the PIP and runs beside the proximal phalanx toward the palm. It flexes the MCP and extends the PIP. — [PMC10968285](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Dorsal actuator with routing folded around the hand:** Bagneschi et al. separate the transmission branches at the palm and fold them around the sides of the hand to reach the actuator on the dorsum. This "adds clenching forces," keeps the palm plate and tendons close to the hand, and reduces slippage.
  - Palm-plate tangential displacement: 2 to −5 mm with conventional routing vs. 1 to 2 mm with the folded routing.
  - Normal displacement: −1 to −0.5 mm (plate lifting off) vs. +0.5 to +1.5 mm (tightening). p < 0.001.
  - Their design does use a semi-rigid ABS palm plate to guide the PTFE sheaths.
  - Source: [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Where the MCP joints lie:** the surface markings of the index, long and ring MCP joints lie along the distal palmar crease. The finger web spaces are distal to this crease. — [Hand Surgery Resource, surface anatomy](https://www.handsurgeryresource.net/surface-anatomy)
- **The MCP is the stiffest joint passively:** linearised extension passive stiffness is reported as DIP 1.1, PIP 5.2, MCP 7.4 "Nmm/rad". The unit as printed looks implausibly small and may be per-degree. — [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **Natural flexion coupling targets:** θDIP = 0.65·θPIP and θMCP = 1.05·θPIP (flexion). With the DIP blocked, the lateral compound-pulley glove reached PIP 62 ± 4° and MCP 79 ± 4°. — [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
- **The MCP is most sensitive to antagonist pre-tension and friction:** with flexor pre-tension of 0.2 N, Exo-Glove extension coverage was MCP 37%, PIP 88%, DIP 80%. At 1 N it was MCP 14%, PIP 54%, DIP 35%. — [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Torque distribution sets posture:**
  - Loading BiomHED's FDP-like exotendon alone produced concurrent flexion of all three joints, with DIP:PIP:MCP angle-per-force ratios of 33:40:26 in controls.
  - Stroke survivors reached about 42° PIP and 35° MCP mid-range.
  - Source: [Lee, Landers & Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)
- **The opposite failure is also documented:** when the MCP moment arm is large relative to the extension assist, "the MCP tends to flex before the PIP reaches 50°." The suggested fix is to increase the MCP extension moment arm. — [Lee & Park 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
- **Joint closing order via stiffness grading (robot hand, not a glove):** a robot hand uses a softer MCP return spring than the distal springs so that the MCP closes first, then PIP and DIP. — [Aero Hand Open, arXiv 2608.28578](https://arxiv.org/pdf/2608.28578) (search-summary only)

### Inferences
- **MCP sign rule:** the MCP moment comes from the tendon segment between the last guide fixed to the hand and the first guide fixed to the proximal phalanx.
  - If the web-space eyelets are effectively fixed to the proximal phalanx (soft web skin, band riding on the finger bases), that crossing segment is the one coming down from the dorsal yoke. It lies dorsal to the MCP axis, so it produces MCP extension torque.
  - If the eyelets are held on the hand frame palmar to the axis, the crossing segment is web eyelet to proximal ring. It gives a flexion arm equal to its perpendicular distance from the axis: a few mm at extension, growing with MCP flexion like the bowstring calculation in Q1.
- **Web eyelets will drift under load:** the web lies distal to the MCP joints (distal palmar crease), and tension pulls the band dorsally and proximally toward the yoke. Unless restrained, the web eyelets will migrate toward or above the MCP axis under load, shrinking or reversing the MCP moment.
- **Design rule:** restrain the MCP guide palmar to the MCP axis on the metacarpal frame. Without a palm plate, a narrow palmar strap at or just proximal to the distal palmar crease, tied to the knuckle band at the sides, could do this. It would act like Bagneschi's folded-around-the-side routing or BiomHED's palmar MCP pathway.
- **Predicted trajectory for the present design:** moment arms are roughly equal (4–5 mm) at all three joints, and the MCP is the stiffest joint while the DIP is the softest. Expect DIP and PIP to flex first and MCP last or least: a hooking/curling trajectory that tends to close the fingertips against the face of a large object before the MCP wraps. This is the reverse of the biological 47:35:18 (MCP:PIP:DIP) torque pattern.
- **Mitigations:** larger standoff at the MCP and PIP guides; deliberately lower standoff at the DIP; or ending the tendon at the middle phalanx and leaving the DIP passive.

### Gaps
- No published glove result was found that explicitly tests dorsum-to-web-space-eyelet routing for MCP flexion. Nor was any paper found that directly reports "hooking" or claw trajectories with lateral routing.
- The exact distance (mm) from the MCP axis to the palmar web commissure was not found. The search located only crease alignment, not mm values.
- Whether MCP flexion is "the hardest joint" for soft gloves in general is supported only indirectly (MCP pre-tension sensitivity in Exo-Glove, highest passive stiffness). No review statement with numbers was found.

## 5. Anchoring without fingertip caps: methods, ring migration/slip, skin shear and pressure limits

### Takeaway
Almost every reviewed glove anchors at the fingertip with thimbles, wraps around the distal tip, or uses dorsal-tip or fingertip metal anchors. Capless ring anchoring is therefore largely unvalidated. Even with thimbles, users report the tendon load as "highly perceivable" at the fingertips. Published skin limits: finger pressure-pain threshold above 0.4 MPa (acute, small probe), circumferential compression painful at about 20–42 kPa (healthy) or 10–18 kPa (patients), and sustained pre-tension linked to pressure-sore risk.

### Cited Findings
- **Anchoring methods in the literature:**
  - Bagneschi: TPU thimble with screw terminals for tendon length adjustment, plus open rings. — [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
  - Alicea: tendons anchored "to the dorsal tips of the thumb, index, and middle fingers." — [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
  - Abdelhafiz: the tendon wraps the distal phalanx tip, with Bowden-sheath pieces where it wraps each phalanx and non-stretch fabric sewn on each phalanx. — [PMC9960426](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)
  - Lee & Park: palmar flexion cable "anchored to each phalanx." — [PMC10968285](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)
  - Liarokapis group body-powered glove: tendon ends on a stainless-steel structure at each fingertip. — [New Dexterity GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
  - Exo-Glove II: the flexor's fixed end is anchored on the thumb fixation unit, which "can sufficiently support reaction force applied by the tension." — [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Users feel the load at the fingertips:** subjects "reported forces applied by tendons were highly perceivable especially along the axial finger direction and at the fingertips." The authors call for "a different and more compliant design for the thimbles." They expect that in prolonged use the maximum grasp force "might be imposed by the comfort of the user rather than by the dimensions of the actuators." Low friction of TPU thimbles also compromised firm grasping. — [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Ring-on-phalanx contact pressure (Bagneschi FEM):**
  - Load case: 4.16 N per tendon on the first proximal ring; soft tissue modelled at 70 kPa, bone 11.5 GPa.
  - Peak skin contact pressure "below 0.15 MPa."
  - Compared against finger pressure-pain thresholds "above 0.4 MPa" (Brennum et al., Pain 1989).
  - The FEM shows a portion of the ring slipping on the skin under load.
  - Measured palm-plate interface pressure: up to 154 mbar (15.4 kPa) on the index side and 59 mbar (5.9 kPa) on the little-finger side.
  - Source: [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Circumferential compression limits (cuff algometry systematic review; read only through a search-engine summary because the PubMed page was cookie-blocked):** in healthy subjects, painful limits are about 20–42 kPa and unbearable levels about 34–84 kPa. In patient populations compression becomes painful at about 10–18 kPa and can be unbearable below 25 kPa. — [Kermavnar et al. 2018 (PubMed 29412078)](https://www.pubmed.gov/29412078/); [patient-population review, Univ. Limerick](https://pure.ul.ie/en/publications/cuff-pressure-algometry-in-patients-with-chronic-pain-as-guidance/)
- **Pre-tension and skin:** "pre-tensioning leads to continuous pressure on the skin and the joints, which can cause injuries such as pressure sores and arthritis." — [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Clinical marks:** an SCI patient using a palmar-routed tendon glove had "mild and localized pressure marks on his hand due to the fit of the glove." — [Alicea et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- **Slip mechanism:** tangential interface forces cause finger attachments to slip, so forces should be applied perpendicular to the phalanx. — [arXiv 1911.06408](https://arxiv.org/pdf/1911.06408)

### Inferences
- **Ring load paths:** a distal ring with no cap must resist the full axial pull of both branches (about T_finger) by skin friction alone. The required radial grip is N ≥ T_finger / μ_skin.
  - Assuming μ_skin ≈ 0.5–1 (assumption, not sourced), a 20–30 N finger tension needs 20–60 N of normal squeeze on a short, tapered distal phalanx. That is likely to exceed the 10–42 kPa circumferential pain ranges and cause the ring to migrate proximally toward the DIP crease.
  - Mid-segment rings see only the friction/bend reactions at each eyelet: about 2T·sin(φ/2) for a bend angle φ, plus an axial friction share.
- **Options for capless anchoring (design reasoning, not tested here):**
  - (a) Shape the distal ring to bear on the nail-fold or nail edge dorsally and the distal pad edge palmarly, which uses geometry rather than squeeze.
  - (b) Terminate the active tendon on the middle-phalanx ring and leave the DIP passive. This also reduces DIP-first hooking.
  - (c) Use open rings that clench only under load (the Exo-Glove Poly II principle) so that resting pressure is near zero.
- **Pressure budget:** Bagneschi's 0.15 MPa peak, although "below pain threshold," is about 4–7× the circumferential-compression pain range. The 0.4 MPa Brennum threshold is an acute probe threshold, not an all-day comfort limit. For all-day grip augmentation, the 15–40 kPa band is the safer design target for distributed ring pressure.

### Gaps
- No published glove using a distal-phalanx ring (no cap) or a nail-mounted anchor as the flexor termination was found. Migration distances, slip forces or failure rates for capless anchoring are unknown.
- The Landis capillary closing pressure (about 32 mmHg or 4.3 kPa, commonly cited) and long-duration finger-specific limits were not verified from a primary source in this session.
- No skin–TPU or skin–fabric friction coefficient was sourced.

## 6. Tendon-path friction at eyelets and guides (PTFE liners, capstan effect) and bowstringing trade-offs

### Takeaway
Friction in soft-glove tendon paths follows the capstan law. It is a first-order problem: it causes hysteresis (up to 63% positional hysteresis loss), dead zones, uneven tension between fingers, and the need for stiffer return springs. Changing the routing to reduce wrap cut hysteresis to 28%, and to 4.65% with a soft passive extensor. Reported friction coefficients vary by more than an order of magnitude (0.04 to 0.65 depending on the definition and the system), so each design should measure its own. Bowstringing raises moment arms and reduces friction at guides, but it moves the tendon out of the finger profile.

### Cited Findings
- **No bearings in soft gloves:** "In soft robots, tendon tension induces high friction forces owing to the absence of ball bearings." Pulleys "are difficult to implement in soft wearable robots." Tension change along the route follows the capstan equation. — [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **PTFE conduits stand in for pulleys:** wearable robots use PTFE tube conduits as fixed pulleys "due to size limitation." The friction at these fixed pulleys "was not negligible," and friction "undermines under-actuation efficiency by leading to uneven tension distribution."
  - Measured Bowden-cable friction coefficient: 0.651.
  - Exo-Glove's previous routing showed 63.27% hysteresis loss (joint angle returned from 0.49 rad only to 0.31 rad).
  - The new dual-tendon routing gave 27.91%, and 4.65% when combined with a 0.18 N/mm passive extensor (0.7 mm PU cord; minimum needed 0.096 N/mm over 40 mm).
  - Source: [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Bagneschi materials:** PTFE tubes embedded in the TPU rings where tendons pass; tendon stiffness 0.15 N/mm per metre of length; index branch about 20 cm. At maximum load each tendon stretched about 23 mm, which provided useful inter-finger compliance. — [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Alicea materials:** 0.5 mm braided Dyneema in 1.5 mm ID PTFE tubing inside 4 mm helical Bowden sheaths. Friction "increased under increased loading," and there was a dead zone at load onset and unload. — [PMC10936321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)
- **A much lower model value:** a cable-driven exosuit model adopted μ = 0.04 for cable–sheath friction in the capstan equation, based on prior Bowden studies (from search summary). — [Sensorless model-based tension control for a cable-driven exosuit, Wearable Technologies](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/05655EA5E1B685824928A869172A4041/S2631717624000215a.pdf/sensorless-model-based-tension-control-for-a-cable-driven-exosuit.pdf)
- **Pre-tension increases friction:** pre-tension "induces a friction force along the tendon route that increases the level of resistance to movement." — [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Wrist rotation:** wrist motion can disturb finger actuation when the Bowden insertion point is near the wrist. A dorsal sheath stop or actuator avoids this. — [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)

### Inferences
- **Capstan budget for the present path (illustrative):** T_distal / T_yoke = e^(−μΣθ).
  - Assumed total wrap per branch: about 90° turning down into the web plus roughly the sum of joint flexions shared across the eyelets (MCP 90° + PIP 100° + DIP 70°), about 6 rad.
  - μ = 0.05 → 74% of the tension reaches the distal ring; μ = 0.1 → 55%; μ = 0.2 → 30%.
  - These μ values are assumptions bracketing the sourced 0.04–0.65 range.
- **Where friction lands:** the force lost to friction is applied to the rings as axial shear, a ring-migration driver. It also drives side-to-side imbalance if wrap is asymmetric (Q3).
- **Bowstringing trade-off:** mid-segment eyelets with nothing at the joints let the tendon bowstring. Moment arms grow (Q1: PIP 4.5 → 12.8 mm by 90°) and wrap angle at each eyelet is smaller, so friction is lower. The cost is that the tendon leaves the finger side, can contact objects or the neighbouring finger, and changes the excursion–angle relation. Eyelets with rounded, PTFE-lined exits sized for the bowstrung chord angle avoid sharp-edge wear.

### Gaps
- No measured friction coefficient for Dyneema or UHMWPE through short PTFE-lined eyelets of the size used on finger rings was found. Coefficients are system-specific (Bowden 0.651 in Exo-Glove II vs. μ = 0.04 assumed elsewhere).
- No quantitative study of bowstringing vs. constrained lateral routing on gloves was found.

## 7. Underactuation: whiffletree / differential / floating-pulley distribution between fingers or between two branches

### Takeaway
Underactuated tendon routings are standard in soft gloves because adaptive finger closure adds contact points and grasp stability. They can use fixed PTFE "pulleys" on the glove, differentials or movable pulleys at the actuator, or spring-loaded whiffletrees. Measured benefits include a fingertip-force imbalance between index and middle fingers cut from 3.85 N to 1.97 N (19.25% → 9.85% of a 20 N total), and up to 75 mm of fingertip-position difference absorbed when one finger is blocked. Friction and tendon stretch are the main limits.

### Cited Findings
- **Taxonomy and trade-offs:** the 2025 SNU paper groups underactuated tendon routings into three types.
  - Movable pulleys (UTR-M) need pulley travel and "has not been used in hand wearable robots."
  - Fixed PTFE-conduit pulleys on the glove (UTR-F; also called soft tendon routing or adaptive synergy) have non-negligible friction.
  - Differentials or movable pulleys at the remote actuator (UTR-S, e.g. Gerez et al. 2019) suffer from long-tendon elongation, which causes hysteresis, dead zones and reduced stiffness.
  - Source: [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Why underactuate:** adaptive motion "increases the number of contact points and, therefore, allows a more stable grasp by enhancing force closure" (citing Birglen & Gosselin 2006). — [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Measured benefit of better routing (Exo-Glove II):**
  - Index–middle fingertip force difference at a 20 N total: 3.85 N (SD 0.14) with the previous routing vs. 1.97 N (SD 0.11) with the new one (p < 0.01).
  - Hysteresis loss: 63.27% → 27.91%.
  - The routing also allowed a passive extensor and a compact tension sensor at the glove.
  - Source: [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)
- **Exo-Glove differential:** the index and middle flexors "form a differential mechanism so that the index and middle fingers can flex adaptively to the shape of the grasped object." — [In et al. TMech 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)
- **Spring-loaded whiffletree (Liarokapis group body-powered exo-glove):**
  - The whiffletree "distributes grasping force evenly among the participating fingers," combined with a ratchet clutch and a linear ratchet that locks tension.
  - Tendons: UHMWPE, fingertip stainless anchors.
  - Under 400 g, under 100 USD, 0.87 mm length-adjustment precision.
  - Source: [New Dexterity GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
- **Related Gerez & Liarokapis papers (search summaries only):** RA-L 2019 adaptive, tendon-driven exo-gloves: body-powered 335 g / $92, motorised 562 g / $369. EMBC 2019: "four-output differential mechanism" glove tested with fingertip-force and tendon-tension experiments. — [researchr: Gerez & Liarokapis 2019](https://researchr.org/publication/GerezL19)
- **Bagneschi 1-DoF multi-groove pulley (no explicit differential):**
  - Groove diameters (flexion): 10.5 / 11.2 / 12.2 mm for thumb, index and middle, sized to each finger's stroke.
  - Inter-finger compliance came from glove softness and tendon stretch: with the middle finger blocked, the index still travelled about 80 mm vs. about 20 mm, a 75 mm fingertip difference at maximum load. The blocked finger produced 2.5 N at 50% voltage.
  - Source: [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)
- **Designing unequal force on purpose:** routings in which the tendon passes from one finger to another through a Bowden cable create large deliberate tension differences and sequential motion. These are useful for lateral pinch (high thumb force). A three-fixed-pulley routing gives the highest force transmission ratio but the most friction. GRIPIT, a manually pulled glove, used it. — [Kim et al. RA-L 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)

### Inferences
- **Your design has two levels of underactuation:**
  - (i) The per-finger floating yoke between radial and ulnar branches. This is effectively a movable-pulley (UTR-M) element placed on the dorsum, where its travel requirement is easier to meet than on the finger. It directly targets SNU's "torsional balance" metric.
  - (ii) However the per-finger tendons are driven, whether separately or through an upstream whiffletree. An upstream whiffletree on the forearm or dorsum would also give the adaptability benefit (equalised finger forces).
- **Watch for travel exhaustion:** if one finger is blocked early, its whiffletree arm runs to its travel limit, after which the remaining fingers see the full stroke. Bagneschi relied on about 23 mm of tendon stretch for compliance instead.
- **Equal-force constraints:** whiffletree equal-force distribution only holds while friction downstream is small relative to tension (Q6). Large eyelet friction turns a whiffletree into an effectively position-coupled drive.

### Gaps
- No published quantitative comparison of a per-finger radial/ulnar yoke vs. a continuous loop (Exo-Glove style) was found.
- Bioservo SEM/Carbonhand and RoboGlove force-distribution mechanisms (patents) were not located in this session.
- Gerez/Liarokapis differential force-distribution numbers were not extracted, because the full text was not readable.
