# Testing

What has been checked so far, and how. Simulated, calculated and measured results are kept apart, and hardware results are added as the tests are done.

| Area | Method | Status |
|---|---|---|
| CAD fit | Overlap check | No overlaps between the glove's own parts at rest |
| Part strength | Simulation | All printed parts at or above the target of 2, in two solvers |
| Circuit board | Layout compared with the netlist | Matches on every pin |
| Emergency release | Simulation | All four tendons go slack |
| Firmware | PC with simulated hardware | Passes |
| Real hardware | [Hardware test plan](#hardware-test-plan) | In progress |

- [Grip Force](#grip-force)
- [CAD Fit](#cad-fit)
- [Part Strength](#part-strength)
- [Emergency Release](#emergency-release)
- [Circuit Board](#circuit-board)
- [Firmware](#firmware)
- [Hardware Test Plan](#hardware-test-plan)
- [Reporting Results](#reporting-results)

## Grip Force

**Target:** 50 N of added grip on a dynamometer.

In the [grip simulation](../analysis/grip-sim/README.md) the glove's own firmware adds, with the knuckles held steady:

| Handle | Light squeeze (15%) | Firm squeeze (25 to 40%) |
|---|---|---|
| 40 mm | 20 N | 44 to 46 N |
| 50 mm | 23 N | 19 to 28 N |
| 70 mm | 12 N | 12 to 18 N |

- **Target:** a full steady pull reaches 50 N or more on 35 and 40 mm handles. With the firmware the 40 mm handle stays a little below it.
- **Light squeezes:** the help follows the squeeze, so less is added on purpose. The glove makes a squeeze 1.0 to 1.6 times as strong.
- **Hand size:** a full steady pull adds about 50 N or more on a 35 mm handle for hands from 10% smaller to 12% larger than the one in the CAD.
- **Glove surface:** these figures use the friction of a bare hand. With a full steady pull on a 40 mm handle, an uncoated knit glove gets 40 N instead of 57 and a latex-coated one 64 N. With the real firmware and free knuckles the whole grip is 11 to 34% higher with the latex-coated glove.
- **Friction:** this assumes a greased tendon in a smooth tube. With a rough tube about half is left.
- **Knuckles:** if the wearer's knuckles give way, 1 to 15 N is left.
- **Reliability:** in 72 simulated grips every grip started, and every opened hand was noticed within 0.5 s. The glove kept hold in 30 of 36 tries in which the wearer eased off to half the squeeze.

The older [calculation](../analysis/grip-force/README.md) dates from 22 December 2026, before the rings changed.

## CAD Fit

- At rest, none of the glove's own parts overlap. The motor pack is also clear with the red lever flipped up.
- With the red lever up, nothing touches either, with the sleds at any of five places along their tracks. The open release levers clear the lid by 0.36 mm, and by 0.06 mm or more near the front stop.
- **Limit:** after a release, the index finger's sled stops about 4 mm before the end of its track, at the red lever's tongue. By calculation every finger still gets enough slack, even in a fist with the wrist bent forward, if the housings are cut as in [step 37](assembly.md#step-37-cut-and-flare-the-four-housings).
- Every print file is a closed solid in one piece that lies as the assembly guide says. PrusaSlicer slices all of them.
- Bought parts were compared with their datasheets, or with seller listings where no datasheet was available. This found three printed fits that were too tight, which are fixed.
- The assembly order was checked for blocked parts. This showed that the pack lid could not go on over the red lever's tongue, which is also fixed.

## Part Strength

![Stress in the spool, the sled, the red lever and a strap slot](../media/part_stress.png)

*Second [stress check](../analysis/part-stress/README.md) in scikit-fem. Green arrows are the loads, and the bending is drawn 10 times larger.*

Computer estimates for a typical, dry print. The target safety factor for the printed parts is 2. Every test ran in two solvers: the CAD program's own, and [scikit-fem](../analysis/part-stress/README.md) with the same loads and weaker layers.

| Part | CAD | scikit-fem |
|---|---|---|
| Red lever's tongue | 4.08 | 2.03 |
| Lid, under the red lever | 2.48 | 2.03 |
| Front strap slot, 50 N tug | 2.16 | 2.04 |
| Hole of the spool's front pin | 2.85 | 2.04 |
| Rear strap slot, 50 N tug | 2.29 | 2.16 |
| Spool's drum, held for 10 minutes | 2.40 | 2.24 |
| Red lever | 3.19 | 2.22 |
| Spool's drum, tendon at one point | 2.83 | 2.41 |
| Sled's front, where the release pin sits | 2.55 | 2.53 |
| Release lever | 2.98 | 2.59 |
| Spool's drum, motor pulling | 2.76 | 3.20 |
| Spool's drum, tendon turns side by side | 4.15 | 2.70 |
| Sled's cross pin holes, held for an hour | 3.67 | 3.23 |
| Sled's cross pin holes, motor pulling | 4.93 | 5.21 |

All fourteen reach the target in both solvers. The spools and release levers are calculated for polycarbonate, everything else for PETG. The box's strap slot, the battery cover's catch and the tower under the red lever were calculated separately and also reach 2. The tests on the red lever, its tongue and the lid use two to five times the force found in the [pack simulation](../analysis/pack-sim/README.md).

The target does not cover bought parts or comfort: the motors' gearboxes are at about 1.6, the PTFE liners at about 1.4, and the bands press harder than the comfort limit at 20 N and above. See [step 4](assembly.md#step-4-know-what-the-strength-tests-say) of the assembly guide.

Every tendon gets a proof load on the bench, which covers what the calculation cannot: a weak print, repeated loading, screws and glue. The seating of the bead in the soft ring gets its own 4 kg pull test.

## Emergency Release

In the [motor pack simulation](../analysis/pack-sim/README.md) the red lever frees all four housings at full pull, at about half of its travel. A fingertip needs 2.9 to 5.8 N, depending on the friction assumed. In the [circuit simulation](../analysis/power-cut/README.md) the motors lose their current about 20 ms after the lever's switch opens.

Friction, springs and the gears' holding force are estimates, so the release test on real parts decides.

## Circuit Board

- Every connection in the netlist is joined, and there are no shorts.
- The smallest gap is 0.2 mm, and copper stays about 0.3 mm from the edges.
- KiCad's design rule check finds no shorts or missing connections, apart from the lid wires that are soldered by hand.
- KiCad's electrical rule check of the [schematic](../pcb/README.md#schematic) finds no errors, and schematic and board agree on every pin.
- The pads of all standard parts match KiCad's own footprints, with the pins in the right order.
- The Gerbers to order have the same copper and holes as the ones KiCad plots from the checked board.
- With all four motors pulling, the copper loses at most 100 mV between battery and motor, in the [current simulation](../analysis/board-current/README.md).

These checks cover the layout: the board matches the schematic and the parts fit their pads. The circuit itself is covered by the design review in the [order checklist](../pcb/rev3/README.md#order-checklist) and by the first power-up on a bench supply.

## Firmware

| Test | Result |
|---|---|
| Main tests, with simulated motors and sensors, broken wires, low battery, slipping tendons and the red lever switching the power | 555 pass |
| Deliberate breaks in the code | 164 of 164 caught by a test |
| Random sessions with random faults | 8,603 new sessions of three minutes, 5,035 of them with the current version. **One open hand was not noticed, and one was noticed late,** after 1.8 s. Both times an object pulled on two or three fingers just as the hand opened. In the first case, the glove holds on until its time limit, a little over three minutes, if the object keeps pulling. It releases within 0.6 s once the object is gone, or after three strong squeezes |

The force at which the simulated gears slip (36 N) is an estimate. Simulated hardware cannot show real friction, heat, noise or timing.

```bash
cd firmware
python -m unittest discover -s tests -p "test_[abfgopw]*.py"
```

See [Running the Tests](../firmware/README.md#running-the-tests) for the others.

## Hardware Test Plan

Run these tests in order. The steps and pass marks are in the [assembly guide](assembly.md).

| | Test | Pass mark | Steps |
|---|---|---|---|
| 1 | Tendon friction, 2 kg around a half circle | Moves at 2.7 kg or less | 18 |
| 2 | Release test | Holds 4.8 kg, then releases 20 times out of 20 | 19 to 22 |
| 3 | One unpowered motor | Holds 2, 3.8 and 5 kg for ten minutes each | 23 |
| 4 | Front strap | Takes a 50 N tug | 34 |
| 5 | Proof load on every tendon | No crack or whitening | 49, 50 |
| 6 | Bench 1: readings and plugs, no motors | All checks pass | 77, 78 |
| 7 | Bench 2: one motor, no load | Stops at once and stays off | 87 |
| 8 | Bench 3: one motor with a weight | Lifts 1 kg and releases it. Then find the heaviest load it holds with the power off | 88 to 91 |
| 9 | Red lever with all four tendons loaded, then on a dummy arm | Releases every time | 92, 93 |
| 10 | Ring and band pull test | No slip, tear or white mark | 96 |
| 11 | Bench 4: dummy hand, then deliberate failures | All checks pass | 103 to 105 |
| 12 | Qualified review | Reviewer agrees | 107 |
| 13 | Dynamometer, with and without the glove | 50 N added | – |

## Reporting Results

Record the date, setup, pass mark set beforehand, readings and a photo for every test. Report failures as well as passes. See [Recording a Measurement](development.md#recording-a-measurement).
