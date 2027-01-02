# Carry-lock (per-tendon locking, clutch and brake) mechanisms for a wearable tendon-driven grip glove

Design load used for all scaling below: hook-grip carry of ~10 kg, i.e. 60-100+ N tension per Dyneema tendon, wound on a 3 mm radius spool driven by an N20-class gearmotor (10-12 g). Required holding torque at the spool = F x r = 60 N x 3 mm = 0.18 N·m, up to 100 N x 3 mm = 0.30 N·m (0.36 N·m at 120 N). These are my own calculations from the stated design values. They are used below to size each mechanism.

---

## Q1. Which mechanisms have been used in exoskeletons, prosthetic hands and hand orthoses to hold position or tension without power, and how do they compare quantitatively?

### Takeaway
Seven families of lock have been used to hold load with little or no power: ratchet/pawl (manual, motor, SMA or solenoid release), capstan brakes on one-way clutches, wedge/roller non-backdrivable clutches, worm/lead-screw drives, electroadhesive clutches, MR clutches and spring-applied EM brakes. Jamming and wrap-spring locks exist, but I found no example sized for a hand. At 0.18-0.30 N·m per spool, only ratchet/pawl locks, capstan-plus-one-way-clutch brakes and thin electroadhesive clutches plausibly reach "a few grams per channel". Commercial EM brakes and MR clutches carry 25-150 g per channel. Worm and lead-screw drives give up backdrivability.

### Cited Findings

**Ratchet-and-pawl (manual, motor, SMA, solenoid)**
- UCSD passive glove exoskeleton (Carey & Robinson, US9750290B2, priority 16 Sep 2015, granted 5 Sep 2017). A constant-torque spring winds a cable spool. A pawl on the spool's ratchet gear is engaged or freed by a manual toggle lever (ovalized dowel). When engaged, cable can wind in during flexion but cannot pay out, so the grasp locks once cable tension balances spring torque. To release, the user flips the toggle and opens the hand. The cord is 1 mm UHMWPE with PU coating, 1472 N strength. Cord tensions tested were 12, 22, 67, 90 and 111 N, and grip force was generally lower than cord tension. The patent describes no separate safety release; the toggle is the only release. — [US9750290B2 (Google Patents)](https://patents.google.com/patent/US9750290); [UC tech-transfer listing](https://techtransfer.universityofcalifornia.edu/NCD/25594.html)
- Gerez/Liarokapis body-powered exo-glove: a spring-loaded differential "can be efficiently locked in different positions using a linear ratchet and a locking lever" with no external power. — [Gerez et al., ResearchGate](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement); [New Dexterity GitHub](https://www.github.com/newdexterity/Body-Powered-Exoskeleton-Glove)
- Fraunhofer IWU bidirectional SMA-actuated stepper drive for a hand exoskeleton (Carabello, Pagel, Drossel; SMASIS Sept 2024, plus an EMBC 2025 paper). Gears, levers, pawls and SMA wire advance a set angle on each heating step. The drive winds and unwinds artificial tendons and holds position "without energy". I found no published holding force or mass. — [Fraunhofer publica](https://publica.fraunhofer.de/handle/publica/486306); [Fraunhofer IWU project page](https://www.iwu.fraunhofer.de/en/projects/customized-exoskeletons-with-sma-drive.html); [EMBC 2025 DOI](https://doi.org/10.1109/embc58623.2025.11253159)
- In a non-SMA, non-glove patent, SMA-driven pawls are an established latch architecture: contracting SMA wire pivots a pawl out of a ratchet, and a return spring or a second SMA wire re-engages it. — [US8341958](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8341958); a recliner-joint SMA pawl release: [US7931337](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7931337)
- A wearable neck/shoulder assist locks a wire-winding frame with a pawl on sloped ratchet teeth and names a solenoid as one power-unit option. — [US12622800](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12622800)
- Known ratchet drawbacks, as cited in a 2024 prosthetic-joint paper: ratchet locks (Hu et al.) show friction and wear during unlocking, and their free travel causes a small load-end deviation. A spring/cam-ball lock (Chu et al.) showed significant wear. — [Non-back-drivable clutch paper, PMC11169929](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/)

**Capstan brake on a one-way clutch (passive friction amplifier)**
- SNU "Capstan brake: passive brake for tendon-driven mechanism" (In, Kang, Cho, IROS 2012, pp. 2301-2306). Friction between tendon and capstan amplifies a small resisting force from an unpowered motor into a large brake force, so no extra actuator and no energy is needed. If the external load exceeds the maximum brake force, the brake becomes back-drivable again. That limit is set by the number of tendon wraps. The design uses a capstan and two one-way clutches. The authors report negligible force loss and suitability for a wearable robotic hand. — [IROS 2012 (DOI)](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106); [researchr record](https://researchr.org/publication/InKC12/bibtex); journal version: Kang, In, Cho, *Int. J. Precis. Eng. Manuf.* 13(8):1487-1490, 2012 — [record](https://vufind-test.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c321t-bb5dd1f420131c8e0c458d9d9e07ad8ee9fbc90818bca4e9e97d801d3e8a215e3)
- Yale (Gemmell, Leddy, Belter, Dollar, EMBC 2016) put a capstan on a one-way clutch inside an APRL voluntary-closing hand:
  - Holding follows F_out ≤ F_act·e^(μθ).
  - With 0.46 mm Spectra (UHMWPE) cable, a 35 N output was held with 15-20 N input at 1 wrap, 7-12 N at 2 wraps and 1-5 N at 3 wraps.
  - μ against Spectra was 0.15-0.175 for sand-blasted aluminium and 0.06-0.10 for polished Al, steel and acrylic.
  - They chose 360-720° of wrap, because more than 2 wraps makes it hard for the user to drop tension enough (0-5 N) to release.
  - Cable overlap on the capstan can cause a permanent lock. They prevented it with lips and a fillet radius of ≥1.5x the cable diameter.
  - Engaging the lock cost 10 ± 1.5 N of grip force (from 30-40 N).
  - Release is slip-driven and slow once tension falls below threshold, and users reported no feedback on whether the lock was engaged.
  — [Gemmell et al. 2016 PDF](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- SNU Exo-Glove Poly II uses the same dual "slack-enabling" mechanism as Exo-Glove and Exo-Glove Poly. A one-way clutch on the spool applies one-directional friction so the tendon stays wound and the actuator need not hold continuous tension. SNU frames this as reducing friction and improving safety. — [SNU Exo-Glove Poly II PDF](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_48929992ce8f430d9acdd99a856e8c6e.pdf); [SNU wearables page](https://www.biorobotics.snu.ac.kr/wearables-prosthetics)

**Bistable cam and cam cleat cable locks (body-powered prostheses)**
- Two commercial locks for voluntary-closing body-powered hands:
  - TRS Sure-Lok: a manual rocker switch rotates a cam that pinches the cable against a hard stop.
  - APRL "pull-to-lock, pull-to-release" (Hosmer APRL hand; also Ottobock Cable System Hand): each pull toggles a bistable cam.
  - On the bench at up to 100 N pull, both held 30-40 N of grip at 0 N cable force. Engagement cost 10 ± 1.5 N of grip (APRL) and 17 ± 1 N (TRS).
  - Releasing APRL needs a re-pull at or above the original force. Twice this led to a broken actuation tendon when users had gripped too hard.
  - The TRS lock needs the other hand, so it is impractical in bimanual tasks.
  — [Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- An older locking patent seats the cable in a slot with the uninvolved hand and gives only one locked position (fully closed). The same patent says the APRL hand can lock in any position. — [US5800571](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5800571)

**Wedge/roller non-backdrivable clutches (output-side self-locking)**
- Line-contact wedge NBDC for a prosthetic wrist (2024):
  - Four wedges with wavy return springs; 33 mm dia x 15 mm, 25.5 g, 7075-Al and steel.
  - Holds about 600 N·mm (0.6 N·m) bidirectional at the output. Reached 3,560 N·mm in a wrist test, capped to protect the reducer.
  - Unlocking from the motor side needs about 80 N·mm input torque, with 14° of idle (lost) angle at the motor side.
  - Needs a wedge friction coefficient of at least about 0.16 (0.25 used). The authors flag wear and aluminium contact limits.
  - The paper cites the Controzzi cylinder/wedge clutch at ~0.95 efficiency over 50-150 N·mm, higher than worm-gear mechanisms.
  — [PMC11169929](https://pmc.ncbi.nlm.nih.gov/articles/PMC11169929/)

**Worm / lead-screw (non-backdrivable drives) in prosthetic hands**
- Lead screws and worm drives are the usual non-backdrivable gearing between actuator and fingers in robotic and prosthetic hands. — [Miniaturized non-back-drivable mechanism (ResearchGate)](https://www.researchgate.net/publication/229478432_Miniaturized_non-back-drivable_mechanism_for_robotic_applications)
- A single-DoF dual-motor prosthetic hand: non-backdrivability is "required to maintain a certain grip force without consuming battery power". Max grip was 80.2 N, of which 62 N was held by the non-backdrivable mechanisms. The paper calls worm drives and lead screws low-efficiency gears. — [Dual-motor prosthetic hand (ResearchGate)](https://www.researchgate.net/publication/367289692_Design_of_a_Single-DoF_Prosthetic_Hand_With_Practical_Maximum_Grip_Force_and_Grasp_Speed_for_ADLs_Using_Dual-Motor_Actuator)
- Belter et al. 2013 comparison table: the bebionic uses a DC motor with lead screw and linkage per finger; the Ottobock Michelangelo uses a cam design with links to all fingers. — [Belter et al., JRRD 2013](https://www.eng.yale.edu/grablab/pubs/Belter_JRRD2013.pdf)
- A prosthetic-hand patent: a non-backdrivable finger gearbox lets the hand carry higher loads than a backdrivable one, and once an object is gripped the motor need exert no further energy. — [US20200306059A1](https://patents.google.com/patent/US20200306059A1)
- An open-source 3D-printed lead-screw hand: the motor only works during motion and does not supply holding torque, but the lead screw was not very durable. — [timohueser/Prosthetic_Hand (GitHub)](https://github.com/timohueser/Prosthetic_Hand)
- Electrostatic-clutch multiplexer hand (arXiv 2025): the output is held by a non-backdrivable lead screw (8 mm lead, 4-start, 2 mm pitch) that self-locks when friction angle exceeds lead angle. Tendons are 100 lb Power Pro line. — [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5)

**Electrostatic / electroadhesive clutches**
- Diller, Majidi, Collins, ICRA 2016 (ankle exoskeleton): each electrode pair weighs 1.5 g, bears up to 100 N and switches state in under 30 ms. The device drew 0.6 mW, and peak force across six stiffness levels ranged 14-501 N. Electrodes were aluminized Mylar with a Luxprint dielectric. These figures are from the abstract; I could not fetch the full text. — [Diller 2016 ICRA (CMU)](https://www.andrew.cmu.edu/user/shc17/Diller_2016_ICRA.pdf); [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)
- Press coverage of the same work says the clutch is 3-30x lighter than other clutches of equal holding force, uses 4-20x lower voltage than earlier electrostatic devices, and draws 340-750x less energy. Early prototypes showed "undesired sticking when the clutch was turned off". — [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)
- Diller's CMU thesis abstract claims about 10x lower weight and 1000x lower power than conventional clutches. — [Diller PhD thesis (KiltHub)](https://kilthub.cmu.edu/articles/thesis/Design_Characterization_and_Implementation_of_Lightwieght_and_Energy-Efficient_Electroadhesive_Clutches_for_Robotics/7571279)
- DextrES (Hinchet et al., EPFL/ETH, UIST 2018), an electrostatic brake made of sliding metal strips: up to 20 N holding force per finger, and the glove weighs under 8 g. — [EPFL DextrES page](https://www.epfl.ch/labs/lmts/lmts-research/haptics/dextres); EPFL press says 40 N per finger at 200 V: [EPFL news](https://actu.epfl.ch/news/ultra-light-gloves-let-users-touch-virtual-objec-3) (conflicting figures)
- Hinchet & Shea textile electrostatic clutch (Adv. Mater. Technol. 2019/2020):
  - 21 N/cm² frictional shear stress at 300 V; the EPFL lab page says up to 20 N/cm².
  - 30 mg/cm², and under 1.2 mW/cm².
  - High-permittivity P(VDF-TrFE-CTFE) dielectric.
  — [Infoscience record](https://infoscience.epfl.ch/record/273488); [EPFL textile-clutch page](https://www.epfl.ch/labs/lmts/lmts-research/haptics/textile-clutch)
- 2022 follow-up glove (Adv. Intell. Syst.): 1.3 mm thick, five ESclutches, up to 50 N of kinesthetic feedback per finger. — [DOAJ record](https://doaj.org/article/6eb034e3195c40f28564d7c04bdd7893). A 2026 survey describes it as 28 g with under 100 ms response. — [Electrostatic actuators survey, arXiv 2607.13058](https://arxiv.org/pdf/2607.13058)
- Low-voltage ES clutch for haptics: 0.35-18.9 N/cm² at under 100 V. — [ResearchGate](https://www.researchgate.net/publication/385701234_Friction_tunable_electrostatic_clutch_with_low_driving_voltage_for_kinesthetic_haptic_feedback)
- Thin-film haptic glove: 22 N max friction force at 100 V, and the clutch "instantly locks the tendon". — [ACM DL](https://dl.acm.org/doi/10.1145/3830398.3830725)
- Rotary electroadhesive clutch (JRCC, arXiv 2025):
  - Runs at 1000 V; the PBI dielectric breaks down at 1200 V.
  - Observed failure mode was slip, at 212 N output.
  - A 5 ms delay is inserted to let residual holding force dissipate.
  - Average power under load is quoted as 2.4 mW in one section and 9.6 mW in another (inconsistent in the paper).
  — [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5)

**Magnetorheological clutch (hand exoskeleton)**
- MR-grease linear clutch hand exoskeleton (arXiv 2025):
  - Peak holding force 380 N at 1.48 W (256.75 N/W). Other versions of the paper give 380.15 N at 1.68 W and 381.15 N at 1.38 W.
  - Off-state force is about 7-8 N.
  - The four clutches together weigh 0.61 kg; the whole system weighs 1.12 kg.
  - Response and release times were not measured, and power-loss behavior is not addressed.
  — [arXiv 2503.15915](https://arxiv.org/html/2503.15915v1)
- A related IEEE T-RO non-motorized rescue hand exoskeleton reports 1046 N peak holding force at 5 W for its MR actuator (press report). — [Global Times](https://www.globaltimes.cn/page/202509/1344163.shtml)

**Spring-applied (power-off) electromagnetic brakes**
- Warner Electric XS series: 1.5-50 N·cm (0.015-0.5 N·m) holding torque, six sizes of 22-33.5 mm diameter, for shafts up to 3.5, 4.5 and 6 mm. The 0.5 N·m unit weighs about 100 g, and the smallest weighs as little as 27 g (torque not stated). These are manufacturer claims. — [Mining.com release](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/); [Eureka](https://www.eurekamagazine.co.uk/content/updates/custom-brakes-are-the-smallest-on-the-market); [Machine Design](https://www.machinedesign.com/whats-inside/lightweight-brakes-tight-spaces)
- Miki Pulley BXR-LE (low-energy spring-applied): 0.06-3.20 N·m. — [ThomasNet](https://news.thomasnet.com/fullstory/new-bxr-spring-applied-brakes-provide-versatility-in-space-and-weight-savings-40039431/)
- Ogura micro holding brakes: as small as 10 mm OD (designs to 8 mm), with static torque in the single- to double-digit mN·m range. — [Machine Design, "Are holding brakes shrinking"](https://www.machinedesign.com/whats-inside/are-holding-brakes-shrinking)
- Chain Tail "micro spring-applied power-off holding brake – 0.04 N·m" (trade listing) — [DirectIndustry trends](https://trends.directindustry.com/chain-tail-co-ltd/project-68134-184529.html); VMA BXW from 0.12 N·m — [DirectIndustry](https://www.directindustry.com/prod/vma-antriebstechnik-gmbh/product-50441-2263582.html)

**Wrap-spring clutches**
- Electromechanical knee (KAFO) wrap-spring lock (US6500138/US6834752):
  - A solenoid on the thigh strut moves the control collar/tang.
  - The patent claims bidirectional rotation, multiple locking positions, self-engagement and simple disengagement under load, all with very little energy.
  - It defaults to locked on power failure.
  — [US6834752 (Google Patents)](https://patents.google.com/patent/US6834752)
- A UMN thesis compared wrap-spring, magnetic-particle and ratchet brakes for an FES exoskeleton. — [Brown, UMN thesis](https://conservancy.umn.edu/bitstream/handle/11299/254115/Brown_umn_0130M_24143.pdf?sequence=1)

**Layer / fiber jamming**
- A soft layer-jamming brake (vacuum-controlled friction) is proposed as a damper, brake or clutch for wearable rehabilitation devices. — [Stanford, RA-L 2017](https://shape.stanford.edu/research/layerJamming/Layer_Jamming_RAL_2017.pdf)
- A layer-jamming linear brake reports 19.37 N "per 11 mm" while weighing 0.3 g, but it needs vacuum. — [ResearchGate](https://www.researchgate.net/publication/320343525_A_Soft_Controllable_High_Force_Density_Linear_Brake_Utilizing_Layer_Jamming)
- Fiber jamming tunes tensile stiffness (layer jamming tunes only bending stiffness), so a robotic leg used it for tendons. — [arXiv 2308.01758](https://arxiv.org/pdf/2308.01758)
- A hybrid tendon/pneumatic glove uses laminar jamming to stiffen its joints, with UHMWPE tendons rated 500 N. — [Glasgow eprint](https://eprints.gla.ac.uk/325491/1/325491.pdf)

### Inferences

Quantitative comparison for this glove. Torque and force needs come from the 0.18-0.30 N·m spool load. Values in the source columns are cited above. Columns marked "my estimate" are my own engineering judgement, not measured data.

| Mechanism | Representative data (source, measured or claimed) | Hold power | Fail state on power loss | Discrete steps / lost motion | Fit to "few g per channel, 100 N" (my estimate) |
|---|---|---|---|---|---|
| Ratchet + pawl, actuated release (SMA, solenoid, servo) | UCSD manual ratchet tested to 111 N tendon tension (measured); Nuada claims 40 kg hold | 0 | Stays locked (needs a manual override) | One tooth pitch, e.g. 0.79 mm of tendon per tooth for a 24-tooth wheel on a 3 mm spool | Good. Ratchet wheel plus pawl likely 1-3 g in steel or POM; the actuator dominates mass |
| Capstan brake on one-way clutch (SNU, Yale) | Yale: 35 N held with 7-12 N input at 2 wraps (measured); 10 N grip drop on engagement | 0 | Holds at the unpowered motor's back-drive resistance | Continuous (no teeth), but slip-driven | Good, if μ and wrap angle are designed (see below). Gives an inherent overload slip limit |
| Wedge/roller NBDC (output side) | 25.5 g, 0.6 N·m (measured); 14° idle angle | 0 | Stays locked | 14° motor-side idle, about 0.73 mm of tendon at r = 3 mm | Torque is right, mass is roughly 5-10x too high as built; a miniaturized roller version is conceivable |
| Worm / lead screw | 62 N held at 0 power in a prosthetic hand (measured) | 0 | Stays locked | None | Poor: removes backdrivability (a hard requirement) |
| Electroadhesive clutch | 1.5 g per 100 N pair (Diller, claimed in abstract); 21 N/cm² at 300 V, 30 mg/cm² (Hinchet) | µW-mW | Releases (load drops) | None | Very light, but needs 200-1000 V electronics; humidity, residual charge, breakdown and slip risks |
| MR clutch | 380 N at 1.48 W; about 150 g per clutch (measured) | about 1-5 W | Releases | None | Poor: mass and power |
| Spring-applied EM brake | 0.5 N·m at about 100 g; 27 g minimum (claimed) | Zero to hold, but power while unlocked | Locked (trapping risk) | None | Poor: too heavy, and draws power during normal free motion |
| Wrap-spring | KAFO patent: low energy, multiple positions (claimed) | ~0 | Locked (per the KAFO patent) | Near zero | Unproven at hand scale; no small COTS unit with release under load found |
| Layer / fiber jamming | 19.4 N, 0.3 g brake film (claimed) | Pump or vacuum needed | Releases | None | Poor: needs a vacuum source and 100 N needs large area |

- **Gearbox limit, a key scaling finding.** Pololu rates the micro metal gearbox at only 2 kg·cm (0.196 N·m) instantaneous for most ratios, and 2.5 kg·cm for 380:1 and 1000:1, and advises staying well below that ([Pololu gearmotor category](https://www.pololu.com/category/60/gear-motors)). At 100 N on a 3 mm spool the load is 0.30 N·m, about 1.5x that limit; 60 N (0.18 N·m) is already at it. So any lock placed on the motor side of the N20 gearbox (motor-shaft brake, latching the motor, worm on the motor) would route the carry load through a gearbox that is not rated for it. The lock should ground the spool or the tendon directly. This favors output-side ratchets, capstan brakes, output one-way clutches or tendon clamps. (Assumes the glove's N20 gearboxes have ratings similar to Pololu's; clone N20 gearboxes may be weaker.)
- **Capstan sizing for Dyneema.** Dyneema is UHMWPE like the Spectra Yale tested. Using Yale's μ of 0.15 (sand-blasted Al), the holding ratio e^(μθ) is 2.6 at 1 wrap, 6.6 at 2 wraps and 16.9 at 3 wraps. At μ = 0.08 (smooth surfaces) it falls to 1.65, 2.7 and 4.5. For 100 N with 3 wraps on rough Al, the motor side would see about 6 N, i.e. about 0.018 N·m at r = 3 mm, which a high-ratio N20 gearbox might hold unpowered; this is unverified. Because μ depends on surface finish, wear, moisture and coatings, holding margin is the main risk. These are my calculations from the Yale data.
- **Electroadhesive sizing.** At 21 N/cm², 100 N needs about 4.8 cm² of overlap, or about 10 cm² with a 2x safety factor. At 30 mg/cm² that is about 0.3 g of clutch film per channel, not counting housing and the shared high-voltage driver. A linear strip clutch would also need overlap length at least equal to the tendon excursion. My calculation from Hinchet & Shea's figures.

### Gaps
- I could not fetch the full Diller 2016 paper (CMU server refused the connection). Operating voltage, electrode area and measured release time are therefore not verified. The "190 N" sometimes quoted could not be confirmed; the abstract says 100 N per electrode pair.
- No source gave the holding force or mass of the Fraunhofer SMA stepper drive, or of the SNU capstan brake (paper behind paywall).
- I found no miniature wrap-spring clutch datasheet (torque around 0.3 N·m, a few grams) or any wrap-spring lock used at hand scale.
- I found no measured back-drive (unpowered holding) torque for N20 gearmotors. This decides whether a capstan brake can use the unpowered motor as its "anchor".

---

## Q2. Which locks have been used specifically in hand exoskeletons, gloves and hand orthoses, and with what results?

### Takeaway
Documented glove and orthosis locks are almost all ratchet/pawl or one-way-clutch/capstan types: the Nuada Glove, the UCSD passive ratchet glove, Gerez's linear-ratchet glove, the ratchet flexor-hinge orthosis, SNU's capstan brake and Exo-Glove one-way clutch, and Fraunhofer's SMA pawl stepper. Electrostatic locks appear only in haptic gloves (20-50 N per finger, 8-28 g). An MR clutch exoskeleton reached 380 N, but it weighs 0.61 kg and needs about 1.5 W. I found no public evidence that the Bioservo Ironhand or Carbonhand has a mechanical grip lock.

### Cited Findings
- **Nuada Glove** (hybrid passive/active glove):
  - Its electromechanical unit under the forearm locks each finger individually in the grasping position. Tendons can retract into the unit as the fingers close but cannot pay back out.
  - A smartwatch tap toggles between inactive (behaves like a normal glove) and active (lock).
  - Claimed to hold objects "up to 40 kg". Locking "does not apply any additional force".
  - Pilot: 63 first-time users; 98% (n = 54 evaluated) improved in at least one task; no accidents reported.
  - Mass, actuator type and power-loss behavior are not reported.
  — [Nuada pilot study, PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/)
- **UCSD/NASA-motivated passive glove** (US9750290B2): constant-torque-spring spool with ratchet and toggle pawl, tested at 12-111 N cord tension; no separate emergency release. — [US9750290B2](https://patents.google.com/patent/US9750290)
- **Gerez et al. body-powered exo-glove:** linear ratchet plus locking lever on a spring-loaded differential, with no external power. — [ResearchGate](https://www.researchgate.net/publication/329971601_On_the_Development_of_Adaptive_Tendon-Driven_Wearable_Exo-Gloves_for_Grasping_Capabilities_Enhancement)
- **SNU Exo-Glove family:**
  - Capstan brake (IROS 2012): passive, zero-energy, with an overload slip limit set by wrap count.
  - Exo-Glove Poly II: one-way clutch on the spool ("dual slack-enabling").
  - SNU describes the spool as keeping tension regardless of tendon condition at the end effector.
  — [Capstan brake DOI](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106); [SNU Exo-Glove Poly II PDF](https://www.biorobotics.snu.ac.kr/_files/ugd/f10924_48929992ce8f430d9acdd99a856e8c6e.pdf)
- **Fraunhofer IWU SMA stepper hand exoskeleton:** pawl-based stepper with two tendons that holds position with no energy. — [Fraunhofer publica](https://publica.fraunhofer.de/handle/publica/486306)
- **Ratchet flexor-hinge orthosis (FHO) for high-level SCI:**
  - The user pushes a ratchet lever, with the other hand or against a fixed object, until the fingers reach the desired position.
  - Tapping a button opens the ratchet and releases the grasp.
  - The motivation: holding a grasp with tenodesis takes constant wrist-extension effort, which can be uncomfortable or painful.
  - A related study evaluated the wrist-driven FHO in 24 people with C6/C7 tetraplegia (Kang et al., JRRD 2013).
  — [arXiv 2407.16095](https://www.arxiv.org/pdf/2407.16095); [Yonsei thesis](https://ir.ymlib.yonsei.ac.kr/bitstream/22282913/89167/1/T201305666.pdf)
- **MR hand exoskeleton:** 380 N holding force at about 1.5 W, 0.61 kg for 4 clutches; static grip-endurance and carrying tests showed reduced muscle fatigue. — [arXiv 2503.15915](https://arxiv.org/html/2503.15915v1)
- **Electrostatic haptic gloves** (not assistive):
  - DextrES: 20 N per finger, under 8 g.
  - Hinchet 2022 ESclutch glove: 50 N per finger, 28 g, 1.3 mm thick, under 100 ms.
  - Thin-film glove: 22 N at 100 V, locks the tendon "instantly".
  — [DextrES](https://www.epfl.ch/labs/lmts/lmts-research/haptics/dextres); [DOAJ](https://doaj.org/article/6eb034e3195c40f28564d7c04bdd7893); [survey](https://arxiv.org/pdf/2607.13058); [ACM DL](https://dl.acm.org/doi/10.1145/3830398.3830725)
- **Bioservo Ironhand:** tendon glove with palm and finger pressure sensors, a backpack power pack, and Ironhand 2.0 released June 2021. None of the product coverage I found mentions a mechanical grip lock. — [The Robot Report](https://www.therobotreport.com/ironhand-robotic-glove-uses-faulhaber-drives-reduce-worker-strain/); [New Equipment Digest](https://newequipment.com/home/product/55121676/72880-bioservo-technologies-ironhand-20)
- **Body-powered prosthetic analogs for a tendon lock:**
  - APRL bistable cam: 30-40 N grip held at 0 N cable force; 10 N grip lost on engagement; release needs a re-pull at or above the hold force.
  - TRS Sure-Lok cam cleat: 17 N grip lost on engagement.
  - Yale capstan: needs no extra user action, but cannot fully free the tendon and releases slowly.
  — [Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)

### Inferences
- The most field-proven pattern for holding a hand closed at zero power is a one-way element (ratchet, one-way clutch or bistable cam) that lets tendon wind in freely and blocks pay-out. The glove-specific results (Nuada 40 kg claim, UCSD 111 N tests) suggest ratchets reach this glove's force range with modest hardware. Neither source reports lock mass, so this is inference.
- Every ratchet or cam lock reported loses some grip force on engagement: 10-17 N in the APRL and TRS bench tests. For a hook-grip carry this matters less than for a precision pinch, because the load itself pulls the fingers into the lock. Lost motion (tooth pitch, idle angle) should still be minimized so the fingers do not "drop" noticeably at lock-in.
- The "release requires re-pull above hold force" behavior of APRL-type bistable cams is a poor fit here: at 100 N the N20 gearbox is already beyond its rating (see Q1). A lock whose release does not need over-pull is preferable, e.g. a pawl lifted by its own actuator after the motor takes up a little load, or a capstan released by motor pay-out.

### Gaps
- I found no lock details for Hand of Hope, the SPAR glove or the X-Glove. I found no evidence they use carry locks, but I did not confirm their drive internals.
- No independent measurement of Nuada's 40 kg claim, its lock mechanism type, or its fail behavior.
- No confirmed public information on whether the Ironhand/Carbonhand or SoftHand Pro hold grip via a non-backdrivable drive. The SoftHand 2 Pro is listed with a Maxon DCX16s, 83:1, 491 g ([JNER table](https://jneuroengrehab.biomedcentral.com/articles/10.1186/s12984-020-00741-y/tables/1)), but backdrivability is not stated. I also found no bebionic or i-Limb documentation confirming power-off holding; only the bebionic lead-screw drive is documented.

---

## Q3. What fail-safe behavior is expected for locks on human joints, how do designers avoid trapping the hand, and how is manual override usually provided?

### Takeaway
I found no clause-level requirement for "carry locks" on hand exoskeletons. IEC 80601-2-78 (medical RACA robots), ISO 13482 (personal care robots) and ASTM F3540 (exoskeleton hazards) are the frameworks, and power failure or unintended shutdown is a recognized hazard. In practice designers use three safeguards: an overload slip or breakaway limit, a lock that the user or a mechanical tab can always release, and choosing fail-open versus fail-locked deliberately.

### Cited Findings
- IEC 80601-2-78 is the standard for rehabilitation, assessment, compensation and alleviation (RACA) medical robots and includes an upper-extremity exoskeleton example; Ed. 1.1 (2024-03) is current. — [IEC 80601-2-78 preview (VDE)](https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec80601-2-78{ed1.1}b.pdf)
- ASTM F3540-21 is a hazard guide for designing exoskeletons and points to IEC 60601, IEC 80601-2-78 and ISO 13482 for further hazards. — [ASTM F3540 (iTeh)](https://standards.iteh.ai/catalog/standards/astm/911b5ccd-415b-4005-9fde-3c3cffb3dbf2/astm-f3540-21)
- A student standards summary (non-authoritative) lists "Power Failure or Unintended Shutdown" as a hazard, with passive brakes and stored power as mitigations. — [CMU MRSD Team C standards doc](https://mrsdprojects.ri.cmu.edu/2021teamc/wp-content/uploads/sites/52/2021/11/TeamC_StdsRegs.pdf)
- SNU capstan brake: if the external load exceeds the maximum brake force, the brake becomes back-drivable again, and the limit is tuned by wrap count. This is an intrinsic overload release. — [In, Kang, Cho, IROS 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106)
- The TRS manual cable lock needs a re-pull to disengage. This prevents dropping an object if the lock is disabled, but costs effort. Gemmell's capstan lock releases simply when tension is relaxed. — [Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- A capstan cable that overlaps itself can cause a permanent lock, the authors' explicit trapping failure mode. It was prevented with sleeve lips and a fillet radius of ≥1.5x the cable diameter. — [Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- On the APRL pull-to-release lock, users who gripped too hard needed so much force to release that the actuation tendon broke twice in testing. — [Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- The knee wrap-spring orthosis lock defaults to locked on power failure, which is desirable for knee stance stability. — [US6834752](https://patents.google.com/patent/US6834752)
- The ratchet FHO releases with a button tap. — [arXiv 2407.16095](https://www.arxiv.org/pdf/2407.16095)
- The UCSD ratchet glove's only release is the user's toggle; the patent cites low electromechanical complexity as the safety rationale. — [US9750290B2](https://patents.google.com/patent/US9750290)
- Nuada says its lock adds no grip force, so there is no crushing risk; fail behavior is not described. — [PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/)
- Electrostatic and MR clutches lose holding force when power is removed. JRCC inserts a 5 ms delay for residual holding force to decay, and early Collins-lab prototypes showed "undesired sticking" when off. — [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5); [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)

### Inferences
- For a hand, "fail-locked" (the knee convention) and "fail-open" both carry risk. Fail-open drops the carried load. Fail-locked can trap the hand closed on a handle. Since a hook-grip carry can be put down, the safer default for a glove is a lock that holds at zero power but:
  - always has a purely mechanical release reachable by the other hand, e.g. a pull-tab or lever that lifts the pawl or frees the clutch race, like the TRS rocker or FHO button;
  - has an overload breakaway set above the design load (e.g. 1.3-1.5x the 100 N design tension), like the SNU capstan's slip limit or a calibrated shear or slip element, so a snagged load cannot over-tension the fingers;
  - has a pawl or release that works with the load on, or a firmware sequence in which the motor briefly takes up tension before the pawl lifts.
- Each channel should be releasable independently, plus a single "all-release" (mechanical cable to all four pawls). This lets the user free one finger without dropping the load.
- Avoid locks whose release needs more tendon force than the hold force (APRL-style toggles) and geometries that can self-tangle (capstans without lips or fillets).

### Gaps
- I did not obtain the full text of IEC 80601-2-78 or ISO 13482, so I cannot say what they explicitly require on release time, release force or power-loss behavior for hand devices.
- The ISO 13482 statement that only part of its hazard list applies to exoskeletons came from a search summary, and I did not confirm which source makes it; it is omitted from the findings.
- No published glove-specific failure statistics (e.g., trapped-hand incidents) were found.

---

## Q4. What off-the-shelf small components exist (micro solenoids, SMA, one-way bearings, micro brakes, cable locks), with typical specs and prices?

### Takeaway
SMA wire (sub-gram, about 0.3-1 A, 1 s actuation) and latching or bistable solenoids are the lightest pawl actuators. Small push-pull solenoids are about 12-13 g, too heavy for "a few grams per channel". The standard drawn-cup roller clutch is under-rated at 3 mm (0.06-0.18 N·m) but adequate at 4-6 mm bore (0.34-1.76 N·m). Commercial spring-applied micro brakes are 27-100 g. BOA-type ratchet reels and micro cam cleats are proven manual cable locks, but their working-load data are sparse.

### Cited Findings
**SMA actuators**
- Dynalloy Flexinol technical data (manufacturer guideline values; contraction time about 1 s at the listed current, and faster at higher current):

| Wire dia. | Resistance | Max pull | Current | Cool time LT (70 °C) / HT (90 °C) |
|---|---|---|---|---|
| 0.004" (0.10 mm) | 3.0 Ω/in | 150 g | 180 mA | 0.8 / 0.4 s |
| 0.005" (0.13 mm) | 1.8 Ω/in | 230 g | 250 mA | 1.6 / 0.9 s |
| 0.006" (0.15 mm) | 1.3 Ω/in | 330 g | 400 mA | 2.0 / 1.2 s |
| 0.008" (0.20 mm) | 0.8 Ω/in | 590 g | 610 mA | 3.5 / 2.2 s |
| 0.010" (0.25 mm) | 0.5 Ω/in | 930 g | 1000 mA | 5.5 / 3.5 s |

  Dynalloy says tens of millions of cycles are reasonable within its guidelines. Higher stress or strain may cut life to hundreds or a few thousand cycles. — [Flexinol technical data (RobotShop mirror)](https://cdn.robotshop.com/media/d/dyn/rb-dyn-01/pdf/flexinol-technical-data.pdf)
- RobotShop lists 150 µm HT wire at 410 mA, 321 g pull; and 250 µm HT at 1050 mA, 891 g. — [RobotShop 150 µm HT](https://www.robotshop.com/products/dynalloy-muscle-wires-actuator-wire-150-m-ht-5m)
- Packaged SMA actuators:
  - NanoMuscle NM706-Super: 1.1 g, 4 mm stroke at 3.5 V / 410 mA, moves up to 70 g; retired. — [Core Electronics](https://core-electronics.com.au/muscle-wire-actuator-nm706-super-nanomuscle.html); [Miga tech note](https://www.mouser.com/datasheet/2/830/NM706-Super-TechNote-1129366.pdf)
  - MigaOne: 3/8" stroke at 2.5 lbf, under 0.5 oz, $39.95 (older pricing; now discontinued). — [Electronic Design](https://www.electronicdesign.com/electromechanical/sma-actuator-replaces-motors-and-solenoids)
  - Miga Aero (space): 13 mm stroke, 20 or 40 N. — [NASA NTRS](https://ntrs.nasa.gov/citations/20130014110)

**Solenoids**
- Adafruit Mini Push-Pull Solenoid 5 V (#2776): 12.6 g, 3 mm throw at about 80 g. Price $4.95 (1-9 units), $3.96 (100+). — [Adafruit](https://www.adafruit.com/products/2776)
- Latching (bistable, zero holding power) solenoids:
  - Weilong WL0837: 300 gf, 3-5 mm stroke, 12 V rated (3.6 V minimum), mass not listed. — [DirectIndustry](https://www.directindustry.com/prod/weilong-intelligent-technology-dongguan-co-ltd/product-4620622-2851587.html)
  - GeePlus miniature latching solenoids from 4 x 8 x 15 mm. — [GlobalSpec GeePlus](https://datasheets.globalspec.com/ds/geeplus/model-t1l-1253/2e1f1b6d-4c88-4e0b-9dab-30244ac64f22)
  - TLX bistable latching solenoid: 5 mm stroke, 12 V. — [TLX datasheet](https://static.tlxtech.com/files/Bistable-Latching-Solenoid-Data-Sheet.pdf)

**One-way roller clutches (drawn cup, INA/Schaeffler HF series)**
- HF0306 (3 mm bore, 6.5 mm OD, 6 mm wide): Schaeffler lists 0.06 N·m permissible torque for HF0306-KF-R, while RS and Misumi list 0.18 N·m for HF0306-KF(-L564). The rating basis differs or is unexplained. — [Schaeffler HF0306-KF-R](https://medias-at.schaeffler.com/en/product/rotary/rolling-and-plain-bearings/roller-clutches/drawn-cup-roller-clutch-without-bearing-arrangement/hf0306-kf-r-l564/p/407359); [RS 174-1068](https://my.rs-online.com/web/p/sprag-clutch-bearings/1741068)
- HF0406KF (4 mm bore, 8 mm OD): 0.34 N·m (reseller listing). — [MRO Supply](https://www.mrosupply.com/clutches-and-brakes/2165089_hf0406kf_ina-bearing/)
- HF0612-KF-L564: 1.76 N·m (distributor). — [Albeco](https://www.albeco.com.pl/en/product/1CIX3/drawn-cup-roller-clutch-hf0612-kf-l564-ina.html)
- HF0812-L564: 3.15 N·m (Schaeffler). — [Schaeffler HF0812](https://medias-at.schaeffler.com/en/produit/rotary/roulements-et-paliers-lisses/roues-libres/roue-libre-sans-palier-radial/hf0812-l564/p/407312)

**Micro power-off brakes**
- Warner XS: 0.015-0.5 N·m, 27-100 g. Miki BXR-LE: from 0.06 N·m. Ogura micro brakes: 8-10 mm OD, mN·m range. See Q1 for sources. — [Mining.com](https://www.mining.com/web/stop-light-xs-brakes-warner-electric-offer-quiet-powerful-braking-performance-exceptionally-compact-lightweight-package/); [ThomasNet](https://news.thomasnet.com/fullstory/new-bxr-spring-applied-brakes-provide-versatility-in-space-and-weight-savings-40039431/); [Machine Design](https://www.machinedesign.com/whats-inside/are-holding-brakes-shrinking)

**Manual cable locks**
- BOA reel lacing: a spool in a housing with a load-holding mechanism (pawl and teeth). Some dials release by "pull up for fast release". One BOA lace is rated at 250 kg tensile strength (a breaking strength, not a working load). I found no published working tension. — [US9408437](https://patents.google.com/patent/US9408437); [BOA TSL Smart page](https://www.boafit.com/en-us/products/tsl-smart/2455.html); [Salomon BOA guide](https://www.salomon.com/en-us/sg/a/boa-alpine-ski-snowboard-and-nordic-boots-a-comprehensive-guide)
- Cleats:
  - Harken 471 Micro Carbo-Cam: 68 kg max working load, 136 kg breaking, for 3-6 mm line. — [Sailrite](https://sailrite.com/Harken-Micro-Carbo-Cam-Cleat)
  - Clamcleat CL266 Mini Line-Lok: for 1-3 mm line; no holding-load rating published. — [Clamcleat](https://www.clamcleat.com/mini-line-lok.html)

### Inferences
- **SMA pawl release energy** (my calculation from the Flexinol table). A 50 mm length of 0.15 mm Flexinol is about 2.6 Ω and, at 0.4 A, about 1.0 V and 0.4 W. A 1 s release pulse is therefore about 0.4 J, and it pulls about 3 N. That is enough to lift a lightly loaded pawl, but not one jammed under 100 N friction. So the firmware should slightly back-drive or take up load with the motor before lifting the pawl, or the pawl should be geometrically self-releasing under a small actuator force. Re-engagement through a return spring or bistable toggle is fast, while SMA cooling (1.2-2 s) limits how quickly it can cycle again.
- At 12.6 g, a push-pull solenoid per channel would exceed the mass of the N20 motor itself. SMA wire, or a single small latching solenoid shared across channels by linkage, fits the "few grams per channel" goal better.
- A drawn-cup clutch directly on a 3 mm spool shaft (HF0306) is under-rated for 0.30 N·m. HF0406 (0.34 N·m) is marginal, and HF0612 (1.76 N·m) gives about 6x margin.
- For a releasable lock built from a one-way clutch, ground the clutch's outer race through a releasable latch (pawl, SMA pin or lever). The race spins freely when unlatched (backdrivable) and blocks pay-out when latched. This is the "switchable one-way clutch" approach implied by SNU's two-clutch capstan brake. This last point is my interpretation of their design, not stated by them.
- Commercial micro brakes (27-100 g; spring-applied so they need power to release; fail-locked) do not fit the goal.

### Gaps
- No current price found for the HF-series clutches, latching micro solenoids, or SMA wire per metre.
- No measured working-load rating found for BOA reels or for micro cleats on 1 mm Dyneema. Dyneema's low friction makes cleat slip likely, but I found no data.
- The mass of the HF0406 and HF0612 clutches was not found.

---

## Q5. Recommendation: which carry-lock options suit this glove?

### Takeaway
The best first option is an output-side, per-spool ratchet (or toothed spool rim) with a spring-engaged pawl released by a short SMA wire or a latching micro-solenoid. It should have an independent mechanical pull-tab release and an overload breakaway. The motor takes up load briefly before release. Second choice: a passive capstan brake on a latchable one-way clutch (SNU/Yale lineage), released by motor pay-out, giving continuous (stepless) holding and a built-in slip limit. Electroadhesive clutches are the lightest long-term option, but need high-voltage electronics and do not hold if power is lost. Worm or lead-screw drives, EM spring-applied brakes, MR clutches and jamming are not recommended.

### Cited Findings
- Ratchet/pawl glove locks reach this glove's force range: UCSD tests to 111 N cord tension with 1 mm UHMWPE, and Nuada claims 40 kg. — [US9750290B2](https://patents.google.com/patent/US9750290); [PMC10658121](https://pmc.ncbi.nlm.nih.gov/articles/PMC10658121/)
- Capstan brakes need no energy, are designed for wearable robotic hands, and slip above a designed limit. Yale measured holding ratios with UHMWPE line, a 10 N grip drop on engagement, and slow slip-driven release. — [In, Kang, Cho 2012](https://api.crossref.org/works/10.1109%2FIROS.2012.6386106); [Gemmell et al. 2016](https://www.eng.yale.edu/grablab/pubs/Gemmell_EMBC2016.pdf)
- Electroadhesive clutches: 1.5 g per 100 N (Diller, from the abstract) and 21 N/cm² at 300 V, 30 mg/cm² (Hinchet). They need hundreds of volts, there is a dielectric breakdown limit (1200 V for PBI in JRCC), and residual-charge "sticking" was seen in early prototypes. — [Diller 2016](https://www.andrew.cmu.edu/user/shc17/Diller_2016_ICRA.pdf); [Infoscience 273488](https://infoscience.epfl.ch/record/273488); [arXiv 2501.08469](https://arxiv.org/html/2501.08469v5); [TechXplore](https://techxplore.com/news/2016-07-augmenting-humans-electroadhesive-boost-ankle.html)
- Micro gearbox instantaneous torque limit is about 0.2 N·m, below the 0.3 N·m carry torque. — [Pololu](https://www.pololu.com/category/60/gear-motors)

### Inferences
1. **Recommended: output-side ratchet and pawl, with an actuated pawl and manual override.**
   - **Placement:** teeth on the spool flange (or a separate ratchet wheel keyed to the spool), so the carry load bypasses the N20 gearbox.
   - **Pawl:** steel or hardened pawl, spring-biased toward engaged. Arm it only on a "carry" command, by a latching solenoid or bistable toggle. Then normal use stays fully backdrivable and there is no ratcheting noise or drag.
   - **Release sequence:** motor winds about 1 tooth to unload the pawl, the SMA or solenoid lifts it, then the motor pays out.
   - **Manual release:** a Bowden pull-tab on each pawl, plus a shared "all-release" cable.
   - **Resolution:** at r = 3 mm, a 24-36-tooth wheel gives 0.5-0.8 mm of tendon per tooth.
   - **Mass:** plausibly about 2-4 g per channel including SMA wire. This is an estimate; no source measured it.
2. **Alternative: capstan brake plus latchable one-way clutch.** Two to three wraps of Dyneema on a roughened (sand-blasted) drum reduce the load seen by the motor and gearbox by about 6-17x at μ = 0.15. The overload slip limit is inherent, and release is controlled motor pay-out with no extra actuator. Risks are μ variability (wear, sweat, coatings), the grip drop at engagement, and the need to verify that an unpowered N20 holds the residual few newtons. Use an HF0406- or HF0612-class clutch rather than HF0306.
3. **Future or advanced: electroadhesive strip clutch per tendon.** This is the lightest option (sub-gram film for 100 N at 21 N/cm² over about 5-10 cm²) and draws only µW-mW to hold. It needs a shared 200-1000 V driver, humidity and wear testing, and bipolar or AC drive to avoid residual-charge sticking. It does not hold if power fails, which is safe against trapping but drops the load.
4. **Not recommended:**
   - Worm or lead-screw drive, which defeats the backdrivability requirement.
   - Motor-side brakes, which overload the N20 gearbox.
   - Spring-applied EM micro-brakes: 27-100 g, need power to release, fail-locked.
   - MR clutches: about 150 g and about 1.5 W per channel.
   - Layer or fiber jamming, which needs a vacuum source.
   - APRL-style pull-to-release cams, where release needs over-pull beyond the hold tension.
5. **Safety architecture (all options):**
   - Hold at zero power.
   - Independent mechanical release per channel and for all channels together.
   - Overload breakaway at about 1.3-1.5x design tension.
   - Lock armed only on explicit "carry" intent.
   - Release works with load on.
   - Firmware watchdog that releases on fault only when the hand is unloaded or the user confirms, to avoid dropping a load unexpectedly.

### Gaps
- No measured mass or holding test exists for a glove-scale SMA-released pawl at 100 N. Bench testing pawl release force under load, and lock-in grip drop, is needed.
- Unpowered N20 back-drive torque, μ for Dyneema on candidate capstan surfaces, and electroadhesive performance in sweat or humidity are all unmeasured in the literature I found.
