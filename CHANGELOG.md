# Changelog

All notable changes to this project are listed here. The format is based on [Keep a Changelog](https://keepachangelog.com/). There are no releases yet, so changes are listed by date.

## 2027-01-02

### Removed

- Everything outdated: the `archive/` folder, board rev 2, the first grip-force calculation, and the parts of the research notes about the earlier design with a lock. All of it is still in the history of the repository.

### Added

- **Print files** for every part in [`cad/print/`](cad/print/README.md), checked and sliced, with rings and bands in up to five sizes per finger.
- **Schematic** of the circuit board, as a PDF and for KiCad 8. KiCad finds no electrical rule errors in it and no difference to the board.
- Firmware: three strong squeezes in a row always let go, even if an object still pulls on the fingers.
- Firmware: the command `measure` finds `TIP_FROM_LINE` and `PALM_N_PER_VOLT` on a dummy finger, and `stream` prints all forces as a table.
- Firmware: the command `cycle` finds `WIND_CREDIT` for each motor, and `trim` moves a tendon's start by a few millimetres without a new knot. In the simulation, a motor that winds 13% less than assumed moved the tendon by 78 to 87 mm in 60 grips, and by 1 to 3 mm in ten grips once `cycle` had measured it.
- Grip simulation for smaller and larger hands and for three glove surfaces.
- **New pictures in one style,** all results of the simulations: cover, labelled overview, motor pack, red lever, and two short films of a grip and of a release. `analysis/studio.py` holds the font, colors, light and layout that all of them share.
- Drop test of every print file on a simulated print bed, in `analysis/print-bed/`.
- Chart of a whole session with the glove's own firmware on the simulated hand, in `analysis/grip-sim/run_session.py`.
- Two more cases in the stress picture, and a second panel in the grip chart that shows what the glove adds.
- [`docs/development.md`](docs/development.md): setup, checks and conventions for changing the design.

### Changed

- **The glove is a rubber-coated one now.** In the simulation the whole grip is 11 to 34% higher than with an uncoated one.
- **All safety information is in [`SAFETY.md`](SAFETY.md) now,** with a table of precautions for each stage of the build. The guides give plain instructions and link to it.
- New README with the performance and the specifications up front.
- Firmware: the long tone about a band that still feels a push repeats if the hand had opened.
- Print times and weights now come from slicing the current files. The shopping list shows the filament needed.
- All STEP files were exported again and checked part by part in a second CAD kernel.

### Fixed

- The board check `pcb/source/drc.py` reported pins and nets that were fine. It now knows the netlist's pin names and the hand-soldered lid lead, and ends with OK or FAILED.
- The red lever and the box's front lid were turned the wrong way up for printing. The CAD now turns them as the assembly guide says.
- The fully open release levers touched the inside of the pack lid. Four shallow channels in the lid and a bevel on the levers now leave 0.36 mm.
- The little finger's motor wires pressed on the lid with the sled right at the front. Their recess is longer now.
- **Assembly step 37 cut the housings about 28 mm too short.** The red lever could then have freed the fingers only partly. The step now gives the right length and a check.
- **Assembly step 101 tied the tendons 6 to 9 mm too short,** which would have kept the fingers from straightening.
- **The Gerbers had 90 loose bits of copper** that touched nothing, many smaller than 0.1 mm². They can peel off and cause a short. They are gone now, and a new script compares the Gerbers with the ones KiCad plots.
- The KiCad copy of the board now keeps the copper away from the screw heads, as the Gerbers do, and has its copper filled.
- `part_positions.csv` and the drawings of the board gave RSB3 as 1.2 Ω. It is 1.8 Ω.
- `bom/printed-parts.csv` listed PETG for the spools and release levers. They must be polycarbonate.

## 2027-01-01

### Added

- Strength tests for the hole of the spool's front pin and for the lid under the red lever. Both were below the target and are now stronger. So was the box's strap slot.
- Firmware: 16 tests for a hand that may have opened and for tendons that stay tight, and 18 deliberate breaks to test them.
- Firmware: after a release, one long tone if a band still feels a push. If your hand is open, flip the red lever.

### Changed

- **Safety factor of 2 instead of 1.5** for all printed parts, in both solvers. The spools and release levers are now polycarbonate. The sled, release lever, red lever, tongue, lid, and the strap loops of the pack and the box have stronger shapes. See [part-stress](analysis/part-stress/README.md).
- The spool's front pin is now 2.5 × 20 mm instead of 2 × 18 mm.
- Firmware: when the squeeze drops while the motors still pull, or gets too light for any help, the glove now lets go and waits for a new squeeze. New settings: `DROP_MS`, `LET_GO_THREE`, `FAINT_N`, `FAINT_MS` and `FEEL_AGAIN`.
- In the grip simulation an open hand is now noticed within 0.5 s instead of 1.1 s. In return, the glove keeps hold in 30 instead of 32 of 36 tries when the squeeze eases to half.
- Firmware: lifting two fingers releases after 0.8 s instead of 1 s (`LET_GO_TWO_MS`).
- Firmware: the motors stop winding as soon as the hand may be opening, and a release pays out further while a finger's force still falls. New settings: `PULL_EASED`, `JUMP_N`, `FALL_MS`, `FALL_N` and `DOUBT_MS`.
- The random test allows a stalled motor 0.6 s longer, because a tight tendon is noticed only by its force.
- Safety notes: if an open hand goes unnoticed, take the object away or flip the red lever. Squeezing once more does not always help.
- The second stress check leaves out the stress within 1.5 mm of a load at one point, because it depends on how the load is drawn.

### Fixed

- The red lever's tongue touched the index finger's release lever by 0.2 mm when that sled was right at the front.
- The CAD now prints the box body front end down, as the assembly guide says. The battery cover's catch is about three times stronger that way.
- Firmware: an opened hand could stay held after a light squeeze had faded, when an object settled on the fingers just after the hand opened, or when one sensor showed far too much.
- Firmware: an opened hand could go unnoticed when the squeeze had dipped during the pull, or when a sensor suddenly jumped.
- Firmware: a tendon could stay tight after a release that looked finished.
- Firmware: a broken motor or wire during a release could leave a finger pulled without an alarm.
- Firmware: a false alarm when the squeeze moved off the fingertips right after a release.
- Firmware: a typed `release` no longer starts a motor while the control loop runs late.

## 2026-12-31

### Added

- **Adaptive help.** The glove now adds about half of your own squeeze instead of the full force at every squeeze, and eases off when you do. New settings: `HELP_SHARE`, `HELP_FROM_N` and `EASE_...`. `GRIP_GAIN` is gone.
- Simulation of light to firm squeezes and of easing off, in `analysis/grip-sim/run_adaptive.py`.
- Friction check for every housing (step 18). The tendons are now greased.
- Resistor tables for tuning the new motors (steps 89 and 91).
- Firmware: 44 tests, and 27 deliberate breaks to test the tests.
- Motor pack simulation in MuJoCo, with real contact between the release pins and the housings. All four tendons go slack when the red lever is flipped.
- Current simulation of the circuit board's copper. It loses at most 100 mV with all motors pulling.
- Contribution guide, documentation index with a glossary, BOM page and firmware troubleshooting table.

### Changed

- **Motors are 380:1 instead of 298:1,** so each tendon can pull 37 N with a safety factor of about 1.6 in the gearbox. Same size, weight and winding. Closing is about 20% slower.
- Simulated added grip on a 40 mm handle is 44 to 46 N at a firm squeeze and about 20 N at a light one.
- The little finger's motor starts on a 1.8 Ω resistor (RSB3), because the new gearbox would pull that finger too hard with 1.2 Ω.
- Higher weights in steps 23, 92 and 104.
- Firmware: a grip starts on two bands or two fingertips, not only on fingertips.
- Firmware: fingers that press with only the band or only the tip now get their full pull, and all of them are pulled together once more at the end.
- The second stress check now covers all twelve strength tests. Five of them stayed below the 1.5 target there.
- Every picture in the documentation now comes from a simulation, and the scripts that make them are in `analysis/`.
- The full CAD assembly is a zip file, 21 MB instead of 72.
- Rewrote the documentation and research notes. The text now says "tendon" instead of "line". `DESIGN_DECISIONS.md` is now `docs/design-decisions.md`, and each folder's notes are in its `README.md`.

### Fixed

- Firmware: motors no longer pay the tendon out while closing.
- Firmware: squeezing hard no longer stops the help or counts as a broken sensor.
- Firmware: easing the squeeze on a held grip is less likely to release it.
- Firmware: a reset no longer remembers how hard the hand pressed before a fault.
- Research notes: replaced or marked five links that no longer work.

## 2026-12-30

### Added

- Test of what one unpowered motor holds. Do it before printing the pack.
- Grip simulation in MuJoCo, a second stress check of the weakest parts, and a circuit simulation of the red lever, all in `analysis/`. The grip simulation found firmware problems, which were fixed on 31 December. See [grip-sim](analysis/grip-sim/README.md).
- Printed red lever for emergency release. It replaces the red loop.
- Beads and knots to hold the tendons in the rings. They replace the bent steel pins.
- Notch in the pack lid that fits over the red lever's tongue, with a small tower on the base to fill it.
- Sensor resistors in the CAD.
- Cut lengths for every wire between the motor pack and the electronics box.
- Noncommercial licenses: CC BY-NC 4.0 for hardware and documentation, PolyForm Noncommercial 1.0.0 for software.
- Credit line in the README and `NOTICE`, and a `CITATION.cff` file.

### Changed

- The pack lid is one plain curve from end to end.
- A reed switch in the lid's wall and a magnet in the red lever replace the motor cut-off switch. Lifting the lever now switches the whole glove off.
- Every screw is now an M2 pan head with a Phillips cross, 4 or 10 mm long.
- Firmware: `RATCHET = False` is the default. Slipping tendons are pulled tight again, one jumping fingertip sensor no longer counts as an open hand, and a tendon that tightens early is no longer taken for the wearer's squeeze.
- Assembly guide: 113 steps instead of 115.
- Circuit board rev 3: moved the balance socket within reach of the battery's own wires, put the XT30 behind it, and made the buzzer holes fit pins 5 or 5.5 mm apart.
- Circuit board rev 3.1: every gap is at least 0.2 mm, copper stays 0.35 mm or more from the edge on nearly every pad and track, four ground pads are joined all round, and the 5 V copper is wider. D3 is now an SMBJ8.5A, which should limit spikes sooner than the SMBJ10A.
- Matched the battery and its wires to the Gens Ace GEA4502S45JS, and moved a lid screw clear of its leads.
- Loosened two printed fits: release lever on its pin, and spool on the motor shaft.
- Moved the little finger's band sensor so the band supports all of it.
- Reorganized the repository and rewrote the documentation.
- `tools/export_build_docs.py` now updates only `bom/bom.csv`. It checks `docs/assembly.md` against the design instead of overwriting it.

### Removed

- **Ratchets and servo.** The gears in the motors hold the tendons, and the motors unwind them to release.
- Bulge in the pack lid.

### Fixed

- KiCad copy of rev 3, where filling the copper cut the 5 V supply in two. The Gerbers were not affected.
- Plugs, wires and Pico socket in the CAD now match the real parts.

### Deprecated

- All print files from 23 December, including the lock test.

## 2026-12-24

### Changed

- Moved the electronics onto one 4-layer board (rev 2).
- Set the budget at 350 CAD before tax, shipping included.

### Removed

- Start and Release buttons. The firmware now detects both from the sensors.

## 2026-12-23

### Added

- First full set of print files.

### Changed

- Moved the emergency release onto the pack.

### Removed

- Second strap on the hand.

## 2026-12-22

### Added

- First grip-force calculation.
- First parts list with prices.

## 2026-12-21

### Added

- Literature search, first 3D concept and first CAD model.
