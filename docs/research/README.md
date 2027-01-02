# Research

Literature review for a back-routed, tendon-driven glove that adds grip strength: what exists, what limits it, and what is still open. Collected on 21 December 2026.

## Contents

- [Notes by Topic](#notes-by-topic)
- [TL;DR](#tldr)
- [How It Compares](#how-it-compares)
- [Tendon Routing](#tendon-routing)
- [Holding a Load](#holding-a-load)
- [Actuation](#actuation)
- [Control](#control)
- [User Studies](#user-studies)
- [Safety and Standards](#safety-and-standards)
- [Start Here](#start-here)

**Legend:** a statement with a link is a cited finding. **[E]** is an own estimate from those findings, not tested. **[MFR]** is a manufacturer's claim.

## Notes by Topic

This page is the summary. The notes hold every finding, source and open question.

| Notes | What they cover |
|---|---|
| [Prior Art](prior-art.md) | Existing gloves, and gloves with locks |
| [Tendon Routing](tendon-routing.md) | Moment arms, twin tendons, anchoring, friction at guides |
| [Actuation](actuation.md) | Bowden friction, micro gearmotors, tendon materials, battery |
| [Control, Evaluation and Safety](control-and-safety.md) | Intent detection, sensors, user studies, limits, standards, ethics |

## TL;DR

- **Commercial gloves add 16 to 20 N per finger [MFR].** RoboGlove is the strongest documented, with 67–89 N steady across five digits.
- **Friction eats most of the motor's pull.** Measured gloves turn only 16–37% of the motor-side force into grasp force.
- **Twin tendons along the sides of the fingers are not new.** Exo-Glove used them in 2015.
- **A tendon from the back of the hand does not bend the knuckle by itself.** Every precedent guides it past the palm side of the joint, on something fixed to the hand. This glove leaves the knuckle to the wearer.
- **A sensor under the fingertip also feels the glove's own pull.** Without a limit the assist can run away and latch closed [E].
- **Measured benefits are mixed.** In controlled drilling with Ironhand 2.0, muscle activity fell by only 0.48–5.74%, which was not significant.

## How It Compares

| Device | Added or assist force | Mass | Actuation and routing | Holding |
|---|---|---|---|---|
| [Bioservo Ironhand](https://www.bioservo.com/assets/documents/Ironhand_A1_REV08_EN.pdf) | 80 N total [MFR]. 16 N per finger ([Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)) | 2.1–2.7 kg, about 57 g on the hand | Pack motors, cords to the glove, fingertip sensors | No lock in the manual. Red quick-stop handle. "Locking Tendency" setting, mechanism undocumented |
| [Bioservo Carbonhand C0](https://www.bioservo.com/assets/documents/Carbonhand-2_Rev09_ENG.pdf) | Up to 20 N per finger [MFR] | 1,060 g | Motor unit, cable, 24 Wh | None documented |
| [NASA/GM RoboGlove](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf) | 67–89 N steady, about 222 N peak, 5 digits | About 0.77 kg | 3 brushless motors with ball screws on the forearm. Palm side, ends at the middle segment | Backdrivable. Opens fully on a fault |
| [SNU Exo-Glove (2015)](https://www.wevolver.com/specs/exo.glove) | 20 pinch, 40 wrap (units unstated) | 194 (unit unstated) | Remote motor. Twin side tendons in Teflon tubes, thimbles | One-way clutch that manages slack |
| [Exo-Glove Poly II (2019)](https://dx.doi.org/10.1089/soro.2018.0006) | 21 N, closes in 1.2 s | Sources conflict | Open rings, two parallel tendons, palm free | Same |
| [Exo-Glove Power (2021)](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf) | 34.45 N mean grasp | 450 g with battery, 32 g glove | Forearm actuator, EMG | Active hold of a 15 kg bag |
| [SSSA Pisa (2023)](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf) | 25 N at the tendon, 37% reaches the grasp | 124 g without battery | Servo on the back of the hand. Two parallel tendons per finger, thimble, palm plate | None |
| [ETH Tenoexo (2021)](https://journals.sagepub.com/doi/full/10.1089/soro.2019.0135) | About 6.4 N at the fingertip | 148 g hand module, 720 g back module | Back module | – |
| [Nuada](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/) | "Up to 40 kg" claim | Not reported | Forearm unit | Locks each finger. Adds no force |
| [MR-clutch exoskeleton (2025)](https://arxiv.org/abs/2503.15915) | 381 N holding | 0.61 kg for 4 clutches | Magnetorheological clutches | About 1.4–1.7 W to hold |
| **Tendon Glove (simulated)** | **About 45 N on a 40 mm handle at a firm squeeze, 20 to 30 N on 50 mm** | **Not measured** | **4 forearm gearmotors. Back of the hand, loops over the middle segment** | **Motor gears, no power** |

What the field evidence says:

- **Welding:** Ironhand gave small or no reductions in forearm muscle activity, and responses varied between people ([PubMed 41674148](https://pubmed.ncbi.nlm.nih.gov/41674148/)).
- **Assembly work at 25% of maximum grip:** flexor activity fell only for men in a full grip and rose for women in a two-finger grip ([PubMed 35694945](https://pubmed.ncbi.nlm.nih.gov/35694945/)).
- **Daily living:** higher pinch strength, but slower tasks with the glove on ([ResearchGate](https://www.researchgate.net/publication/309092788_Preliminary_Evaluation_of_a_Wearable_Soft-Robotic_Glove_Supporting_Grip_Strength_in_ADL)).
- **What users accept:** about 200 g on the hand, under 3 kg on the body and 6 h or more of runtime ([Robotics 2021, 10(1):40](https://www.mdpi.com/2218-6581/10/1/40)).

Ironhand costs US$6,500 according to one source ([ASME](https://asme.org/topics-resources/content/soft-robotic-glove-boosts-workers-grip)). RoboGlove was licensed to Bioservo in 2016 ([Fortune](https://fortune.com/2016/07/06/general-motors-nasa-robot-hand-bioservo/)).

## Tendon Routing

Full notes: [Tendon Routing](tendon-routing.md)

**Moment arms (mm)**

| Source | Knuckle (MCP) | Middle joint (PIP) | End joint (DIP) |
|---|---|---|---|
| Index finger flexor, cadaver hands ([Franko et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3124620)) | 15.5 | 10.7 | 7.7 |
| Palm-side glove tendon ([Lee, Landers and Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)) | 21.0 | 14.3 | 6.0 |

- **Losses are large.** Measured gloves need 2.7–6 N of tension per newton of grasp ([Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf)). A side routing with compound pulleys reaches about 0.7 N of fingertip force per newton of tendon ([Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426)).
- **A loop halves the tension and doubles the stroke.** Anchoring one cable end back on the hand does this. The plain design needed up to 70.2 N for a light-tool grasp ([Lee and Park 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10968285)). This glove uses the same idea.
- **The knuckle needs a guide on the palm side.** BiomHED reaches a +16.9 mm bending arm that way ([Lee, Landers and Park 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096326)).
- **Keep free tendons slack.** Raising pre-tension from 0.2 N to 1 N cut how far the knuckle could extend from 37% to 14% of its range ([In et al. 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf)).
- **Friction unbalances twin tendons.** Exo-Glove II cut hysteresis loss from 63.27% to 27.91% with a new routing, and to 4.65% with a 0.18 N/mm passive extensor ([Kim et al. 2025](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf)).
- **Rings press on the skin.** Pressure around a limb starts to hurt at about 20–42 kPa in healthy people and at 10–18 kPa in patients ([Kermavnar et al. 2018](https://www.pubmed.gov/29412078/)). A ring that holds 20–30 N by friction alone needs 20–60 N of squeeze [E].

## Holding a Load

Ways to hold a tendon without running the motor, as others have built them. This glove uses the gears of its motors.

| Mechanism | Measured or claimed | Hold power | After a power loss |
|---|---|---|---|
| Ratchet and pawl | 111 N of cord tension ([US9750290B2](https://patents.google.com/patent/US9750290B2/en)) | 0 | Locked. Needs a manual override |
| Capstan brake on a one-way clutch | 35 N held with 7–12 N at 2 wraps ([Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)) | 0 | Holds against the motor's own resistance |
| Wedge and roller clutch | 25.5 g, 0.6 N·m, 14° idle ([PMC11169929](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/)) | 0 | Locked |
| Electroadhesive clutch | 1.5 g per 100 N pair ([Diller et al. 2016](https://doi.org/10.1109/ICRA.2016.7487194)). 21 N/cm² at 300 V ([Hinchet and Shea](https://infoscience.epfl.ch/record/273488)) | µW to mW | Releases |
| Worm or lead screw | 62 N held in a prosthetic hand ([ResearchGate](https://www.researchgate.net/publication/367289692_Design_of_a_Single-DoF_Prosthetic_Hand_With_Practical_Maximum_Grip_Force_and_Grasp_Speed_for_ADLs_Using_Dual-Motor_Actuator)) | 0 | Locked |
| Spring-applied brake | 0.5 N·m at about 100 g, smallest 27 g [MFR] ([Warner XS](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/)) | Power to release | Locked |
| Magnetorheological clutch | 381 N at 1.38 W, about 150 g each ([arXiv 2503.15915](https://arxiv.org/abs/2503.15915)) | About 1.5 W | Releases |

- **The normal release is the hard part.** A loaded pawl does not lift. The motor can take the weight first only below the gearbox limit, about 65–82 N at a 3 mm spool [E]. This is why this glove has no ratchet.
- **Engaging a lock costs grip.** Prosthetic cable locks lost 10–17 N ([Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)).
- **Avoid releases that need a harder pull.** One such lock broke its tendon twice (same source).
- **RoboGlove went the other way.** Its drivetrain can be driven backward when unpowered, and it opens completely on any fault ([NTRS](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf)).

## Actuation

Full notes: [Actuation](actuation.md)

- **Bowden friction:** efficiency fell to about 0.53 at 360° of bend in one study, which implies µ of about 0.10 ([CMU](http://www.cs.cmu.edu/~cga/c/0273.pdf)). Another found that real cables do not follow the capstan equation at all ([UMN thesis](https://conservancy.umn.edu/handle/11299/243040)). The closest build, 0.5 mm Dyneema in PTFE tube, showed more friction with load and a dead zone ([Alicea et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC10936321/)).
- **Gearmotors:** Pololu rates its micro gearboxes at 0.196 N·m for most ratios and 0.245 N·m for 380:1 and 1000:1, and recommends running at no more than 25% of stall current ([Pololu](https://www.pololu.com/category/60/micro-metal-gearmotors)). With a 3 mm spool that caps the tendon at 65 N, or 82 N for 380:1 [E].
- **Calculated force is optimistic.** A glove designed for about 135 N per tendon measured 39 N ([Gerez et al. 2019](https://doi.org/10.1109/EMBC.2019.8856517)).
- **Tendons creep.** HMPE line creeps about 0.1% per month at 20% of its breaking load ([Samson Rope](https://www.samsonrope.com/docs/default-source/technical-bulletins/tb_understanding-creep_mar2012_web.pdf)).
- **Battery:** a comparable glove drew 4.7 W while grasping and 1.7 W idle, and ran 2.5 h on 11.7 Wh ([Xu et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/)). Choose cells tested to IEC 62133-2 ([catalog](https://standards.iteh.ai/catalog/standards/iec/b2bb0fcc-56f5-462f-8637-68a21a1139e6/iec-62133-2-2017)), and never charge the pack while it is worn.

## Control

Full notes: [Control, Evaluation and Safety](control-and-safety.md)

| Glove | How it detects intent |
|---|---|
| SEM Glove | Sensors at the thumb and fingertips. More help the tighter the grasp. The sensors also register the glove's own pull ([Islam and Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)) |
| ironHand | Actuator force scales with the grip force at the fingertips ([Radder et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161)) |
| Ironhand 2.0 | Force balance per finger, sensitivity and an activation threshold, 0.5 N in one study ([Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)) |
| RoboGlove | Closes above a set force. Opens when the index fingertip eases off, or on a thumb sensor ([Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)) |
| Exo-Glove Power | EMG with two thresholds. Latency 130–170 ms ([Cheon et al. 2021](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_02e03020b2484924a56409152442b90f.pdf)) |

- **Positive feedback [E].** If the assist is *k* times the measured force, the total is the user's force divided by (1 − *k*). The loop runs away as *k* approaches 1, and latches closed at 1 or above.
- **Force sensors drift.** Over 270 s, Interlink 402 sensors drifted 15.0–30.5% and FlexiForce A201 sensors 5.1–18.5%. Calibrating each one in place cut the error more than fivefold ([Swanson et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6808001)).
- **A misread hold is critical,** because it moves the hand while it holds an object ([Islam and Bai 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.567491/pdf)).

## User Studies

Full notes: [Control, Evaluation and Safety](control-and-safety.md)

| Study | Participants | Result |
|---|---|---|
| Ironhand 2.0, controlled drilling ([Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf)) | 10 | Peak muscle activity fell 0.48–5.74%, not significant. Effort ratings did not change |
| Ironhand 2.0, demolition work (same source) | 3 | Wrist extensor activity fell 20.44% (*d* = 2.945) |
| Textile pneumatic glove ([Suulker et al. 2024](https://arxiv.org/html/2408.00048v1)) | 20 | About 70% less workload at a 20 N pinch. Switching it on over a relaxed hand raised EMG by 6.5% MVC |
| ironHand at home, randomized ([Radder et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161)) | 91 | Usability score of 73 and no adverse events. Dexterity also improved in the control group |
| Assisted reaching ([Endo et al. 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7227379/)) | – | Stronger sense of agency with the right assistance, although users contributed less |

- **Open niche:** no grip-glove study was found that measures trust or sense of agency. Tools exist, such as the Jian trust scale ([DTIC](https://apps.dtic.mil/sti/pdfs/ADA395339.pdf)) and wearable-specific trust measures ([Stirling et al. 2024](https://arxiv.org/html/2407.07200v1)).
- **Suggested study [E]:** within-subject, 12–20 healthy adults, conditions in Latin-square order: bare hand, glove unpowered, two assist levels, and a relaxed hand with the glove active as an EMG control. Measure muscle activity, Borg CR-10, NASA-TLX, SUS, trust and agency. Expect small effects and report effect sizes.

## Safety and Standards

Full notes: [Control, Evaluation and Safety](control-and-safety.md)

- **RoboGlove** opens fully on overheating, high current, low battery or a lost sensor, and can be unzipped if it fails closed ([Diftler et al. 2014](https://ntrs.nasa.gov/citations/20140005956)).
- **Ironhand** has a red mechanical quick-stop handle. Its manual says: "Only carry objects that you would otherwise be capable of carrying" ([manual](https://www.bioservo.com/assets/documents/Ironhand_A1_REV08_EN.pdf)).
- **A glove that holds without power can trap a hand [E].** It needs a mechanical release that works under load, and faults that do not drop a heavy object on a foot.
- **Skin limits** cluster at 4.3–6.3 kPa for closing off the capillaries and 20–27 kPa for the onset of cuff pain. Pressure alone is not enough, because shear and duration matter too ([Tamez-Duque et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367424). Values compiled across sources, not each one verified).

| Standard | Applies to |
|---|---|
| [IEC 80601-2-78](https://standards.iteh.ai/catalog/standards/iec/ad2d76e1-de30-4802-b5cc-618bc444630e/iec-80601-2-78-2019) | Medical robots for rehabilitation or assistance. The [draft second edition](https://standardsdevelopment.bsigroup.com/projects/2025-00658) names upper-limb exoskeletons |
| [ISO 13482](https://www.iso.org/standard/53820.html) | Personal care robots |
| [ASTM F3540-21](https://standards.iteh.ai/catalog/standards/astm/911b5ccd-415b-4005-9fde-3c3cffb3dbf2/astm-f3540-21) | Hazard guide for exoskeleton design |
| ISO/TS 15066 | Contact limits for 29 body regions. Provisional ([NIST](https://www.nist.gov/document/head-toe-biomechanical-thresholds-protect-robot-operators-against-injuries)) and criticized as inconsistent ([Kirschner et al.](https://arxiv.org/pdf/2203.02706)), so an analogy at best |
| ISO 10993-1 | Skin contact: cytotoxicity, sensitization and irritation ([FDA](https://www.fda.gov/medical-devices/biocompatibility-assessment-resource-center/biocompatibility-evaluation-endpoints-device-category)) |

A study with people needs ethics approval first. It cannot be granted afterward ([SLCC policy](https://slcc.edu/policies/docs/6.1.020-human-subjects-research.pdf)), and undergraduates usually need a faculty member as lead ([UCF FAQ](https://www.research.ucf.edu/compliance/irb-faq/)).

## Start Here

The shortest path through the literature.

| Goal | Read |
|---|---|
| See the strongest documented powered glove | [Diftler et al. 2014, RoboGlove](https://ntrs.nasa.gov/citations/20140005956), [NTRS 20150010420](https://ntrs.nasa.gov/api/citations/20150010420/downloads/20150010420.pdf) |
| Find the closest routing to this glove | [Bagneschi et al. 2023](https://www.iris.sssup.it/retrieve/b8aaef66-bb94-4ce0-8a1d-034d79ff3335/a_Soft_Hand_Exoskeleton_With_a_Novel_Tendon_Layout_to_Improve_Stable_Wearing_in_Grasping_Assistance_lr.pdf), [Abdelhafiz et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9960426) |
| Understand soft tendon routing | [In et al. 2017](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_ed5f7e71c048437eae45216a8065c3c5.pdf), [Kim et al. 2025, Exo-Glove II](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_19714a1b38304107a4becc10de4e8356.pdf) |
| Build with similar motors | [Xu et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079272/), [New Dexterity body-powered glove](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove) |
| Plan a user study | [Ibrahim et al. 2024](https://stacks.cdc.gov/view/cdc/208129/cdc_208129_DS1.pdf), [Radder et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684161) |
| Learn what limits comfort | [Kermavnar et al. 2018](https://www.pubmed.gov/29412078/), [design review, arXiv 1911.06408](https://arxiv.org/pdf/1911.06408) |
