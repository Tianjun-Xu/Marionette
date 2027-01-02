# Locking Mechanisms

Ways to hold a tendon under load without motor power: ratchets, capstan brakes, clutches, non-backdrivable drives and electroadhesion, with their release and failure behavior. Literature notes, collected on 21 December 2026.

> [!NOTE]
> These notes are older than the current design, which has no lock. The motors' gears hold the tendons, and the motors unwind them to release. The version with a ratchet is in [`archive/ratchet-version-2026-12-30`](../../archive/ratchet-version-2026-12-30/). See [Design Decisions](../design-decisions.md).

## Contents

- [TL;DR](#tldr)
- [Design Load](#design-load)
- [Mechanism Comparison](#mechanism-comparison)
- [Locks in Hand Exoskeletons and Gloves](#locks-in-hand-exoskeletons-and-gloves)
- [Fail-Safe Release](#fail-safe-release)
- [Off-the-Shelf Parts](#off-the-shelf-parts)
- [Options for This Glove](#options-for-this-glove)
- [References](#references)

## TL;DR

- **Three lock types plausibly reach "a few grams per channel"** at 0.18–0.30 N·m per spool: ratchet/pawl locks, capstan-plus-one-way-clutch brakes and thin electroadhesive clutches.
- **The N20 gearbox is the limit.** Pololu rates most ratios at 0.196 N·m instantaneous, below the 0.30 N·m load at 100 N. The lock should ground the spool or the tendon directly.
- **Documented glove and orthosis locks are almost all ratchet/pawl or one-way-clutch/capstan types.** Ratchet glove results reach 111 N cord tension (measured) and "up to 40 kg" (Nuada claim).
- **Commercial spring-applied micro brakes and MR clutches are heavy:** 27–100 g for the brakes, about 150 g per MR clutch.
- **No clause-level requirement for "carry locks" was found** for hand exoskeletons. Designers use overload slip or breakaway, an always-available release, and a deliberate fail-open or fail-locked choice.
- **SMA wire and latching solenoids are the lightest pawl actuators.** A small push-pull solenoid is 12.6 g.
- **First option: an output-side ratchet per spool** with an actuated pawl and manual override, estimated at about 2–4 g per channel (no source measured it).

## Design Load

*Own calculations from the stated design values. These are used below to size each mechanism.*

| Item | Value |
|---|---|
| Task | Hook-grip carry of about 10 kg |
| Tension per Dyneema tendon | 60–100+ N |
| Spool radius | 3 mm |
| Actuator | N20-class gearmotor, 10–12 g |
| Holding torque at the spool (F × r), 60 N | 0.18 N·m |
| Holding torque at the spool, 100 N | 0.30 N·m |
| Holding torque at the spool, 120 N | 0.36 N·m |

## Mechanism Comparison

Seven families of lock have been used to hold load with little or no power: ratchet/pawl (manual, motor, SMA or solenoid release), capstan brakes on one-way clutches, wedge/roller non-backdrivable clutches, worm or lead-screw drives, electroadhesive clutches, MR clutches and spring-applied EM brakes. Jamming and wrap-spring locks exist, but no example sized for a hand was found.

At 0.18–0.30 N·m per spool, only ratchet/pawl locks, capstan-plus-one-way-clutch brakes and thin electroadhesive clutches plausibly reach "a few grams per channel". Commercial EM brakes and MR clutches carry 25–150 g per channel. Worm and lead-screw drives give up backdrivability.

| Mechanism | Holding force or torque | Mass | Hold power | State after power loss | Lost motion | Source |
|---|---|---|---|---|---|---|
| Ratchet + pawl, actuated release (SMA, solenoid, servo) | UCSD manual ratchet tested to 111 N tendon tension (measured); Nuada claims 40 kg hold | Not reported | 0 | Stays locked (needs a manual override) | One tooth pitch, e.g. 0.79 mm of tendon per tooth for a 24-tooth wheel on a 3 mm spool | [US9750290B2](https://patents.google.com/patent/US9750290), [PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/) |
| Capstan brake on one-way clutch (SNU, Yale) | Yale: 35 N held with 7–12 N input at 2 wraps (measured); 10 N grip drop on engagement | Not reported | 0 | Holds at the unpowered motor's back-drive resistance | Continuous (no teeth), but slip-driven | [IROS 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106), [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |
| Wedge/roller NBDC (output side) | 0.6 N·m (measured) | 25.5 g | 0 | Stays locked | 14° motor-side idle, about 0.73 mm of tendon at r = 3 mm | [PMC11169929](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/) |
| Worm / lead screw | 62 N held at 0 power in a prosthetic hand (measured) | Not reported | 0 | Stays locked | None | [Dual-motor hand](https://www.researchgate.net/publication/367289692_Design_of_a_Single-DoF_Prosthetic_Hand_With_Practical_Maximum_Grip_Force_and_Grasp_Speed_for_ADLs_Using_Dual-Motor_Actuator) |
| Electroadhesive clutch | 100 N per pair (Diller, claimed in abstract); 21 N/cm² at 300 V (Hinchet) | 1.5 g per pair (Diller); 30 mg/cm² (Hinchet) | µW–mW | Releases (load drops) | None | [Diller 2016](https://doi.org/10.1109/ICRA.2016.7487194), [Infoscience](https://infoscience.epfl.ch/record/273488) |
| MR clutch | 380 N at 1.48 W (measured) | About 150 g per clutch | About 1–5 W | Releases | None | [arXiv 2503.15915](https://arxiv.org/html/2503.15915v1) |
| Spring-applied EM brake | 0.5 N·m (claimed) | About 100 g; 27 g minimum | Zero to hold, but power while unlocked | Locked (trapping risk) | None | [Mining.com](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/) |
| Wrap-spring | KAFO patent: multiple positions, low energy (claimed) | Not reported | About 0 | Locked (per the KAFO patent) | Near zero | [US6834752](https://patents.google.com/patent/US6834752) |
| Layer / fiber jamming | 19.4 N brake film (claimed) | 0.3 g | Pump or vacuum needed | Releases | None | [Layer-jamming brake](https://www.researchgate.net/publication/320343525_A_Soft_Controllable_High_Force_Density_Linear_Brake_Utilizing_Layer_Jamming) |

### Ratchet and Pawl

Manual, motor, SMA or solenoid release.

- **UCSD passive glove exoskeleton** (Carey & Robinson, US9750290B2, priority 16 Sep 2015, granted 5 Sep 2017). [US9750290B2](https://patents.google.com/patent/US9750290), [UC tech-transfer listing](https://techtransfer.universityofcalifornia.edu/NCD/25594.html)
  - A constant-torque spring winds a cable spool. A manual toggle lever (ovalized dowel) engages or frees a pawl on the spool's ratchet gear.
  - Engaged, the cable can wind in during flexion but cannot pay out. The grasp locks once cable tension balances spring torque.
  - Release: flip the toggle and open the hand. The patent describes no separate safety release.
  - Cord: 1 mm UHMWPE with PU coating, 1472 N strength.
  - Tested cord tensions: 12, 22, 67, 90 and 111 N. Grip force was generally lower than cord tension.
- **Gerez/Liarokapis body-powered exo-glove:** a spring-loaded differential "can be efficiently locked in different positions using a linear ratchet and a locking lever", with no external power. [Gerez et al.](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement), [New Dexterity GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
- **Fraunhofer IWU bidirectional SMA stepper drive** for a hand exoskeleton (Carabello, Pagel, Drossel; SMASIS Sept 2024, plus an EMBC 2025 paper). Gears, levers, pawls and SMA wire advance a set angle on each heating step. The drive winds and unwinds artificial tendons and holds position "without energy". Not found: published holding force or mass. [Fraunhofer publica](https://publica.fraunhofer.de/handle/publica/486306), [project page](https://www.iwu.fraunhofer.de/en/projects/customized-exoskeletons-with-sma-drive.html), [EMBC 2025 DOI](https://doi.org/10.1109/embc58623.2025.11253159)
- **SMA-driven pawls are an established latch architecture** (non-SMA, non-glove patent). Contracting SMA wire pivots a pawl out of a ratchet. A return spring or a second SMA wire re-engages it. [US8341958](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8341958); recliner-joint SMA pawl release: [US7931337](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7931337)
- **Wearable neck/shoulder assist:** a pawl on sloped ratchet teeth locks a wire-winding frame. A solenoid is named as one power-unit option. [US12622800](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12622800)
- **Known drawbacks**, as cited in a 2024 prosthetic-joint paper: ratchet locks (Hu et al.) show friction and wear during unlocking, and their free travel causes a small load-end deviation. A spring/cam-ball lock (Chu et al.) showed significant wear. [PMC11169929](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/)

### Capstan Brake on a One-Way Clutch

A passive friction amplifier.

- **SNU capstan brake** ("Capstan brake: passive brake for tendon-driven mechanism"; In, Kang, Cho, IROS 2012, pp. 2301–2306). [IROS 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106), [researchr record](https://researchr.org/publication/InKC12/bibtex); journal version: Kang, In, Cho, *Int. J. Precis. Eng. Manuf.* 13(8):1487–1490, 2012, [record](https://doi.org/10.1007/s12541-012-0196-y)
  - Friction between tendon and capstan amplifies a small resisting force from an unpowered motor into a large brake force. No extra actuator or energy is needed.
  - Above the maximum brake force, the brake becomes back-drivable again. The number of tendon wraps sets this limit.
  - Uses a capstan and two one-way clutches.
  - The authors report negligible force loss and suitability for a wearable robotic hand.
- **Yale** (Gemmell, Leddy, Belter, Dollar, EMBC 2016): a capstan on a one-way clutch inside an APRL voluntary-closing hand. [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
  - Holding follows F_out ≤ F_act·e^(μθ).
  - With 0.46 mm Spectra (UHMWPE) cable, a 35 N output was held with these inputs:

    | Wraps | Input to hold 35 N |
    |---|---|
    | 1 | 15–20 N |
    | 2 | 7–12 N |
    | 3 | 1–5 N |

  - μ against Spectra: 0.15–0.175 for sand-blasted aluminum; 0.06–0.10 for polished Al, steel and acrylic.
  - Chosen wrap: 360–720°. More than 2 wraps makes it hard to drop tension enough (0–5 N) to release.
  - Cable overlap on the capstan can cause a permanent lock. Lips and a fillet radius of ≥1.5x the cable diameter prevented it.
  - Engaging the lock cost 10 ± 1.5 N of grip force (from 30–40 N).
  - Release is slip-driven and slow once tension falls below threshold. Users reported no feedback on whether the lock was engaged.
- **SNU Exo-Glove Poly II** uses the same dual "slack-enabling" mechanism as Exo-Glove and Exo-Glove Poly. A one-way clutch on the spool applies one-directional friction, so the tendon stays wound and the actuator need not hold continuous tension. SNU frames this as reducing friction and improving safety. [Exo-Glove Poly II PDF](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_48929992ce8f430d9acdd99a856e8c6e.pdf), [SNU wearables page](https://www.biorobotics.snu.ac.kr/wearables-prosthetics)

### Bistable Cam and Cam Cleat Cable Locks

Used in body-powered prostheses. Two commercial locks exist for voluntary-closing hands ([Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)):

| Lock | Action | Grip cost on engagement | Release drawback | Source |
|---|---|---|---|---|
| TRS Sure-Lok | Manual rocker switch rotates a cam that pinches the cable against a hard stop | 17 ± 1 N | Needs the other hand; impractical in bimanual tasks | [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |
| APRL "pull-to-lock, pull-to-release" (Hosmer APRL hand; also Ottobock Cable System Hand) | Each pull toggles a bistable cam | 10 ± 1.5 N | Needs a re-pull at or above the original force; twice broke an actuation tendon after too hard a grip | [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |

- **Bench result:** at up to 100 N pull, both held 30–40 N of grip at 0 N cable force.
- **Older locking patent:** the uninvolved hand seats the cable in a slot, giving only one locked position (fully closed). The same patent says the APRL hand can lock in any position. [US5800571](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5800571)

### Wedge/Roller Non-Backdrivable Clutches

Output-side self-locking. Line-contact wedge NBDC for a prosthetic wrist (2024, [PMC11169929](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/)):

- **Build:** four wedges with wavy return springs; 33 mm dia × 15 mm, 25.5 g, 7075-Al and steel.
- **Holding:** about 600 N·mm (0.6 N·m) bidirectional at the output. Reached 3,560 N·mm in a wrist test, capped to protect the reducer.
- **Unlocking:** about 80 N·mm input torque from the motor side, with 14° of idle (lost) angle at the motor side.
- **Friction:** needs a wedge friction coefficient of at least about 0.16 (0.25 used). The authors flag wear and aluminum contact limits.
- **Comparison:** the paper cites the Controzzi cylinder/wedge clutch at about 0.95 efficiency over 50–150 N·mm, higher than worm-gear mechanisms.

### Worm and Lead-Screw Drives

Non-backdrivable drives in prosthetic hands.

- **Usual practice:** lead screws and worm drives are the usual non-backdrivable gearing between actuator and fingers in robotic and prosthetic hands. [Miniaturized non-back-drivable mechanism](https://www.researchgate.net/publication/229478432_Miniaturized_non-back-drivable_mechanism_for_robotic_applications)
- **Single-DoF dual-motor prosthetic hand:** non-backdrivability is "required to maintain a certain grip force without consuming battery power". Max grip was 80.2 N, of which the non-backdrivable mechanisms held 62 N. The paper calls worm drives and lead screws low-efficiency gears. [Dual-motor prosthetic hand](https://www.researchgate.net/publication/367289692_Design_of_a_Single-DoF_Prosthetic_Hand_With_Practical_Maximum_Grip_Force_and_Grasp_Speed_for_ADLs_Using_Dual-Motor_Actuator)
- **Belter et al. 2013 comparison table:** bebionic uses a DC motor with lead screw and linkage per finger; Ottobock Michelangelo uses a cam design with links to all fingers. [Belter et al., JRRD 2013](https://www.eng.yale.edu/grablab/pubs/Belter_JRRD2013.pdf)
- **Prosthetic-hand patent:** a non-backdrivable finger gearbox lets the hand carry higher loads than a backdrivable one. Once an object is gripped, the motor need exert no further energy. [US20200306059A1](https://patents.google.com/patent/US20200306059A1)
- **Open-source 3D-printed lead-screw hand:** the motor works only during motion and supplies no holding torque, but the lead screw was not very durable. [timohueser/Prosthetic_Hand](https://github.com/timohueser/Prosthetic_Hand)
- **Electrostatic-clutch multiplexer hand** (arXiv 2025): a non-backdrivable lead screw (8 mm lead, 4-start, 2 mm pitch) holds the output and self-locks when friction angle exceeds lead angle. Tendons are 100 lb Power Pro line. [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5)

### Electrostatic and Electroadhesive Clutches

| Device | Force | Mass | Electrical | Notes | Source |
|---|---|---|---|---|---|
| Diller, Majidi, Collins, ICRA 2016 (ankle exoskeleton) | Up to 100 N per electrode pair; peak force across six stiffness levels 14–501 N | 1.5 g per electrode pair | 0.6 mW | Switches in under 30 ms; aluminized Mylar electrodes, Luxprint dielectric. From the abstract; full text not fetched | [Diller 2016](https://doi.org/10.1109/ICRA.2016.7487194), [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html) |
| DextrES (Hinchet et al., EPFL/ETH, UIST 2018), sliding metal strips | Up to 20 N per finger; EPFL press says 40 N (conflicting figures) | Glove under 8 g | 200 V (EPFL press) | Electrostatic brake | [EPFL DextrES](https://www.epfl.ch/labs/lmts/lmts-research/haptics/dextres), [EPFL news](https://actu.epfl.ch/news/ultra-light-gloves-let-users-touch-virtual-objec-3) |
| Hinchet & Shea textile clutch (Adv. Mater. Technol. 2019/2020) | 21 N/cm² frictional shear stress (EPFL lab page: up to 20 N/cm²) | 30 mg/cm² | 300 V; under 1.2 mW/cm² | High-permittivity P(VDF-TrFE-CTFE) dielectric | [Infoscience](https://infoscience.epfl.ch/record/273488), [textile-clutch page](https://www.epfl.ch/labs/lmts/lmts-research/haptics/textile-clutch) |
| 2022 follow-up glove (Adv. Intell. Syst.), five ESclutches | Up to 50 N kinesthetic feedback per finger | 28 g (per a 2026 survey) | Under 100 ms response (per the survey) | 1.3 mm thick | [DOAJ](https://doaj.org/article/6eb034e3195c40f28564d7c04bdd7893), [survey](https://arxiv.org/pdf/2607.13058) |
| Low-voltage ES clutch for haptics | 0.35–18.9 N/cm² | Not reported | Under 100 V | | [ResearchGate](https://www.researchgate.net/publication/385701234_Friction_tunable_electrostatic_clutch_with_low_driving_voltage_for_kinesthetic_haptic_feedback) |
| Thin-film haptic glove | 22 N max friction force | Not reported | 100 V | Clutch "instantly locks the tendon" | [ACM DL](https://dl.acm.org/doi/10.1145/3830398.3830725) |

- **Press coverage of the Diller work** says the clutch is 3–30x lighter than other clutches of equal holding force, uses 4–20x lower voltage than earlier electrostatic devices, and draws 340–750x less energy. Early prototypes showed "undesired sticking when the clutch was turned off". [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)
- **Diller's CMU thesis abstract** claims about 10x lower weight and 1000x lower power than conventional clutches. [Diller PhD thesis](https://kilthub.cmu.edu/articles/thesis/Design_Characterization_and_Implementation_of_Lightwieght_and_Energy-Efficient_Electroadhesive_Clutches_for_Robotics/7571279)
- **Rotary electroadhesive clutch** (JRCC, arXiv 2025, [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5)):
  - Runs at 1000 V; the PBI dielectric breaks down at 1200 V.
  - Observed failure mode: slip, at 212 N output.
  - A 5 ms delay lets residual holding force dissipate.
  - Average power under load is quoted as 2.4 mW in one section and 9.6 mW in another (inconsistent in the paper).

### Magnetorheological Clutches

- **MR-grease linear clutch hand exoskeleton** (arXiv 2025, [arXiv 2503.15915](https://arxiv.org/html/2503.15915v1)):
  - Peak holding force 380 N at 1.48 W (256.75 N/W). Other versions of the paper give 380.15 N at 1.68 W and 381.15 N at 1.38 W.
  - Off-state force about 7–8 N.
  - Four clutches together weigh 0.61 kg; the whole system weighs 1.12 kg.
  - Response and release times were not measured. Power-loss behavior is not addressed.
- **Non-motorized rescue hand exoskeleton** (related IEEE T-RO work): 1046 N peak holding force at 5 W for its MR actuator (press report). [Global Times](https://www.globaltimes.cn/page/202509/1344163.shtml)

### Spring-Applied Electromagnetic Brakes

Power-off brakes.

| Product | Torque | Size and mass | Source |
|---|---|---|---|
| Warner Electric XS series (manufacturer claims) | 1.5–50 N·cm (0.015–0.5 N·m) holding | Six sizes, 22–33.5 mm diameter; shafts up to 3.5, 4.5 and 6 mm. 0.5 N·m unit about 100 g; smallest as little as 27 g (torque not stated) | [Mining.com](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/), [Eureka](https://www.eurekamagazine.co.uk/content/updates/custom-brakes-are-the-smallest-on-the-market), [Machine Design](https://www.machinedesign.com/whats-inside/lightweight-brakes-tight-spaces) |
| Miki Pulley BXR-LE (low-energy spring-applied) | 0.06–3.20 N·m | Not given | [ThomasNet](https://news.thomasnet.com/fullstory/new-bxr-spring-applied-brakes-provide-versatility-in-space-and-weight-savings-40039431/) |
| Ogura micro holding brakes | Static torque in the single- to double-digit mN·m range | As small as 10 mm OD (designs to 8 mm) | [Machine Design](https://www.machinedesign.com/whats-inside/are-holding-brakes-shrinking) |
| Chain Tail "micro spring-applied power-off holding brake" (trade listing) | 0.04 N·m | Not given | [DirectIndustry trends](https://trends.directindustry.com/chain-tail-co-ltd/project-68134-184529.html) |
| VMA BXW | From 0.12 N·m | Not given | [DirectIndustry](https://www.directindustry.com/prod/vma-antriebstechnik-gmbh/product-50441-2263582.html) |

### Wrap-Spring Clutches

- **Electromechanical knee (KAFO) wrap-spring lock** (US6500138/US6834752, [US6834752](https://patents.google.com/patent/US6834752)):
  - A solenoid on the thigh strut moves the control collar/tang.
  - The patent claims bidirectional rotation, multiple locking positions, self-engagement and simple disengagement under load, all with very little energy.
  - Defaults to locked on power failure.
- **UMN thesis:** compared wrap-spring, magnetic-particle and ratchet brakes for an FES exoskeleton. [Brown, UMN thesis](https://conservancy.umn.edu/bitstream/handle/11299/254115/Brown_umn_0130M_24143.pdf?sequence=1)

### Layer and Fiber Jamming

- **Soft layer-jamming brake** (vacuum-controlled friction): proposed as a damper, brake or clutch for wearable rehabilitation devices. [Stanford, RA-L 2017](https://shape.stanford.edu/research/layerJamming/Layer_Jamming_RAL_2017.pdf)
- **Layer-jamming linear brake:** 19.37 N "per 11 mm" at 0.3 g, but needs vacuum. [ResearchGate](https://www.researchgate.net/publication/320343525_A_Soft_Controllable_High_Force_Density_Linear_Brake_Utilizing_Layer_Jamming)
- **Fiber jamming** tunes tensile stiffness (layer jamming tunes only bending stiffness), so a robotic leg used it for tendons. [arXiv 2308.01758](https://arxiv.org/pdf/2308.01758)
- **Hybrid tendon/pneumatic glove:** laminar jamming stiffens its joints; UHMWPE tendons rated 500 N. [Glasgow eprint](https://eprints.gla.ac.uk/325491/1/325491.pdf)

### Estimates

*Own calculations, not measurements.*

Torque and force needs come from the 0.18–0.30 N·m spool load. Fit ratings below are engineering judgment, not measured data.

| Mechanism | Fit to "few g per channel, 100 N" |
|---|---|
| Ratchet + pawl | Good. Wheel plus pawl likely 1–3 g in steel or POM; the actuator dominates mass |
| Capstan brake on one-way clutch | Good, if μ and wrap angle are designed (see below). Gives an inherent overload slip limit |
| Wedge/roller NBDC | Torque is right, mass is roughly 5–10x too high as built; a miniaturized roller version is conceivable |
| Worm / lead screw | Poor: removes backdrivability (a hard requirement) |
| Electroadhesive clutch | Very light, but needs 200–1000 V electronics; humidity, residual charge, breakdown and slip risks |
| MR clutch | Poor: mass and power |
| Spring-applied EM brake | Poor: too heavy, and draws power during normal free motion |
| Wrap-spring | Unproven at hand scale; no small off-the-shelf unit with release under load found |
| Layer / fiber jamming | Poor: needs a vacuum source, and 100 N needs large area |

**Gearbox limit (key scaling finding)**

- Pololu rates the micro metal gearbox at only 2 kg·cm (0.196 N·m) instantaneous for most ratios, and 2.5 kg·cm for 380:1 and 1000:1, and advises staying well below that ([Pololu gearmotor category](https://www.pololu.com/category/60/gear-motors)).
- At 100 N on a 3 mm spool the load is 0.30 N·m, about 1.5x that limit. 60 N (0.18 N·m) is already at it.
- A lock on the motor side of the N20 gearbox (motor-shaft brake, latching the motor, worm on the motor) would route the carry load through a gearbox not rated for it.
- The lock should ground the spool or tendon directly. This favors output-side ratchets, capstan brakes, output one-way clutches or tendon clamps.
- Assumption: the glove's N20 gearboxes have ratings similar to Pololu's. Clone N20 gearboxes may be weaker.

**Capstan sizing for Dyneema**

Dyneema is UHMWPE, like the Spectra Yale tested. Holding ratio e^(μθ), from the Yale data:

| Wraps | μ = 0.15 (sand-blasted Al) | μ = 0.08 (smooth surfaces) |
|---|---|---|
| 1 | 2.6 | 1.65 |
| 2 | 6.6 | 2.7 |
| 3 | 16.9 | 4.5 |

- For 100 N with 3 wraps on rough Al, the motor side would see about 6 N, i.e. about 0.018 N·m at r = 3 mm. A high-ratio N20 gearbox might hold this unpowered (unverified).
- μ depends on surface finish, wear, moisture and coatings, so holding margin is the main risk.

**Electroadhesive sizing** (from Hinchet & Shea's figures)

- At 21 N/cm², 100 N needs about 4.8 cm² of overlap, or about 10 cm² with a 2x safety factor.
- At 30 mg/cm², that is about 0.3 g of clutch film per channel, not counting housing and the shared high-voltage driver.
- A linear strip clutch also needs overlap length at least equal to the tendon excursion.

### Open Questions

- Diller 2016 full paper not fetched (CMU server refused the connection). Operating voltage, electrode area and measured release time are not verified.
- The "190 N" sometimes quoted for Diller could not be confirmed; the abstract says 100 N per electrode pair.
- No source gives the holding force or mass of the Fraunhofer SMA stepper drive, or of the SNU capstan brake (paper behind paywall).
- Not found: a miniature wrap-spring clutch datasheet (torque around 0.3 N·m, a few grams) or any wrap-spring lock used at hand scale.
- Not found: measured back-drive (unpowered holding) torque for N20 gearmotors. This decides whether a capstan brake can use the unpowered motor as its "anchor".

## Locks in Hand Exoskeletons and Gloves

Documented glove and orthosis locks are almost all ratchet/pawl or one-way-clutch/capstan types. Electrostatic locks appear only in haptic gloves (20–50 N per finger, 8–28 g). An MR clutch exoskeleton reached 380 N, but it weighs 0.61 kg and needs about 1.5 W. No public evidence was found that the Bioservo Ironhand or Carbonhand has a mechanical grip lock.

| Device | Lock | Reported result | Source |
|---|---|---|---|
| Nuada Glove (hybrid passive/active) | Electromechanical unit locks each finger | Claimed "up to 40 kg" | [PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/) |
| UCSD/NASA-motivated passive glove | Constant-torque-spring spool, ratchet, toggle pawl | Tested at 12–111 N cord tension; no separate emergency release | [US9750290B2](https://patents.google.com/patent/US9750290) |
| Gerez et al. body-powered exo-glove | Linear ratchet and locking lever on a spring-loaded differential | No external power | [ResearchGate](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement) |
| SNU Exo-Glove: capstan brake (IROS 2012) | Passive, zero-energy capstan brake | Overload slip limit set by wrap count | [IROS 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106) |
| SNU Exo-Glove Poly II | One-way clutch on the spool ("dual slack-enabling") | Spool keeps tension regardless of tendon condition at the end effector (per SNU) | [PDF](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_48929992ce8f430d9acdd99a856e8c6e.pdf) |
| Fraunhofer IWU hand exoskeleton | SMA pawl stepper, two tendons | Holds position with no energy | [Fraunhofer publica](https://publica.fraunhofer.de/handle/publica/486306) |
| Ratchet flexor-hinge orthosis (FHO), high-level SCI | Ratchet lever; button release | See below | [arXiv 2407.16095](https://www.arxiv.org/pdf/2407.16095), [Yonsei thesis](https://ir.ymlib.yonsei.ac.kr/bitstream/22282913/89167/1/T201305666.pdf) |
| MR hand exoskeleton | Four MR clutches | 380 N at about 1.5 W, 0.61 kg; static grip-endurance and carrying tests showed reduced muscle fatigue | [arXiv 2503.15915](https://arxiv.org/html/2503.15915v1) |
| DextrES (haptic, not assistive) | Electrostatic | 20 N per finger, under 8 g | [DextrES](https://www.epfl.ch/labs/lmts/lmts-research/haptics/dextres) |
| Hinchet 2022 ESclutch glove (haptic) | Electrostatic | 50 N per finger, 28 g, 1.3 mm thick, under 100 ms | [DOAJ](https://doaj.org/article/6eb034e3195c40f28564d7c04bdd7893), [survey](https://arxiv.org/pdf/2607.13058) |
| Thin-film glove (haptic) | Electrostatic | 22 N at 100 V; locks the tendon "instantly" | [ACM DL](https://dl.acm.org/doi/10.1145/3830398.3830725) |

**Nuada Glove details** ([pilot study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/))

- A unit under the forearm locks each finger in the grasping position. Tendons can retract into the unit as the fingers close but cannot pay back out.
- A smartwatch tap toggles between inactive (behaves like a normal glove) and active (lock).
- Claimed to hold objects "up to 40 kg". Locking "does not apply any additional force".
- Pilot: 63 first-time users; 98% (n = 54 evaluated) improved in at least one task; no accidents reported.
- Mass, actuator type and power-loss behavior are not reported.

**Ratchet FHO details** ([arXiv 2407.16095](https://www.arxiv.org/pdf/2407.16095))

- The wearer pushes a ratchet lever, with the other hand or against a fixed object, until the fingers reach the desired position.
- Tapping a button opens the ratchet and releases the grasp.
- Motivation: holding a grasp with tenodesis takes constant wrist-extension effort, which can be uncomfortable or painful.
- A related study evaluated the wrist-driven FHO in 24 people with C6/C7 tetraplegia (Kang et al., JRRD 2013).

**Body-powered prosthetic analogs for a tendon lock** ([Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf))

- APRL bistable cam: 30–40 N grip held at 0 N cable force; 10 N grip lost on engagement; release needs a re-pull at or above the hold force.
- TRS Sure-Lok cam cleat: 17 N grip lost on engagement.
- Yale capstan: needs no extra user action, but cannot fully free the tendon and releases slowly.

### Estimates

*Own calculations, not measurements.*

- **Most field-proven pattern** for holding a hand closed at zero power: a one-way element (ratchet, one-way clutch or bistable cam) that lets the tendon wind in freely and blocks pay-out.
- **Ratchets appear to reach this glove's force range** with modest hardware (Nuada 40 kg claim, UCSD 111 N tests). Neither source reports lock mass, so this is inference.
- **Every ratchet or cam lock reported loses some grip force on engagement:** 10–17 N in the APRL and TRS bench tests. This matters less for a hook-grip carry than for a precision pinch, because the load itself pulls the fingers into the lock.
- **Lost motion** (tooth pitch, idle angle) should still be minimized so the fingers do not "drop" noticeably at lock-in.
- **APRL-type re-pull release is a poor fit:** at 100 N the N20 gearbox is already beyond its rating. A release without over-pull is preferable, e.g. a pawl lifted by its own actuator after the motor takes up a little load, or a capstan released by motor pay-out.

### Open Questions

- Not found: lock details for Hand of Hope, the SPAR glove or the X-Glove. No evidence that they use carry locks, but their drive internals were not confirmed.
- No independent measurement of Nuada's 40 kg claim, its lock mechanism type or its fail behavior.
- No confirmed public information on whether Ironhand/Carbonhand or SoftHand Pro hold grip via a non-backdrivable drive.
- SoftHand 2 Pro is listed with a Maxon DCX16s, 83:1, 491 g ([JNER table](https://jneuroengrehab.biomedcentral.com/articles/10.1186/s12984-020-00741-y/tables/1)), but backdrivability is not stated.
- Not found: bebionic or i-Limb documentation confirming power-off holding. Only the bebionic lead-screw drive is documented.
- Bioservo Ironhand is a tendon glove with palm and finger pressure sensors and a backpack power pack; Ironhand 2.0 was released June 2021. None of the product coverage found mentions a mechanical grip lock. [The Robot Report](https://www.therobotreport.com/ironhand-robotic-glove-uses-faulhaber-drives-reduce-worker-strain/), [New Equipment Digest](https://newequipment.com/home/product/55121676/72880-bioservo-technologies-ironhand-20)

## Fail-Safe Release

No clause-level requirement for "carry locks" on hand exoskeletons was found. IEC 80601-2-78 (medical RACA robots), ISO 13482 (personal care robots) and ASTM F3540 (exoskeleton hazards) are the frameworks, and power failure or unintended shutdown is a recognized hazard. In practice, designers use three safeguards:

1. An overload slip or breakaway limit.
2. A lock that the wearer or a mechanical tab can always release.
3. A deliberate choice between fail-open and fail-locked.

### Standards

| Document | Relevance | Source |
|---|---|---|
| IEC 80601-2-78 | Rehabilitation, assessment, compensation and alleviation (RACA) medical robots; includes an upper-extremity exoskeleton example. Ed. 1.1 (2024-03) is current | [Preview (VDE)](https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec80601-2-78{ed1.1}b.pdf) |
| ASTM F3540-21 | Hazard guide for designing exoskeletons; points to IEC 60601, IEC 80601-2-78 and ISO 13482 for further hazards | [ASTM F3540 (iTeh)](https://standards.iteh.ai/catalog/standards/astm/911b5ccd-415b-4005-9fde-3c3cffb3dbf2/astm-f3540-21) |
| Student standards summary (non-authoritative) | Lists "Power Failure or Unintended Shutdown" as a hazard, with passive brakes and stored power as mitigations | [CMU MRSD Team C](https://mrsdprojects.ri.cmu.edu/2021teamc/wp-content/uploads/sites/52/2021/11/TeamC_StdsRegs.pdf) |

### Release and Failure Behavior in Existing Locks

| Lock | Behavior | Source |
|---|---|---|
| SNU capstan brake | Back-drivable again above the maximum brake force, tuned by wrap count. Intrinsic overload release | [IROS 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106) |
| TRS manual cable lock | Needs a re-pull to disengage. Prevents dropping an object if the lock is disabled, but costs effort | [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |
| Gemmell capstan lock | Releases when tension is relaxed | [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |
| Capstan with self-overlapping cable | Permanent lock, the authors' explicit trapping failure mode. Prevented with sleeve lips and a fillet radius of ≥1.5x the cable diameter | [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |
| APRL pull-to-release | Too hard a grip needed so much release force that the actuation tendon broke twice in testing | [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf) |
| Knee wrap-spring orthosis | Defaults to locked on power failure, desirable for knee stance stability | [US6834752](https://patents.google.com/patent/US6834752) |
| Ratchet FHO | Button tap | [arXiv 2407.16095](https://www.arxiv.org/pdf/2407.16095) |
| UCSD ratchet glove | Only release is the wearer's toggle; the patent cites low electromechanical complexity as the safety rationale | [US9750290B2](https://patents.google.com/patent/US9750290) |
| Nuada | Lock adds no grip force, so no crushing risk (per Nuada); fail behavior not described | [PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/) |
| Electrostatic and MR clutches | Lose holding force when power is removed. JRCC inserts a 5 ms delay for residual force to decay; early Collins-lab prototypes showed "undesired sticking" when off | [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5), [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html) |

### Estimates

*Own calculations, not measurements.*

- **Both conventions carry risk.** Fail-open drops the carried load. Fail-locked (the knee convention) can trap the hand closed on a handle.
- **Safer default for a glove:** since a hook-grip carry can be put down, use a lock that holds at zero power and also:
  - Always has a purely mechanical release reachable by the other hand (e.g. a pull-tab or lever that lifts the pawl or frees the clutch race, like the TRS rocker or FHO button).
  - Has an overload breakaway above the design load (e.g. 1.3–1.5x the 100 N design tension), like the SNU capstan's slip limit or a calibrated shear or slip element, so a snagged load cannot over-tension the fingers.
  - Has a pawl or release that works with the load on, or a firmware sequence in which the motor briefly takes up tension before the pawl lifts.
- **Release per channel:** each channel independently, plus a single "all-release" (mechanical cable to all four pawls). This frees one finger without dropping the load.
- **Avoid** locks whose release needs more tendon force than the hold force (APRL-style toggles) and geometries that can self-tangle (capstans without lips or fillets).

### Open Questions

- These notes describe the release of the TRS lock in two ways: a manual switch in one place, a second pull in another. Check Gemmell et al. 2016 before relying on either.
- Full text of IEC 80601-2-78 and ISO 13482 not obtained. Their explicit requirements on release time, release force or power-loss behavior for hand devices are unknown.
- A statement that only part of the ISO 13482 hazard list applies to exoskeletons came from a search summary with no confirmed source; it is omitted from the findings.
- Not found: published glove-specific failure statistics (e.g. trapped-hand incidents).

## Off-the-Shelf Parts

- **Lightest pawl actuators:** SMA wire (sub-gram, about 0.3–1 A, 1 s actuation) and latching or bistable solenoids.
- **Too heavy** for "a few grams per channel": small push-pull solenoids, about 12–13 g.
- **Drawn-cup roller clutches:** under-rated at 3 mm (0.06–0.18 N·m), adequate at 4–6 mm bore (0.34–1.76 N·m).
- **Spring-applied micro brakes:** 27–100 g.
- **Manual cable locks:** BOA-type ratchet reels and micro cam cleats are proven, but working-load data are sparse.

### Parts Table

| Part | Type | Specs | Price | Source |
|---|---|---|---|---|
| Adafruit Mini Push-Pull Solenoid 5 V (#2776) | Solenoid | 12.6 g; 3 mm throw at about 80 g | $4.95 (1–9 units), $3.96 (100+) | [Adafruit](https://www.adafruit.com/products/2776) |
| Weilong WL0837 | Latching solenoid | 300 gf; 3–5 mm stroke; 12 V rated (3.6 V minimum); mass not listed | Not found | [DirectIndustry](https://www.directindustry.com/prod/weilong-intelligent-technology-dongguan-co-ltd/product-4620622-2851587.html) |
| GeePlus miniature latching solenoids | Latching solenoid | From 4 × 8 × 15 mm | Not found | [GlobalSpec](https://datasheets.globalspec.com/ds/geeplus/model-t1l-1253/2e1f1b6d-4c88-4e0b-9dab-30244ac64f22) |
| TLX bistable latching solenoid | Latching solenoid | 5 mm stroke, 12 V | Not found | [TLX datasheet](https://static.tlxtech.com/files/Bistable-Latching-Solenoid-Data-Sheet.pdf) |
| NanoMuscle NM706-Super (retired) | SMA actuator | 1.1 g; 4 mm stroke at 3.5 V / 410 mA; moves up to 70 g | Not found | [Core Electronics](https://core-electronics.com.au/muscle-wire-actuator-nm706-super-nanomuscle.html), [Miga tech note](https://www.mouser.com/datasheet/2/830/NM706-Super-TechNote-1129366.pdf) |
| MigaOne (now discontinued) | SMA actuator | 3/8" stroke at 2.5 lbf; under 0.5 oz | $39.95 (older pricing) | [Electronic Design](https://www.electronicdesign.com/electromechanical/sma-actuator-replaces-motors-and-solenoids) |
| Miga Aero (space) | SMA actuator | 13 mm stroke; 20 or 40 N | Not found | [NASA NTRS](https://ntrs.nasa.gov/citations/20130014110) |
| INA/Schaeffler HF0306 | Drawn-cup roller clutch | 3 mm bore, 6.5 mm OD, 6 mm wide. Schaeffler: 0.06 N·m (HF0306-KF-R); RS and Misumi: 0.18 N·m (HF0306-KF(-L564)). Rating basis differs or is unexplained | Not found | [Schaeffler](https://medias-at.schaeffler.com/en/product/rotary/rolling-and-plain-bearings/roller-clutches/drawn-cup-roller-clutch-without-bearing-arrangement/hf0306-kf-r-l564/p/407359), [RS 174-1068](https://my.rs-online.com/web/p/sprag-clutch-bearings/1741068) |
| HF0406KF | Drawn-cup roller clutch | 4 mm bore, 8 mm OD; 0.34 N·m (reseller listing) | Not found | [MRO Supply](https://www.mrosupply.com/clutches-and-brakes/2165089_hf0406kf_ina-bearing/) |
| HF0612-KF-L564 | Drawn-cup roller clutch | 1.76 N·m (distributor) | Not found | [Albeco](https://www.albeco.com.pl/en/product/1CIX3/drawn-cup-roller-clutch-hf0612-kf-l564-ina.html) |
| HF0812-L564 | Drawn-cup roller clutch | 3.15 N·m (Schaeffler) | Not found | [Schaeffler HF0812](https://medias-at.schaeffler.com/en/produit/rotary/roulements-et-paliers-lisses/roues-libres/roue-libre-sans-palier-radial/hf0812-l564/p/407312) |
| Warner XS | Power-off brake | 0.015–0.5 N·m; 27–100 g | Not found | [Mining.com](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/) |
| Miki BXR-LE | Power-off brake | From 0.06 N·m | Not found | [ThomasNet](https://news.thomasnet.com/fullstory/new-bxr-spring-applied-brakes-provide-versatility-in-space-and-weight-savings-40039431/) |
| Ogura micro brakes | Power-off brake | 8–10 mm OD; mN·m range | Not found | [Machine Design](https://www.machinedesign.com/whats-inside/are-holding-brakes-shrinking) |
| Harken 471 Micro Carbo-Cam | Cam cleat | 68 kg max working load, 136 kg breaking; 3–6 mm line | Not found | [Sailrite](https://sailrite.com/Harken-Micro-Carbo-Cam-Cleat) |
| Clamcleat CL266 Mini Line-Lok | Cleat | 1–3 mm line; no holding-load rating published | Not found | [Clamcleat](https://www.clamcleat.com/mini-line-lok.html) |

### SMA Wire

Dynalloy Flexinol technical data (manufacturer guideline values). Contraction takes about 1 s at the listed current and is faster at higher current. [Flexinol technical data (RobotShop mirror)](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)

| Wire dia. | Resistance | Max pull | Current | Cool time LT (70 °C) / HT (90 °C) |
|---|---|---|---|---|
| 0.004" (0.10 mm) | 3.0 Ω/in | 150 g | 180 mA | 0.8 / 0.4 s |
| 0.005" (0.13 mm) | 1.8 Ω/in | 230 g | 250 mA | 1.6 / 0.9 s |
| 0.006" (0.15 mm) | 1.3 Ω/in | 330 g | 400 mA | 2.0 / 1.2 s |
| 0.008" (0.20 mm) | 0.8 Ω/in | 590 g | 610 mA | 3.5 / 2.2 s |
| 0.010" (0.25 mm) | 0.5 Ω/in | 930 g | 1000 mA | 5.5 / 3.5 s |

- **Cycle life:** Dynalloy says tens of millions of cycles are reasonable within its guidelines. Higher stress or strain may cut life to hundreds or a few thousand cycles.
- **RobotShop listings:** 150 µm HT wire at 410 mA, 321 g pull; 250 µm HT at 1050 mA, 891 g. [RobotShop 150 µm HT](https://www.robotshop.com/products/dynalloy-muscle-wires-actuator-wire-150-m-ht-5m)

### BOA Reels

- A spool in a housing with a load-holding mechanism (pawl and teeth). Some dials release by "pull up for fast release".
- One BOA lace is rated at 250 kg tensile strength (a breaking strength, not a working load). Not found: published working tension.
- Sources: [US9408437](https://patents.google.com/patent/US9408437), [BOA TSL Smart page](https://www.boafit.com/en-us/products/tsl-smart/2455.html), [Salomon BOA guide](https://www.salomon.com/en-us/sg/a/boa-alpine-ski-snowboard-and-nordic-boots-a-comprehensive-guide)

### Estimates

*Own calculations, not measurements.*

- **SMA pawl release energy** (from the Flexinol table): 50 mm of 0.15 mm Flexinol is about 2.6 Ω and, at 0.4 A, about 1.0 V and 0.4 W. A 1 s release pulse is about 0.4 J and pulls about 3 N.
- **That pull lifts a lightly loaded pawl**, not one jammed under 100 N friction. Firmware should slightly back-drive or take up load with the motor before lifting the pawl, or the pawl should self-release geometrically under a small actuator force.
- **Cycle rate:** re-engagement by return spring or bistable toggle is fast, but SMA cooling (1.2–2 s) limits how quickly it can cycle again.
- **Solenoids:** at 12.6 g, one push-pull solenoid per channel would exceed the mass of the N20 motor. SMA wire, or a single small latching solenoid shared across channels by linkage, fits "few grams per channel" better.
- **Roller clutch on a 3 mm spool shaft:** HF0306 is under-rated for 0.30 N·m. HF0406 (0.34 N·m) is marginal. HF0612 (1.76 N·m) gives about 6x margin.
- **Switchable one-way clutch:** ground the clutch's outer race through a releasable latch (pawl, SMA pin or lever). The race spins freely when unlatched (backdrivable) and blocks pay-out when latched. This reads SNU's two-clutch capstan brake as implying the approach; the authors do not state it.
- **Commercial micro brakes** do not fit the goal: 27–100 g, spring-applied (need power to release), fail-locked.

### Open Questions

- Not found: current prices for the HF-series clutches, latching micro solenoids, or SMA wire per meter.
- Not found: measured working-load rating for BOA reels or for micro cleats on 1 mm Dyneema. Dyneema's low friction makes cleat slip likely, but no data was found.
- Not found: mass of the HF0406 and HF0612 clutches.

## Options for This Glove

| Rank | Option | Summary |
|---|---|---|
| First | Output-side, per-spool ratchet (or toothed spool rim) | Spring-engaged pawl released by a short SMA wire or latching micro-solenoid; independent mechanical pull-tab release; overload breakaway; motor takes up load briefly before release |
| Second | Passive capstan brake on a latchable one-way clutch (SNU/Yale lineage) | Released by motor pay-out; continuous (stepless) holding; built-in slip limit |
| Long-term | Electroadhesive clutch | Lightest, but needs high-voltage electronics and does not hold if power is lost |
| Not recommended | Worm or lead-screw drives, spring-applied EM brakes, MR clutches, jamming | See below |

**Supporting findings**

- Ratchet/pawl glove locks reach this glove's force range: UCSD tests to 111 N cord tension with 1 mm UHMWPE, and Nuada claims 40 kg. [US9750290B2](https://patents.google.com/patent/US9750290), [PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/)
- Capstan brakes need no energy, are designed for wearable robotic hands, and slip above a designed limit. Yale measured holding ratios with UHMWPE line, a 10 N grip drop on engagement, and slow slip-driven release. [IROS 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106), [Gemmell 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- Electroadhesive clutches: 1.5 g per 100 N (Diller, abstract); 21 N/cm² at 300 V and 30 mg/cm² (Hinchet). They need hundreds of volts, have a dielectric breakdown limit (1200 V for PBI in JRCC), and early prototypes showed residual-charge "sticking". [Diller 2016](https://doi.org/10.1109/ICRA.2016.7487194), [Infoscience](https://infoscience.epfl.ch/record/273488), [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5), [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)
- Micro gearbox instantaneous torque limit is about 0.2 N·m, below the 0.3 N·m carry torque. [Pololu](https://www.pololu.com/category/60/gear-motors)

### Estimates

*Own calculations, not measurements.*

**1. Recommended: output-side ratchet and pawl, actuated pawl, manual override**

- **Placement:** teeth on the spool flange (or a separate ratchet wheel keyed to the spool), so the carry load bypasses the N20 gearbox.
- **Pawl:** steel or hardened, spring-biased toward engaged. Arm it only on a "carry" command, by a latching solenoid or bistable toggle. Normal use then stays fully backdrivable, with no ratcheting noise or drag.
- **Release sequence:** the motor winds about 1 tooth to unload the pawl, the SMA or solenoid lifts it, then the motor pays out.
- **Manual release:** a Bowden pull-tab on each pawl, plus a shared "all-release" cable.
- **Resolution:** at r = 3 mm, a 24–36-tooth wheel gives 0.5–0.8 mm of tendon per tooth.
- **Mass:** plausibly about 2–4 g per channel including SMA wire. No source measured it.

**2. Alternative: capstan brake plus latchable one-way clutch**

- Two to three wraps of Dyneema on a roughened (sand-blasted) drum reduce the load on motor and gearbox by about 6–17x at μ = 0.15.
- The overload slip limit is inherent. Release is controlled motor pay-out, with no extra actuator.
- Risks: μ variability (wear, sweat, coatings), grip drop at engagement, and the need to verify that an unpowered N20 holds the residual few newtons.
- Use an HF0406- or HF0612-class clutch rather than HF0306.

**3. Future or advanced: electroadhesive strip clutch per tendon**

- Lightest option: sub-gram film for 100 N at 21 N/cm² over about 5–10 cm². Draws only µW–mW to hold.
- Needs a shared 200–1000 V driver, humidity and wear testing, and bipolar or AC drive to avoid residual-charge sticking.
- Does not hold if power fails: safe against trapping, but drops the load.

**4. Not recommended**

| Option | Reason |
|---|---|
| Worm or lead-screw drive | Defeats the backdrivability requirement |
| Motor-side brakes | Overload the N20 gearbox |
| Spring-applied EM micro-brakes | 27–100 g, need power to release, fail-locked |
| MR clutches | About 150 g and about 1.5 W per channel |
| Layer or fiber jamming | Needs a vacuum source |
| APRL-style pull-to-release cams | Release needs over-pull beyond the hold tension |

**5. Safety architecture (all options)**

- Hold at zero power.
- Independent mechanical release per channel and for all channels together.
- Overload breakaway at about 1.3–1.5x design tension.
- Lock armed only on explicit "carry" intent.
- Release works with load on.
- Firmware watchdog that releases on fault only when the hand is unloaded or the wearer confirms, to avoid dropping a load unexpectedly.

### Open Questions

- No measured mass or holding test exists for a glove-scale SMA-released pawl at 100 N. Bench tests of pawl release force under load and lock-in grip drop are needed.
- Unmeasured in the literature found: unpowered N20 back-drive torque, μ for Dyneema on candidate capstan surfaces, and electroadhesive performance in sweat or humidity.

## References

### Papers

- Gerez et al., **Body-powered exo-glove**. [[Paper]](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement)
- Carabello, Pagel, Drossel, **Fraunhofer IWU SMA stepper drive**, SMASIS 2024. [[Record]](https://publica.fraunhofer.de/handle/publica/486306)
- **Fraunhofer IWU SMA stepper drive**, *EMBC*, 2025. [[DOI]](https://doi.org/10.1109/embc58623.2025.11253159)
- **Non-back-drivable clutch paper**, 2024. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/)
- In, Kang, Cho, **Capstan brake: passive brake for tendon-driven mechanism**, *IROS*, 2012. [[DOI]](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106) [[Record]](https://researchr.org/publication/InKC12/bibtex)
- Kang, In, Cho, **Design of a passive brake mechanism for tendon driven devices**, *Int. J. Precis. Eng. Manuf.*, 2012. [[Record]](https://doi.org/10.1007/s12541-012-0196-y)
- **Gemmell et al. 2016**, *EMBC*, 2016. [[Paper]](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- **SNU Exo-Glove Poly II**. [[Paper]](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_48929992ce8f430d9acdd99a856e8c6e.pdf)
- **Miniaturized non-back-drivable mechanism**. [[Paper]](https://www.researchgate.net/publication/229478432_Miniaturized_non-back-drivable_mechanism_for_robotic_applications)
- **Dual-motor prosthetic hand**. [[Paper]](https://www.researchgate.net/publication/367289692_Design_of_a_Single-DoF_Prosthetic_Hand_With_Practical_Maximum_Grip_Force_and_Grasp_Speed_for_ADLs_Using_Dual-Motor_Actuator)
- **Belter et al. 2013**, *JRRD*, 2013. [[Paper]](https://www.eng.yale.edu/grablab/pubs/Belter_JRRD2013.pdf)
- **Electrostatic-clutch multiplexer hand (JRCC)**, arXiv 2501.08469, 2025. [[Paper]](https://arxiv.org/html/2501.08469v5)
- Diller, Majidi, Collins, **A lightweight, low-power electroadhesive clutch and spring for exoskeleton actuation**, *ICRA*, 2016. [[Paper]](https://doi.org/10.1109/ICRA.2016.7487194)
- Diller, **Diller PhD thesis**, CMU (KiltHub). [[Thesis]](https://kilthub.cmu.edu/articles/thesis/Design_Characterization_and_Implementation_of_Lightwieght_and_Energy-Efficient_Electroadhesive_Clutches_for_Robotics/7571279)
- Hinchet & Shea, **Textile electrostatic clutch**, *Adv. Mater. Technol.*, 2019/2020. Infoscience 273488. [[Record]](https://infoscience.epfl.ch/record/273488)
- **2022 ESclutch glove**, *Adv. Intell. Syst.*, 2022. [[Record]](https://doaj.org/article/6eb034e3195c40f28564d7c04bdd7893)
- **Electrostatic actuators survey**, arXiv 2607.13058, 2026. [[Paper]](https://arxiv.org/pdf/2607.13058)
- **Low-voltage ES clutch for haptics**. [[Paper]](https://www.researchgate.net/publication/385701234_Friction_tunable_electrostatic_clutch_with_low_driving_voltage_for_kinesthetic_haptic_feedback)
- **Thin-film haptic glove**, *ACM DL*. [[Paper]](https://dl.acm.org/doi/10.1145/3830398.3830725)
- **MR-grease linear clutch hand exoskeleton**, arXiv 2503.15915, 2025. [[Paper]](https://arxiv.org/html/2503.15915v1)
- Brown, **UMN thesis**. [[Thesis]](https://conservancy.umn.edu/bitstream/handle/11299/254115/Brown_umn_0130M_24143.pdf?sequence=1)
- **Layer jamming brake**, *RA-L*, 2017. [[Paper]](https://shape.stanford.edu/research/layerJamming/Layer_Jamming_RAL_2017.pdf)
- **Layer-jamming linear brake**. [[Paper]](https://www.researchgate.net/publication/320343525_A_Soft_Controllable_High_Force_Density_Linear_Brake_Utilizing_Layer_Jamming)
- **Fiber jamming for robotic leg tendons**, arXiv 2308.01758. [[Paper]](https://arxiv.org/pdf/2308.01758)
- **Hybrid tendon/pneumatic glove**, Glasgow eprint. [[Paper]](https://eprints.gla.ac.uk/325491/1/325491.pdf)
- **Nuada pilot study**. [[Paper]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/)
- **Ratchet flexor-hinge orthosis**, arXiv 2407.16095. [[Paper]](https://www.arxiv.org/pdf/2407.16095)
- **Yonsei thesis**. [[Thesis]](https://ir.ymlib.yonsei.ac.kr/bitstream/22282913/89167/1/T201305666.pdf)
- **JNER table** (SoftHand 2 Pro). [[Table]](https://jneuroengrehab.biomedcentral.com/articles/10.1186/s12984-020-00741-y/tables/1)

### Patents

- Carey & Robinson, **UCSD passive glove exoskeleton**, US9750290B2, 2017. [[Patent]](https://patents.google.com/patent/US9750290)
- **SMA pawl latch**, US8341958. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8341958)
- **Recliner-joint SMA pawl release**, US7931337. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7931337)
- **Wearable neck/shoulder assist**, US12622800. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12622800)
- **Locking cable patent**, US5800571. [[Patent]](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5800571)
- **Prosthetic-hand non-backdrivable gearbox**, US20200306059A1. [[Patent]](https://patents.google.com/patent/US20200306059A1)
- **Knee wrap-spring lock**, US6834752. [[Patent]](https://patents.google.com/patent/US6834752)
- **BOA reel lacing**, US9408437. [[Patent]](https://patents.google.com/patent/US9408437)

### Datasheets and Manuals

- **Flexinol technical data** (RobotShop mirror). [[Datasheet]](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)
- **RobotShop 150 µm HT**. [[Listing]](https://www.robotshop.com/products/dynalloy-muscle-wires-actuator-wire-150-m-ht-5m)
- **NanoMuscle NM706-Super**. [[Listing]](https://core-electronics.com.au/muscle-wire-actuator-nm706-super-nanomuscle.html) [[Tech note]](https://www.mouser.com/datasheet/2/830/NM706-Super-TechNote-1129366.pdf)
- **Adafruit Mini Push-Pull Solenoid**. [[Listing]](https://www.adafruit.com/products/2776)
- **Weilong WL0837**. [[Listing]](https://www.directindustry.com/prod/weilong-intelligent-technology-dongguan-co-ltd/product-4620622-2851587.html)
- **GeePlus miniature latching solenoids**. [[Datasheet]](https://datasheets.globalspec.com/ds/geeplus/model-t1l-1253/2e1f1b6d-4c88-4e0b-9dab-30244ac64f22)
- **TLX bistable latching solenoid**. [[Datasheet]](https://static.tlxtech.com/files/Bistable-Latching-Solenoid-Data-Sheet.pdf)
- **Schaeffler HF0306-KF-R**. [[Listing]](https://medias-at.schaeffler.com/en/product/rotary/rolling-and-plain-bearings/roller-clutches/drawn-cup-roller-clutch-without-bearing-arrangement/hf0306-kf-r-l564/p/407359)
- **RS 174-1068**. [[Listing]](https://my.rs-online.com/web/p/sprag-clutch-bearings/1741068)
- **HF0406KF**, MRO Supply. [[Listing]](https://www.mrosupply.com/clutches-and-brakes/2165089_hf0406kf_ina-bearing/)
- **HF0612-KF-L564**, Albeco. [[Listing]](https://www.albeco.com.pl/en/product/1CIX3/drawn-cup-roller-clutch-hf0612-kf-l564-ina.html)
- **Schaeffler HF0812**. [[Listing]](https://medias-at.schaeffler.com/en/produit/rotary/roulements-et-paliers-lisses/roues-libres/roue-libre-sans-palier-radial/hf0812-l564/p/407312)
- **Pololu gearmotor category**. [[Listing]](https://www.pololu.com/category/60/gear-motors)
- **Harken 471 Micro Carbo-Cam**, Sailrite. [[Listing]](https://sailrite.com/Harken-Micro-Carbo-Cam-Cleat)
- **Clamcleat CL266 Mini Line-Lok**. [[Listing]](https://www.clamcleat.com/mini-line-lok.html)

### Standards and Regulations

- **IEC 80601-2-78** preview, VDE, 2024. [[Preview]](https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec80601-2-78{ed1.1}b.pdf)
- **ASTM F3540-21**, iTeh. [[Record]](https://standards.iteh.ai/catalog/standards/astm/911b5ccd-415b-4005-9fde-3c3cffb3dbf2/astm-f3540-21)
- **CMU MRSD Team C standards doc**, 2021. [[Document]](https://mrsdprojects.ri.cmu.edu/2021teamc/wp-content/uploads/sites/52/2021/11/TeamC_StdsRegs.pdf)

### Other

- **UC tech-transfer listing**. [[Page]](https://techtransfer.universityofcalifornia.edu/NCD/25594.html)
- **New Dexterity GitHub**. [[Repository]](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
- **Fraunhofer IWU project page**. [[Page]](https://www.iwu.fraunhofer.de/en/projects/customized-exoskeletons-with-sma-drive.html)
- **SNU wearables page**. [[Page]](https://www.biorobotics.snu.ac.kr/wearables-prosthetics)
- **timohueser/Prosthetic_Hand**. [[Repository]](https://github.com/timohueser/Prosthetic_Hand)
- **TechXplore**, electroadhesive ankle clutch, 2016. [[Article]](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)
- **EPFL DextrES page**. [[Page]](https://www.epfl.ch/labs/lmts/lmts-research/haptics/dextres)
- **EPFL news**. [[Article]](https://actu.epfl.ch/news/ultra-light-gloves-let-users-touch-virtual-objec-3)
- **EPFL textile-clutch page**. [[Page]](https://www.epfl.ch/labs/lmts/lmts-research/haptics/textile-clutch)
- **Global Times**, MR rescue hand exoskeleton. [[Article]](https://www.globaltimes.cn/page/202509/1344163.shtml)
- **Mining.com release**, Warner XS brakes. [[Article]](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/)
- **Eureka**, Warner XS brakes. [[Article]](https://www.eurekamagazine.co.uk/content/updates/custom-brakes-are-the-smallest-on-the-market)
- **Machine Design**, lightweight brakes. [[Article]](https://www.machinedesign.com/whats-inside/lightweight-brakes-tight-spaces)
- **Machine Design, "Are holding brakes shrinking"**. [[Article]](https://www.machinedesign.com/whats-inside/are-holding-brakes-shrinking)
- **ThomasNet**, Miki Pulley BXR brakes. [[Article]](https://news.thomasnet.com/fullstory/new-bxr-spring-applied-brakes-provide-versatility-in-space-and-weight-savings-40039431/)
- **Chain Tail micro brake**, DirectIndustry trends. [[Listing]](https://trends.directindustry.com/chain-tail-co-ltd/project-68134-184529.html)
- **VMA BXW**, DirectIndustry. [[Listing]](https://www.directindustry.com/prod/vma-antriebstechnik-gmbh/product-50441-2263582.html)
- **Electronic Design**, MigaOne SMA actuator. [[Article]](https://www.electronicdesign.com/electromechanical/sma-actuator-replaces-motors-and-solenoids)
- **NASA NTRS**, Miga Aero. [[Record]](https://ntrs.nasa.gov/citations/20130014110)
- **The Robot Report**, Ironhand. [[Article]](https://www.therobotreport.com/ironhand-robotic-glove-uses-faulhaber-drives-reduce-worker-strain/)
- **New Equipment Digest**, Ironhand 2.0. [[Article]](https://newequipment.com/home/product/55121676/72880-bioservo-technologies-ironhand-20)
- **BOA TSL Smart page**. [[Page]](https://www.boafit.com/en-us/products/tsl-smart/2455.html)
- **Salomon BOA guide**. [[Page]](https://www.salomon.com/en-us/sg/a/boa-alpine-ski-snowboard-and-nordic-boots-a-comprehensive-guide)
