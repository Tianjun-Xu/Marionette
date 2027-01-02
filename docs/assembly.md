# Assembly

Step-by-step build of the glove, motor pack and electronics box, including the bench tests.

> [!WARNING]
> No one has built this design yet, so expect to find mistakes in these steps. Read [SAFETY.md](../SAFETY.md) before you start.

## Overview

| Stage | Steps | Result |
|---|---|---|
| [Before You Spend Anything](#before-you-spend-anything) | 1 to 5 | You know the limits, and the pack fits your arm |
| [Ordering](#ordering) | 6 to 12 | Parts ordered and measured |
| [Test the Release and One Motor First](#test-the-release-and-one-motor-first) | 13 to 23 | **Go or no-go.** The release works and one motor holds |
| [Measure and Print](#measure-and-print) | 24 to 30 | All parts printed in your size |
| [Base and Straps](#base-and-straps) | 31 to 34 | Pack base strapped and tug-tested |
| [Glove, Rings and Housings](#glove-rings-and-housings) | 35 to 37 | Housings cut to your arm |
| [The Four Motor Sleds](#the-four-motor-sleds) | 38 to 50 | Four sleds built and proof-loaded |
| [Circuit Board and Battery](#circuit-board-and-battery) | 51 to 65 | Board soldered and powered from a bench supply |
| [Wiring and the Box](#wiring-and-the-box) | 66 to 76 | Box wired, firmware running, motors unplugged |
| [Closing Up the Motor Pack](#closing-up-the-motor-pack) | 77 to 86 | Bench 1 passed, pack closed, red lever fitted |
| [Bench Tests With Weights](#bench-tests-with-weights) | 87 to 93 | Bench 2 and 3 passed, motors tuned |
| [Rings and Finger Tendons](#rings-and-finger-tendons) | 94 to 102 | Tendons and sensors on the glove |
| [Dummy Hand and Final Check](#dummy-hand-and-final-check) | 103 to 107 | Bench 4 passed, glove inspected |
| [Wearing It](#wearing-it) | 108 to 113 | First use, emergency steps and care |

Steps end with a pass mark where there is something to check. Do not continue until it passes. Terms are explained in the [glossary](README.md#glossary).

## Tools

**Safety**

- Eye protection
- Blunt-tipped trauma shears, kept with the glove

**Measuring and testing**

- Luggage scale, to 10 kg
- Buckets and water as weights: 6 kg on one tendon, later 3.8 kg on all four
- Calipers
- Multimeter
- Bench power supply with a 2 A limit, for the low-battery test
- Hand dynamometer (borrow one if you can), to measure the added grip

**Electronics**

- Soldering iron with a fine tip, solder, flux, solder wick, a magnifier and a drop of nail lacquer
- Wire strippers, tweezers and side cutters
- Lighter or heat gun, for heat-shrink
- Computer with a micro-USB data cable

**Mechanical**

- Small vise or clamp, with padding
- 1.4, 1.6, 1.95, 2, 2.5 and 2.6 mm drill bits, and a drill for the load plate. 3.1 and 3.2 mm bits only if a fit is tight
- Smooth tapered awl, and a smooth 6 mm steel ball on a stick for the flares
- Fine flat hand file and sandpaper
- PH0 and PH1 Phillips screwdrivers
- Craft knife, sharp scissors, pliers and a needle

## Before You Spend Anything

### Step 1: Read this before you start

- Have a qualified person check the design before it is used, and again before a hand goes in.
- The box and pack are finished designs. The rings and bands are drawn for one hand, so measure your own fingers before printing them.
- Order most parts only after reading [step 12](#step-12-measure-before-you-print-the-box), which lists the sizes to measure. The test prints can go first, but testing them needs a few bought parts and one motor.

> [!WARNING]
> Until [step 107](#step-107-have-it-checked-before-a-hand-goes-in) is complete, only these may go on your body: the bare glove, calipers on your fingers, the empty pack base and box on their straps, rings and bands tried for fit, housings being measured, and knots being set. Always do this with no battery in, the motor plugs disconnected and nothing pulling.

### Step 2: Know how much grip to expect

The target is 50 N of added grip. The [grip simulation](../analysis/grip-sim/README.md) gives these figures at firm squeezes, with greased tendons and the knuckles held steady:

| Handle | Added grip |
|---|---|
| 40 mm | About 45 N |
| 50 mm | About 20 to 30 N |
| 70 mm | About 10 to 20 N |

Friction, a bent wrist, worn liners and the gears settling back a little all reduce them.

- **Measuring:** Nothing is proven until it is measured on a dynamometer, at an easy and at a full squeeze, and as the force still held a few minutes after the motors stop.
- **Knuckles:** The knuckles are not driven. Your own muscles must hold each one bent, with about 0.6 N·m. If they give way, only about 1 to 15 N of the added grip is left. At a full squeeze there is little strength left to hold them with, so the gain is smaller and hard to predict.
- **Firmware setting:** The glove adds about half of your own squeeze (`HELP_SHARE`), up to 12 N per finger (`FORCE_MAX_N`). Light squeezes therefore gain much less than 50 N, on purpose. Higher settings press harder on the fingers.
- **Glove surface:** Use a glove with a rubber-coated palm, and keep it clean and dry. In the simulation the whole grip is then 11 to 34% higher than with an uncoated one.
- **Handle size:** Handles of about 40 mm and larger fit best. On thinner ones, and long before a full fist, the rings on neighboring fingers meet and stop you.
- **Wrist:** With straight fingers, the wrist can bend back only to about 38 degrees.

### Step 3: Keep to these limits

- **Never lift 10 kg.** Start with 2 kg over all four fingers. Only the gears in the motors hold the tendons, and a load that is too heavy slowly pulls them out.
- **After bench 3, use your measured limit.** Never exceed 6 kg from the middle segments, 2 kg from the fingertips, or a quarter of that on one finger.
- **Never grip anything fixed, moving or overhead,** such as a railing, a lead or a machine. It can pull the tendons out or keep your hand from opening.
- **Avoid swings and drops.** Either can double a load. Set heavy objects down before releasing.
- **Keep holds short.** A full pull presses harder than the level that can stop blood flow. Release if a finger turns pale, cold or numb. The firmware's hold limit is intended to end a long hold.

### Step 4: Know what the strength tests say

These are computer estimates for a typical, dry print. The target safety factor for the printed parts is 2. All 14 tests reached it in the CAD program and in a [second solver](../analysis/part-stress/README.md) with weaker layers. The lowest results:

| Part | Factor in the CAD | Second solver |
|---|---|---|
| Red lever's tongue | 4.08 | 2.03 |
| Lid, under the red lever | 2.48 | 2.03 |
| Front strap slot, 50 N tug | 2.16 | 2.04 |
| Hole of the spool's front pin | 2.85 | 2.04 |
| Rear strap slot, 50 N tug | 2.29 | 2.16 |
| Spool's drum, held for 10 minutes | 2.40 | 2.24 |
| Red lever | 3.19 | 2.22 |
| Spool's drum, tendon at one point | 2.83 | 2.41 |

Three more parts were calculated separately:

| Part | Factor in the CAD | Second solver |
|---|---|---|
| Box strap slot, 50 N tug | 2.13 | 2.06 |
| Battery cover's catch, 23 N knock | 4.99 | 2.84 |
| Tower under the red lever | 2.30 | 2.10 |

A factor of 2 does not cover a bad print. According to the CAD program, about 1 printed bar in 50 in published tests would have broken at this factor, and a poor print can break at about 0.7 of its load. This is why every tendon gets a proof load and the catch and straps are tested by hand. Repeated pulls have not been tested.

Other estimates:

- **Band pressure is above the comfort limit.** The bands press on the back of the middle segments with a factor of about 0.4 at full pull and 0.7 at 20 N, against a limit of 188 kPa. Pressure starts to feel uncomfortable at that limit. Start with a light grip, keep holds short, and stop if a finger hurts, goes numb or changes color.
- **Ring pressure is below the comfort limit.** The rings press on the back of the finger with a factor of about 1.5 against the same limit, including the little finger's once its motor is tuned lower. A higher factor would need larger rings.
- **PTFE liners:** About 1.4 or more, and they wear. Replace them when a tendon starts to drag.
- **Gearbox:** About 1.6 with the full 3.8 kg on a tendon. This is a bought part and was accepted as it is, because a factor of 2 would allow only 3 kg and take away about a fifth of the added grip. See [step 89](#step-89-tune-the-motor-with-the-scale).
- **Spool:** These figures need spools and release levers printed in polycarbonate (PC), and the 2.5 × 20 mm pin from [step 42](#step-42-press-in-the-front-pin). A PETG spool only reaches about 1.7. The hang test in [step 49](#step-49-one-finger-proof-load-the-tendon) decides.

### Step 5: Check the length on your arm first

1. Cut a 22 × 7.5 cm card. It represents the pack and box.
2. Hold it on the back of your forearm, with one end 28 mm up from the wrist crease.
3. Bend your wrist and elbow fully.

If the card digs into your elbow, wear the box on your upper arm with a longer cable. Plan that cable before you order.

## Ordering

### Step 6: Plan the cost

The project budget is 350 CAD before tax, shipping included.

| Item | Cost (CAD) |
|---|---|
| RobotShop | 37.50 (estimate) |
| DigiKey | 43.21 |
| AliExpress | 159.46 |
| Local stores | 33.39 |
| **Parts subtotal** | **About 274** |
| Shipping for parts | 26 |
| **Subtotal without the circuit board** | **300** |
| Circuit board | About 10 to 25 (estimate) |
| Shipping for the board | About 14 |
| **Total before tax** | **About 324 to 339** |
| With 5% tax | About 340 to 356 |
| With 13% tax | 366 to 383 |

Not included in the total:

- A fifth spring, two tapes and the Pico's pin strips. These are required and add about 9.
- Shelf liner, about 2, and a pair of coated knit gloves, about 4, if you have none.

With the extra 9, the total stays within budget if the board's quote is 27 or less.

If the board maker charges the lid board as a second design, order the main board alone and build the lid board on perfboard. The total is then about 328 to 343.

Most prices are estimates or were read from search pages. Printed parts and filament are not counted. The list assumes you already have:

- A 12 V adapter of 1 A or more with a plug that fits the charger
- Super glue, polyester thread and heat-shrink
- 10 cm of 10 mm ribbon, and bead cord
- A thin, snug knit work glove whose palm and fingers are coated with latex rubber, or with nitrile if you are allergic to latex, in your size. Keep the second glove of the pair: its palm makes the patches for the sensors. About 4 CAD if you have none (not in the total)
- Two AA cells in a holder
- A hardwood block, a dowel and a thin sleeve
- Every tool in the [tool list](#tools)

**To save money,** skip the grease or craft foam if you have them, or borrow a balance charger. **If you have money left,** buy spare fuses first. Always buy eye protection if you do not have it.

### Step 7: Order from RobotShop and DigiKey

**RobotShop** (ca.robotshop.com): E-S Motor "6V 380:1 Micro Metal Gearmotor LP, 36rpm" (4x). The price was not confirmed. Allow about 9.38 each, 37.50 in all, which is what the faster version costs. Shipping is about 12.

> [!IMPORTANT]
> Check for 380:1, LP (low power), 6 V and a 3 mm D shaft 10 mm long. The faster HP and MP versions draw too much current. The 298:1 version has a weaker gearbox.

**DigiKey** (digikey.ca): about 43.21. Shipping is about 8.

| Part | Qty | Cost (CAD) |
|---|---|---|
| DRV8833PWPR motor driver, bare chip. Order PWP, which has the heat pad. PW does not | 2 | 9.24, check the price |
| CD74HC4067SM96 multiplexer | 1 | 0.97 |
| Capacitors for the drivers | 6 | About 1.00 |
| 47 µF 16 V 1210 capacitor | 2 | 3.72 |
| Board extras: 47 µF, 100 nF (4x), 2.2 kΩ, 0.75 A polyfuse | 1 set | About 3.00 |
| 1206 tuning resistors: 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 5.6 and 10 Ω | 4 of each | About 4.32 |
| Resistors: 220 kΩ (10x), 100 kΩ (3x), 33 kΩ (2x), 1 kΩ (3x), 10 kΩ (1x) | 1 set | About 3.85 |
| 10 kΩ 0805 resistor | 8 | About 0.65 |
| Raspberry Pi Pico 2, SC1631 | 1 | 9.21 |
| Glass reed switch, normally open, 10 mm long (Littelfuse MDSR-10 type) | 1 | About 2.50 |
| 3 A chip fuse | 1 | About 0.90 |
| 0.5 A chip fuse | 2 | About 1.20 |
| Balance socket, B3B-XH-A | 1 | 0.20 |
| 1N5819HW diode | 2 | About 0.80 |
| MMBT3904 transistor | 1 | About 0.25 |
| AO3401A P-MOSFET | 1 | About 0.60 |
| SMBJ8.5A diode | 1 | About 0.80 |

The complete list is in [`bom/bom.csv`](../bom/bom.csv).

### Step 8: Order the circuit boards

The board has 4 layers and is 1.6 mm thick. The small lid board is a snap-off corner. The price is estimated for five pieces from JLCPCB. The current files are in [`pcb/rev3`](../pcb/rev3/README.md), with manufacturing files, a KiCad copy, a full-size print and a parts list. See the [ordering notes](../pcb/README.md#ordering).

1. Get a quote first. The estimate is 10 to 25 CAD plus about 14 shipping, and no current price was found.
2. Print page 1 of the sheets at 100%. Place the real parts on it: plugs (ZH, XH), slide switch, buzzer, converter and protection board.
3. Check the files in the board maker's viewer. The board maker's own rule check has not been run on them.

If the maker charges the lid board as a second design, order the main board alone and cut the lid board from perfboard (about 4 CAD).

### Step 9: Order the electronics from AliExpress

> [!NOTE]
> These items were found on search pages and the exact versions are not confirmed. Check the size on each item's page. Item numbers go at the end of the address: `aliexpress.com/item/NUMBER.html`.

All AliExpress orders together cost about 159.46, with shipping of about 6.

| Part | Qty | Cost (CAD) | Item |
|---|---|---|---|
| DF9-40 force sensor, 2 kg (5x) and 5 kg (5x) | 10 | 40.50 | 32963251918 |
| Battery, Gens Ace GEA4502S45JS. Choose the option "450mah 2S 45C JSYP", because the page opens on a smaller pack | 1 | 15.58 | 1005012783396389 |
| 2S protection board, Balance version | 1 | 1.99 | 1005001645794453 |
| Balance charger, iMAX B6 type, without adapter | 1 | 18.48 | |
| Mini-360 step-down converter | 1 | About 2.00 | |
| SS12D00G3 slide switch | 1 | About 1.00 | |
| Low round-pin socket, 1 × 20 | 2 | About 3.00 | |
| Round male pin strip for the Pico | 2 | About 2 | |
| Round neodymium magnet, 3 × 1 mm. Do not use a larger one, because it would hold the reed switch closed for too long | A few | About 1.00 | |
| Active 3 V buzzer | 1 | About 2.20 | |
| ZH 1.5 mm wired plugs with board sockets, 2, 4 and 5 pins. The set must include the sockets, with one upright 4-pin socket | 1 set | About 9.07 | |
| XT30 pair, unbranded | 2 | 3.59 | |

Power the charger from a 12 V adapter. Set it to LiPo, 2S, balance, 0.4 A.

### Step 10: Order the mechanical parts from AliExpress

These versions are also not confirmed.

| Part | Qty | Cost (CAD) | Item |
|---|---|---|---|
| Braided line, 0.6 mm, 100 lb | 1 | 8.33 | 1005008908851938 |
| Close-wound spring, 3 × 300 mm, 0.5 mm wire | 4 | 7.64 | 1005012759172799 |
| Fifth spring, for the release test piece | 1 | About 2 | |
| PTFE tube, 1.6 × 0.8 mm | At least 2 m | 7.89 | 1005009232008696 |
| Brass tube, 3.5 mm, 0.2 mm wall | 1 | 6.33 | 1005007022949405 |
| M2 self-tapping screws with a Phillips pan head, 4 mm and 10 mm. Every screw in the glove is one of these two | 1 set | About 5.92 | |
| Soft pins, 2.5 × 10 mm | 10 | 3.59 | 1005013137229256 |
| Hardened steel pins (DIN 6325 or ISO 8734), 2.5 × 20 mm and 2 × 14 mm (4x each). Not the soft stainless kind. Check that they measure 2.50 and 2.00 mm | 1 set | About 6.00 | |
| Double-sided hook-and-loop strap, 20 mm wide, 1 m. One for the pack and one for the box | 2 | About 3.50 each, 7.00 total | |
| Flexible glue | 1 | 6.03 | 1005008619001902 |
| Silicone cord, 1 mm. Plain silicone, not fabric-covered | 1 | About 2.35 | |

### Step 11: Buy the rest nearby

All prices are estimates, about 33.39 in total.

| Part | Cost (CAD) |
|---|---|
| 1.95 mm drill bit | 2.00 |
| 3 mm EVA sheet and foam tape, from a dollar store | 4.89 |
| Fifty M1.6 washers, zinc-plated or plain steel, not stainless | 3.00 |
| Round metal craft beads, 3 mm | 2.00 |
| PTFE grease | 6.00 |
| Thin-jacket wire, 22 AWG, 1 m | 3.50 |
| 30 AWG silicone wire, 20 m | 6.50 |
| Braided sleeve, 6 mm | 3.00 |
| Craft foam, 1 mm and 2 mm | 2.50 |
| Polyimide tape and cloth tape (not in the total) | About 5 |

Rosin-core solder wets plated washers. Only stainless washers need acid flux.

### Step 12: Measure before you print the box

The sizes below are what the CAD uses. None are confirmed, so measure every part.

| Part | Size in the CAD | Check |
|---|---|---|
| Protection board | 38 × 8 × 2 mm, in its heat-shrink | Must fit under the Pico |
| Buzzer | 9 mm round, 5.5 mm high (TMB09A03 type) | Low-cost ones may differ. Pins must be 5 or 5.5 mm apart, and it must run from 3.3 V through the transistor |
| USB cable plug | – | Must reach the Pico through the slot with the cover off |
| Battery | 56 × 31 × 11 mm | The bay takes up to 57 × 32 × 12.1 mm. Sellers allow ±5 mm on the length. The thick leads and the 45 mm balance wires must come out at opposite corners of one end |
| Thin wire | 0.8 mm across | Thicker wire does not lie flat in the foam |
| Force sensor | 9 mm disc on a flat tail 6 mm wide that runs 31 mm past it | – |
| Motor | – | Winding should measure about 17 Ω. About 9 Ω is the faster version, which must not be used |

## Test the Release and One Motor First

| Parts | Tools |
|---|---|
| Printed test piece, spool, release lever and sled (1x each) · 380:1 gearmotor (1x) · close-wound springs (5x) · PTFE tube · 3.5 mm brass tube · M1.6 washers · soft 2.5 mm pins (5x) · hardened pins, 2.5 × 20 mm and 2 × 14 mm · braided line | Calipers · fine flat file · soldering iron · vise · hardwood block and drill · luggage scale · weights up to 6 kg · eye protection |

### Step 13: Print the test pieces

The files are in [`cad/print/`](../cad/print/README.md). Do not use the ones in `archive/`, which are out of date.

Print the release test piece (`pack_catch_test`), one sled in PETG, and one spool and one release lever in polycarbonate (PC): 0.4 mm nozzle, 0.12 mm layers, 6 walls, 100% infill. Do not rotate the files.

PC needs a nozzle of 260 to 280 °C, a bed of about 100 to 110 °C and dry filament. If your printer cannot do that, order the four spools and four release levers in PC from a print service or a school workshop. Use the PC parts for this test too, because it also checks how they fit.

| Part | Supports | Brim | Time |
|---|---|---|---|
| Release test piece | Off | – | About 1 h 45 min |
| Spool | From the bed only | 4 mm | About 17 min |
| Release lever | Off | 4 mm | About 5 min |
| Sled | Off | – | About 1 h 15 min |

### Step 14: Find your printer's two fits

1. Push the spool's plain round end into the four open bearings on the side.
2. Push the 2.5 mm pin into the four upright holes.
3. In each row, find the tightest one that turns freely and count its dots. It must be the first or second. If it is not, tune the printer and print again, because a looser pin can release by itself.
4. Set these values in the sled before printing the sleds:

| Dots | Bearing play | Trip pin play |
|---|---|---|
| One | 0.1 mm | 0.05 mm |
| Two | 0.2 mm | 0.15 mm |

### Step 15: File the release pin

1. Slide a soft 2.5 mm pin through the filing block on the test piece until it stops.
2. File both open ends down level with the block, without turning the pin in between. Stop as soon as the file starts to mark the plastic. The block is soft and will not stop the file, so measure often near the end.
3. Measure both ends with calipers. **1.20 to 1.25 mm must be left.**
4. Smooth the edges and wipe on a little PTFE grease.

Make all four pins now, plus one spare.

> [!WARNING]
> Never go under 1.15 mm. Too little of the pin would then hold the ferrule. A pin over 1.25 mm may not release.

### Step 16: Make the ferrules

Make five.

1. Roll the 3.5 mm brass tube under a craft knife until it parts. File the piece flat at 6 mm.
2. Select two zinc-plated or plain steel washers, each 3.95 to 4.0 mm across and together 0.55 to 0.60 mm thick. One washer alone bends.
3. Make a jig in a hardwood block: a pocket 4.05 mm across and 0.6 mm deep, with a 1.6 mm steel pin standing in the middle.
4. Drop both washers over the pin and stand the tube on them.
5. Solder with a thin fillet all round and none beyond the edge of the washers.
6. Pull hard on the washers with pliers. Nothing may move.

If you only have stainless washers, use acid flux and wash it off well.

### Step 17: Make a load plate

1. Drill four 2 mm holes through a 10 mm hardwood block, spaced like the pack's tendon exits.
2. Glue an M1.6 washer over each hole on one side.

In every load test, clamp this plate to the table. The housing's end presses on the washer, and the tendon runs through the hole to the weight or scale.

> [!WARNING]
> Always use the load plate. Without it, the tendon drags the sled against its thin end stops, which can break.

### Step 18: Make and squeeze the housings

1. Cut the hooks off the springs and file the ends flat.
2. Push PTFE tube right through each spring.
3. Super-glue each spring into a ferrule, against its washers. Trim the tube flush.
4. Run a tendon through, with a washer and knot at the ferrule. Rest the other end on the load plate and pull to 5 kg. The spring may shorten by 2 mm at most. If it shortens more, it is not close-wound, so return it.
5. Wipe a thin film of PTFE grease on a tendon and run it through each housing twice.
6. **Friction check:** Bend the housing in a half circle around a 10 cm tin. Hang 2 kg on one end of the tendon and pull the other end slowly with the luggage scale. Read the scale while the tendon moves.

| Reading | Meaning |
|---|---|
| Up to 2.7 kg | Good. The simulated grip figures assume this |
| 2.7 to 3.0 kg | Usable, with about a fifth less added grip |
| Over 3.0 kg | Rough tube, which can halve the added grip. Try another PTFE tube, or the bare spring without one |

Leave four housings at full length for now. They are cut to your arm in step 37, before any tendon goes in. Use a 10 cm piece of the fifth spring for the release test.

### Step 19: Put the release test together

You need the test piece, one release lever, a ferrule on its 10 cm housing, one filed pin and a hardened 14 mm pin.

1. Press the 14 mm pin across the test piece and tie the tendon around it with a double figure-eight knot.
2. Lead the tendon forward through the tunnel, the ferrule and the housing.
3. Fit the lever as in [step 46](#step-46-fit-the-release-lever).

### Step 20: Load it in stages

1. Put on eye protection.
2. Clamp the filing block in a padded vise, with the housing's end on the load plate.
3. Hang the weight no more than 5 cm above the floor. Keep hands and feet out from under it.
4. Hang 2 kg, then 3.6 kg, then 4.8 kg. Look for cracks after each.

**Pass:** The ferrule stays put with 4.8 kg for ten minutes, and nothing slips, cracks or turns white. If it fails, stop and print it again.

### Step 21: Let go twenty times

1. With 4.8 kg on, pull the lever's tab toward the filing block with a loop of thread and the luggage scale.
2. After each try, hold the lever open, push the ferrule forward past the pin again and let the lever close.

**Pass:** All 20 tries release, each under 0.8 kg. The ferrule slides back at least 12 mm, and the lever never moves by itself.

> [!CAUTION]
> If this test fails, stop here. The emergency release depends on it.

### Step 22: Try the top load

1. Hang 6 kg for ten seconds, three times.
2. Release once more.

**Pass:** No crack, whitening or slip. If it fails, print that part again and repeat the release test.

### Step 23: Test what one motor holds

Between grips only the gears in the motors hold the tendons. There is no ratchet. This test decides whether to go on, so do it before printing the pack.

1. Build one motor into the printed sled. Follow steps [39](#step-39-tie-the-tendon-to-the-spool) to [43](#step-43-press-in-the-cross-pin-and-lead-the-tendon).
2. Clamp the sled upright in a padded vise with its front end down, so the tendon hangs straight out of the tunnel. Keep the motor's two wires apart.
3. Hang 2 kg, then 3.8 kg, then 5 kg, for ten minutes each. Take the same precautions as in step 20.

| Result | Meaning |
|---|---|
| Holds 5 kg without turning | **Pass** |
| Slips between 3.8 and 5 kg | The glove can lose its grip when the power fails |
| Slips under 3.8 kg | It holds only while the firmware keeps pulling |

> [!CAUTION]
> If it slips at any load, stop here and do not print the pack. The older version with a ratchet is in [`archive/ratchet-version-2026-12-30`](../archive/ratchet-version-2026-12-30/).

## Measure and Print

| Parts | Tools |
|---|---|
| PETG · red PETG · PC · TPU 95A · PTFE tube | 3D printer with a 0.4 mm nozzle · calipers |

### Step 24: Measure each finger for its ring and band

Put the glove on first, because the rings and bands go over it. For each finger, measure with calipers:

1. **Ring:** width (side to side) and thickness (back to palm) at the middle of the first segment.
2. **Band:** the same at the middle of the second segment.
3. **Taper:** both again, 12 mm nearer the tip. The difference is how much the finger narrows.
4. **Spacing:** the distance from the middle of the ring's position, and of the band's, to the crease of the middle joint. This sets how far the finger can bend before the two parts meet.

Current ring sizes in the CAD:

| Finger | Width × thickness (mm) |
|---|---|
| Index | 19.5 × 19.7 |
| Middle | 19.2 × 20.2 |
| Ring | 17.3 × 17.8 |
| Little | 16.3 × 14.8 |

The print files cover these sizes and, in steps of 1 mm, up to 2 mm smaller and 2 mm larger. Pick the nearest one for each finger, and the larger one if you are between two. Do not add clearance, because the 1 mm foam liner provides it. If no size is within 1 mm, if the taper differs by more than 1 mm or the spacing by more than 2 mm from the [list](../cad/print/README.md#rings-and-bands), change the CAD instead.

### Step 25: Check the base on your forearm

The pack and box are shaped on one generic adult forearm.

1. Print the pack's base first.
2. Hold it on your forearm, with the front edge about 28 mm behind the wrist crease.

Gaps up to about 2 mm are fine. If the base rocks or pinches, reshape it before printing the rest.

### Step 26: Print the pack parts

Print these only after the release test and the motor test pass. The spools and release levers are PC, all other parts PETG, with a 0.4 mm nozzle. Times are slicer estimates for the files in [`cad/print/`](../cad/print/README.md).

| Part | Qty | Orientation | Layer (mm) | Walls | Infill | Supports | Time each |
|---|---|---|---|---|---|---|---|
| Base | 1 | Front end down | 0.2 | 3 | 25% | From the bed | 5 h 32 min |
| Lid | 1 | Front end down | 0.2 | 3 | 20% | Yes | 3 h 48 min |
| Sled | 3 more | Underside down | 0.12 | 6 | 100% | No | About 1 h 15 min |
| Spool, in PC | 3 more | D-bore end down, as the file lies | 0.12 | 6 | 100% | From the bed only, 4 mm brim | 17 min |
| Release lever, in PC | 3 more | As the file lies | 0.12 | 6 | 100% | No, 4 mm brim | 5 min |

- Print the base and lid as a pair, on the same printer with the same filament.
- The sleds use the same 0.12 mm layers as the test piece, so its fits carry over. Each sled still gets its own proof load.

### Step 27: Print the two special files

**Release plate:** Print `pack_plate_print`, not `pack_plate`.

- PETG, rear edge down, 0.2 mm layers, 3 walls, 100% infill
- Supports from the bed, under the tongue near the top
- About 1 h 33 min
- Snap the foot off afterward and sand that edge flush, or it rubs on the lid

**Back-of-hand guide:** Print `hand_guide_print`, not `hand_guide`.

- TPU 95A, on its foot as the file lies, 3 walls, 100% infill, no supports, no brim
- 2 h 54 min
- Cut the foot off afterward with scissors

**Red lever:** Print this at the same time.

- Red PETG, flat top down, 0.2 mm layers, 4 walls, 100% infill, no supports
- About 15 min

> [!NOTE]
> The full CAD assembly contains the assembled versions of the plate and guide. Print the two `_print` files from [`cad/print/`](../cad/print/README.md) instead.

### Step 28: Print the box parts

PETG, 0.2 mm layers, 4 walls, 40% infill.

| Part | Orientation | Supports | Time |
|---|---|---|---|
| Body | Front end down | Yes | 4 h 02 min |
| Battery cover | Rear end down | Yes | 1 h 19 min |
| Front lid | Front face down | Yes | 1 h |

Print the body and battery cover as a pair.

### Step 29: Print the bore gauge

1. Print `hand_bore_gauge` flat in dry TPU 95A, with 0.12 mm layers, 6 walls, 100% infill and no supports. It takes about 1 h 25 min.
2. Push PTFE tube, warmed and stretched thin, into each of its four U-shaped tunnels and pull it through. The tunnels are 1.7, 1.8, 1.9 and 2.0 mm, marked with one to four dots.

The rings use 1.9 mm. Continue if the three-dot tunnel takes the tube and grips it without kinking it. If only a larger one does, tune the printer or change the tunnel size in the CAD.

### Step 30: Print the rings and bands last

Print four rings and four bands in your own sizes, in dry TPU 95A with 0.12 mm layers, 6 walls, 100% infill and no supports.

| Part | Orientation | Time each |
|---|---|---|
| Ring | On its slanted wrist edge, as the file lies | 55 min to 1 h 27 min |
| Band | On its fingertip edge, as the file lies | 38 to 54 min |

TPU often prints slower than the slicer predicts. The layers must bond well. Nothing may peel when you bend a piece hard.

## Base and Straps

| Parts | Tools |
|---|---|
| Printed pack base · 1 mm craft foam · 20 mm double-sided hook-and-loop strap (2x) · shelf liner | Scissors · needle and thread, or a stapler · clamp · luggage scale |

### Step 31: Stand the base on the bench

1. Place the base with its curved side down.
2. Remove any supports and stringing from the four front holes, the snap notches and the strap wings.

### Step 32: Glue the foam pad under it

Glue on only the 1 mm layer, the one with the slot cut in it. Press from the middle outward.

- The sensor ribbon and the 2 mm layer follow in step 84. The CAD shows both layers as one pad.
- The foam stops short of the four strap slots. Everywhere else it reaches about 2 mm past the hard edges.

### Step 33: Make the straps

Use 20 mm double-sided hook-and-loop strap, with hooks on one side and loops on the other.

| Strap | Length |
|---|---|
| Pack, front | 310 mm |
| Pack, rear | 400 mm |
| Box | 410 mm |

Cut each one 40 mm longer and trim it on your arm. For each strap:

1. Keep the soft loop side toward the skin. Take each end up behind the bar, out through the slot and down over the bar.
2. Overlap the two ends by 50 mm under the forearm, hooks on loops, with the thumb-side end on top.
3. Fold the last 10 mm of the thumb-side end onto itself as a grip.
4. Glue a 60 × 18 mm piece of grippy shelf liner in the middle, on the skin side.
5. Sew or staple the little-finger-side end to the strap under it, so only the top end opens. Cover any staple with cloth tape.

The box has its own strap. It goes through both slots of its pair, with the ends overlapped the same way. You must be able to open and close each strap with one hand.

### Step 34: Tug test the front strap

1. Clamp the pack base to the table.
2. Hang or pull 5 kg (50 N) on the front strap, ten times, in the direction it runs on your arm.
3. Repeat for the rear strap.

**Pass:** The bar and slot show no crack or white mark, and the overlap does not creep.

## Glove, Rings and Housings

| Parts | Tools |
|---|---|
| Coated knit glove · back-of-hand guide · rings (4x) · bands (4x) · 1 mm craft foam · housings from step 18 (4x) | Needle and thread · fine flat file · smooth tapered awl, warmed · scissors |

### Step 35: Sew the guide onto the glove

1. Position the guide on your hand with the narrow edge toward the wrist and the channels toward the knuckles. Mark its place.
2. Take the glove off and sew through the guide's edge holes.

### Step 36: Line the rings and bands

Glue a 1 mm foam strip inside each ring and band, trimmed so its ends just meet.

For small hands, use 0.5 mm foam and print the next smaller size.

### Step 37: Cut and flare the four housings

> [!IMPORTANT]
> Do this before any tendon goes in, because a later cut would damage it. No battery, and no motors pulling.

1. Put the glove on, with the rings lined and slid on without glue. Strap the empty base to your forearm, front edge 28 mm behind the wrist crease.
2. Let your hand rest, with the fingers a little bent and the wrist straight.
3. Lay each housing from inside the base, out through its front hole and through the guide, to its ring's socket. Hold the ferrule so that its washers just touch the inside of the front wall. They also fit through the hole, so do not let go.
4. Mark the housing **48 mm** past the socket's floor. Take it off, cut at the mark and file it flat.
5. **Length check:** Put the housing back and hold its cut end on the socket's floor. The spare length now pushes the ferrule back into the base. Measure from the inside of the front wall to the washers:

   | Hand | Distance |
   |---|---|
   | Relaxed, wrist straight | About 48 mm |
   | Around a handle about 4 cm thick, wrist straight | About 35 to 42 mm |
   | Closed as far as the rings let you, wrist bent forward 30 degrees | **At least 18 mm** |

6. At the hand end, which will be glued into the ring, pull the PTFE liner out a few millimeters. Open its end with a warm awl into a lip about 2.8 mm across, and draw it back against the spring's end. The lip keeps the liner from working its way through the ferrule's 1.7 mm hole. Do this before that end is glued into its ring.
7. Label each housing with its finger.

> [!WARNING]
> This spare length is the way the red lever lets the tendons out. With a housing that is too short, the lever frees the finger only partly. If the last row shows less than 18 mm, make a new, longer housing.

## The Four Motor Sleds

| Parts | Tools |
|---|---|
| Gearmotors (4x) · sleds, spools and release levers (4x each) · hardened pins, 2.5 × 20 mm (4x) and 2 × 14 mm (4x) · filed pins (4x) · housings (4x) · braided line · red and black 30 AWG silicone wire · 1 mm silicone cord · bead cord | 1.6, 1.95, 2.5 and 2.6 mm drill bits · padded vise · soldering iron · two AA cells in a holder · load plate · weights up to 6 kg · eye protection |

### Step 38: Clear the first sled

1. Turn a 2.6 mm drill by hand through the upright hole beside the tunnel, until a filed pin turns freely in it.
2. Smooth the tunnel, which is open underneath. Rub it with fine sandpaper wrapped around a piece of the 3.5 mm brass tube, until a loose ferrule slides through under its own weight. A 4.2 mm drill does not fit, so do not force one in.
3. Before pressing any pin, turn a 2.5 mm drill by hand through the bore at the front and a 1.95 mm drill through the bore across the sled.

### Step 39: Tie the tendon to the spool

1. Cut 90 cm of braided line.
2. Push one end through the cross hole in the thick collar, from the narrow side to the wide recess.
3. Tie one overhand knot and melt the end to a small bead. Pull it into the recess with a drop of super glue. Nothing may stand above the collar.
4. Wind two turns on the collar, side by side and never crossed.
5. Mark the tendon with a pen where it leaves the second turn.

> [!WARNING]
> The two turns must always stay on, because they carry most of the pull. If the mark ever comes out under load, stop and wind it back.

### Step 40: Push the spool onto the motor

1. Solder 22 cm of red and black 30 AWG silicone wire to the motor's two tabs, under 3 seconds each.
2. Glue the two wires side by side into a flat ribbon with dots of flexible glue. Leave them separate for 60 mm from the point where they will leave the sled's rear corner, because that part has to roll.
3. Turn the spool until its D bore meets the shaft. Push it on by hand until it stops just short of the gearbox.

The spool should slide on. If it needs force, ease the bore with a 3.1 mm drill turned by hand. Forcing it can damage the small gearbox.

### Step 41: Drop both into the sled

1. Turn a 2.6 mm drill by hand to the bottom of the spool's front bore, 3.9 mm deep.
2. Put a little PTFE grease on the spool's rear journal.
3. Lower the motor and spool in together. Press until the motor clicks under its two lips, with its rear end against the stop block. The spool lies loose in its open bearing. The tendon pulls it down, and the plate above keeps it in.
4. Lead the motor's far wire through the upper hole in the sled's rear fin. The lower hole is for the return cord.
5. Bring both wires out on the sled's little-finger side. Hold them at that rear corner and in the hole with drops of flexible glue, so that no pull reaches the solder.

### Step 42: Press in the front pin

1. Hold the sled in a padded vise.
2. Press the hardened 2.5 × 20 mm pin through the front wall and deep into the spool. The spool must still turn freely on it.
3. Leave 0.8 mm standing out, so pliers can pull the pin for a repair. If the pin slides in loosely, hold its front end with a drop of super glue.

Do not use a shorter or thinner pin. Its tip supports the spool inside the drum, and a 2 mm pin bends so much that it can split the sled.

### Step 43: Press in the cross pin and lead the tendon

1. Press the hardened 14 mm pin across the sled, under the spool.
2. Check that a strip of paper passes between the drum and this pin. If it does not, sand the drum lightly there.
3. Lead the tendon from the drum, down around this pin and forward through the tunnel.

### Step 44: Check that the spool turns both ways

1. Touch the motor's wires to two AA cells in a holder. The spool must wind the tendon in evenly, with no knot or turn rubbing the sled.
2. Swap the two wires. The spool must run back just as freely.
3. Keep the wires apart and pull the tendon by hand. It must feel firmly held.

If any check fails, stop and fix it.

### Step 45: Feed in the housing and seat its ferrule

1. Take the index finger's cut and flared housing. From inside the base, push its flared end out through the first front hole. The ferrule's flange also fits through this hole, so hold the ferrule and do not let it follow.
2. Thread the tendon through from the ferrule end.
3. Hold the sled upside down and bring the ferrule into the open bay behind the front wall. Slide it forward until its washers meet the thin front plate.

### Step 46: Fit the release lever

1. Glue the lever onto the longer flat of a filed pin. The hole is slightly loose on purpose, so press the pin's flat against the hole's flat while the glue sets.
2. Lower the pin into its hole behind the ferrule.
3. Tie a loop of bead cord from the lever's hole to the hole in the side wall, just tight enough to hold the lever on its stop. Lay it in the lever's two grooves and the notch in the wall, so nothing rubs it.
4. **Release check:** Push the tab toward the thumb side. The ferrule must slide back freely. If it does not, measure the pin. It must be 1.20 to 1.25 mm. If it is not, make a new one.
5. **Hold check:** Slip two layers of printer paper between the lever and its stop. Push the ferrule forward again and pull back on the housing with 4.8 kg, clamped and guarded as in the release test. It must still hold. If it slips, use wider washers or a new pin.

### Step 47: Set the sled on its rail

Lower the sled so the groove underneath sits over the rail. It should slide its full 60 mm under its own weight when you tilt the base.

### Step 48: Tie in the return cord

Use plain 1 mm silicone cord. Fabric-covered elastic cannot stretch this far.

1. Clear both small holes in the rear wall with a 1.6 mm drill.
2. Loop the cord through the lower hole in the sled's rear fin, under the wires, out through one of the holes in the rear wall and back in through the other.
3. Tie it with a double overhand knot and 5 mm tails, so the loop measures 22 mm lying flat.
4. Proof-test it: stretch it to 77 mm and hold it for a minute. The knot must not slip.

With the sled at the front stop, the loop is stretched to 67 mm. It is just taut 46 mm from there and slightly slack nearer the elbow. Check that the slack stays under the wires' corner and catches on nothing.

### Step 49: One finger: proof-load the tendon

1. Clamp the base to the table with the housing's flared end on the load plate. Take the same precautions as in the release test.
2. Hang 2, 3.6 and then 4.8 kg on the tendon for ten seconds each, with the motor's wires apart. Look for cracks after every stage.
3. Hang 6 kg for ten seconds, three times, and no more. This proves the sled at 59 N and the drum at about 47 N, the most the motor will pull with.
4. Unload it and check that the flared lip is not torn.
5. Run the tendon off with the AA cells. Inspect the drum, knot and pin wall.

If the gears let the tendon creep out, wind it back with the AA cells and continue. That is a slip, not a break, but write down the weight.

**Pass:** No crack or whitening. Either one means a new print, a little hotter and with less fan. If that one fails too, find out which part cracked. Order that part from a print service: a spool in PC, a sled in SLS nylon (PA12). Continue only after it passes, with the two turns wound back on.

### Step 50: Build and proof-load the other three

Build them the same way, in this order: middle, ring, little. Load each one like the first before building the next.

Then route the motor ribbons:

1. Each ribbon has its own gap, always on the little-finger side of its sled. The last one runs in the shallow channel in the pack's side wall.
2. Stand the ribbon on edge on the floor of its gap. Glue it down with dots of flexible glue over the last 38 mm before the rear wall, and no further forward.
3. Leave the rest loose, about 52 mm up to the sled's corner. It runs forward, turns up in one round bend about 10 mm high, and comes back along the top to the sled's corner.
4. Behind the sleds, lay the ribbons in the tray along the rear wall and out through the cable opening in order, with none crossing. Label each one.
5. Slide each sled from end to end. The bend must roll along the gap without catching, folding sharply or pulling tight at either end. If it pulls tight, free the glue and give it more length.

## Circuit Board and Battery

| Parts | Tools |
|---|---|
| Circuit board · parts in [`parts_list.csv`](../pcb/rev3/parts_list.csv) · Pico 2 · Mini-360 converter · protection board · battery · XT30 pairs (2x) · 22 AWG wire | Fine-tipped soldering iron · flux · solder wick · magnifier · multimeter · bench supply with a 2 A limit · balance charger · eye protection |

### Step 51: Check the bare board

1. Snap off the small lid board at its corner.
2. Set the multimeter to continuity. Touch the test pads VSW, VM, 5V, 3V3 and GND, each one against every other.

**Pass:** No pair beeps. If one does, do not use that board.

### Step 52: Solder the chips

Solder the chips first, while the board is still flat: U4 (multiplexer), then U2 and U3 (motor drivers).

1. Align the dot on each chip with the dot at pin 1.
2. Apply flux and tack one corner leg. Check that every leg sits on its pad, then solder the rest.
3. Look for solder bridges with a magnifier and remove them with wick.
4. Turn the board over. Fill the hole under each driver from the back with a wide, hot tip, to solder its heat pad.

### Step 53: Solder the small parts

Solder both sides, lowest parts first. Each location has its name printed beside it. The values are in [`parts_list.csv`](../pcb/rev3/parts_list.csv).

| Reference | Part |
|---|---|
| D1, D2, D3 | Diodes. The stripe goes to the K |
| Q1 | P-MOSFET, on the back |
| Q2 | MMBT3904 |
| F1 | 3 A fuse, on the back |
| F2, F3 | 0.5 A fuses, on the back |
| F4 | Polyfuse |
| RSA2, RSB2, RSA3 | 1.2 Ω resistors for motors 1 to 3. They start each motor low. Without them a motor gets no current |
| RSB3 | 1.8 Ω resistor for motor 4 (little finger), which is tuned lower |

**Pass:** Check the test pads again. No pair gives a beep that stays on.

### Step 54: Set the converter and solder it on

1. Read the names printed on the Mini-360's pads and match them to the board.
2. On the bench, feed its input with 7.4 V. Turn its small screw until the output reads 4.8 V.
3. Put a drop of lacquer on the screw so it cannot move.
4. Solder it on four short pins, 0.8 mm above the board.

### Step 55: Fit the protection board

1. Compare its pad names (B−, BM, B+, P−, P+) with the names on the circuit board. If any differ, stop and open an issue.
2. Stick it down on 1 mm foam tape.
3. Join each pad with a short piece of bare wire.

It sits under the Pico.

### Step 56: Solder the sockets

1. Solder the two round pin strips under the Pico.
2. Push the two 20-pin sockets onto them, stand them in their holes and solder. This keeps them straight.
3. Leave the two corner pins by the USB end unsoldered. Their holes have no metal ring and nothing uses them.
4. Pull the Pico off again and put it away.

### Step 57: Solder the plug sockets

The plug sockets stand in one row along the front edge, with their openings to the front: little with ring, middle with index, and motors 1 to 4. The upright 4-pin socket goes at LID.

For each socket, solder one pin, check that the socket sits flat, then solder the rest.

- Leave the place marked SERVO empty.
- Solder a 10 mm piece of bare 22 AWG wire across the two CUT-OFF holes instead of a socket. The motors' supply runs through it.

### Step 58: Solder the buzzer

Place the buzzer's + pin in the hole nearer U4.

### Step 59: Solder the balance socket

> [!WARNING]
> The battery must be unplugged while you solder. Nothing is plugged into the board yet.

1. If a clear clip covers the battery's balance plug, remove it permanently. It does not fit in the box.
2. Push the loose 3-pin socket onto the battery's balance plug.
3. With the multimeter, find which pin of the socket is battery minus.
4. Unplug the battery.
5. Solder the socket so that this pin goes into the hole marked −. The socket fits either way around, so check twice.

### Step 60: Build the lid board

The main switch is on this board, so it is needed for the first power-up.

1. Solder the slide switch.
2. Take the 4-pin plug with its leads for the LID socket. Cut the two middle leads off at the plug, because only the outer two are used.
3. Solder the SW lead to the lid board's SW hole. Keep it 80 mm long.
4. Leave the G lead and the G hole free. The red lever's switch goes between them in step 71. Until then, join the two with a clip lead for each test.

The plug has 4 pins on purpose, so that no motor plug fits there.

### Step 61: Fit the battery's plug

> [!CAUTION]
> The battery is always live. Work on a surface that cannot burn and wear eye protection. Cut and finish one lead before touching the other. If you have not soldered a live battery before, have someone with experience do this step.

1. Cut each thick lead to 80 mm and solder it to the XT30 half with sockets (female). Red goes to the contact marked +.
2. Leave the three thin balance wires at their original length. They are long enough.
3. Measure the balance plug. Black to middle should read about 3.7 V, and black to red about 7.4 V.

### Step 62: Charge the battery

1. Make a charging lead with the other XT30 half.
2. Take the glove off, take the battery out and unplug both of its plugs. Place it on a surface that cannot burn.
3. Charge with the settings LiPo, 2S, balance, 0.4 A. Stay with it.

Never use a battery that is swollen, dented or punctured.

### Step 63: Solder the XT30 leads

1. Solder two 20 mm pieces of 22 AWG wire from the box half of the XT30 to the board: red to BATT +, black to BATT −.
2. Before the battery goes near it, check both ends with the multimeter:
   - On the battery's plug, the + contact must read plus.
   - With nothing plugged in, the matching contact on the box plug must beep to BATT +.

### Step 64: First power, with the Pico out

Use a bench supply set to 7.4 V with a 2 A current limit. Do not use the battery yet.

1. Plug the lid board in at LID and lay it on something that does not conduct.
2. Connect the supply's plus to the red contact through the spare XT30 half. Clip its minus to the GND test pad. Without the battery's balance plug, the protection board blocks the black lead.
3. Switch on and measure:
   - The 5V test pad must read 4.8 V.
   - SLP must read under 0.5 V, measured at the socket hole for Pico pin 14 (GP10).
4. Switch off and remove the supply.

If anything gets warm or the supply reaches its limit, switch off and find the cause.

### Step 65: Fit the Pico

Push the Pico into its two sockets, over the converter and the protection board, with its USB end toward the elbow. Nothing may touch its underside, and nothing may press the BOOTSEL button.

## Wiring and the Box

| Parts | Tools |
|---|---|
| Printed box, cover and front lid · force sensors, 5 kg (4x) and 2 kg (4x) · 220 kΩ resistors (8x) · ZH plugs · reed switch · 3 × 1 mm magnet · 30 AWG wire · 6 mm braided sleeve · heat-shrink · screws, M2 × 4 (5x) and M2 × 10 (2x) | Soldering iron · multimeter · PH0 screwdriver · tweezers · computer with a micro-USB data cable |

### Step 66: Wire the eight sensors

> [!WARNING]
> Label the sensors first: 5 kg for the bands, 2 kg for the fingertips. Never swap them, or the glove would release by itself. Never cut, crease or heat a sensor's flat tail. Solder only to the two metal contacts at its end.

1. Solder a 220 kΩ resistor across the two contacts of each sensor, then two short 30 AWG wires.
2. On the back of the hand, join the four 3.3 V wires of the little and ring fingers into one, under 2 mm heat-shrink. Do the same for the middle and index fingers.
3. Run ten wires, about 60 cm long, side by side as a flat ribbon to two 5-pin ZH plugs.

Pin order, left to right, seen from the side where the wires enter:

| Plug | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Little and ring | Little band | Little tip | 3.3 V | Ring band | Ring tip |
| Middle and index | Middle tip | Middle band | 3.3 V | Index tip | Index band |

The sensors go onto the glove later. Bench 1 tests them loose.

### Step 67: Wire the lever switch

This small glass switch turns the whole glove off when the red lever is lifted. A magnet in the lever holds it closed while the lever is down.

1. Cut the switch's two leads to 3 mm.
2. Solder a 20 cm piece of 30 AWG wire to each, under 3 seconds. Hold the lead with pliers between the iron and the glass.
3. Cover both joints with thin heat-shrink.
4. Check it with the multimeter. It must beep while the magnet lies over one end of the glass, and stop when the magnet is taken away.

> [!NOTE]
> Never bend a lead right at the glass, because the glass cracks. The switch does not close with the magnet over its middle.

### Step 68: Put the board in the box

Use a PH0 screwdriver.

1. Slide the board under the two lips at the thumb side and lay it down.
2. Fix it with two M2 × 4 pan head screws. Stop when snug.
3. Stick the box half of the XT30 on the bare strip, behind the middle of the two white lines, with thin double-sided tape. Its wires face the rear screw.

### Step 69: Fit the lid board

Screw the lid board into the lid with three M2 × 4 screws (PH0), with the switch knob in its slot. The switch must slide freely.

This switch is the glove's only manual control. The firmware detects when to grip and when to release.

### Step 70: Try the battery cover's catch

Do this before any battery goes in.

1. Hold the front lid in place and fit the empty cover. Tuck the front tongues under the lid's rear edge and press the rear until the catch snaps.
2. Lift it off with a fingernail.
3. Repeat ten times.

The catch is strong only if the body was printed front end down. If it cracks or turns white, or the cover drops off when shaken, print the body or cover again.

### Step 71: Put the plugs on the pack's wires

Do this with no battery in. Cut the wires first, so that every joint ends up inside the box, where nothing bends it.

| Wires | Cut to | New plug's leads |
|---|---|---|
| Motor pairs | 45 mm past the pack's rear wall, with the ribbon in place | 15 mm |
| Lever switch pair | 45 mm past the pack's rear wall | No plug |

1. Slide the 6 mm braided sleeve over all the wires before any plug goes on.
2. Solder each joint with 5 mm of overlap and cover it with heat-shrink.
3. Join one lever switch wire to the G lead of the LID plug and the other to the lid board's G hole. Either way around works.
4. Check each plug against its wires with the multimeter.

Pin order, left to right, seen from the side where the wires enter:

| Plug | Type | Pin order |
|---|---|---|
| Motors 1 to 4 | ZH, 2-pin | Red on the left |

> [!WARNING]
> Label the motor plugs: 1 is index, 2 is middle, 3 is ring, 4 is little. All four plugs are identical, so a swapped pair would pull the wrong finger.

### Step 72: Lay the leads and mate the plugs

1. Lay the flat sensor ribbon in its notch in the front wall and the pack cable in its own.
2. Label the two sensor plugs, which are also identical: little + ring, and middle + index. Match them to the names on the board.
3. Plug in the two sensor plugs and the lid's lead at LID. There is only about 5 mm in front of the plugs, so use tweezers.
4. **Leave the four motor plugs unplugged.**

The pack's wires stand against the front wall as one flat band, run toward the thumb and fold back once to their plugs. The fold holds the spare length and the solder joints. No wire passes over the board.

### Step 73: Put the battery in

1. Switch off.
2. Lay the ribbon under the battery's place, with its tail up behind the rear end. Slide the battery in, label down, with its wires toward the hand.
3. Route both cables around the front of the battery. The thin wires go straight up to the white socket. The thick pair runs beside that socket to the yellow plug behind it.
4. Plug in **only the white balance plug**. Measure the VSW and 5V test pads against GND. Both must read nothing. If they do not, unplug the battery and have the wiring checked.
5. Plug in the XT30. Press the thick leads down beside the battery and lay the foam strip on top.

To unplug, draw the front half of the yellow plug toward the hand. To remove the battery, pull the ribbon, never the wires. Nothing sharp may touch the battery.

### Step 74: Put the front lid on

1. Fold the lid's lead flat once under the lid.
2. Check that no wire lies across the seam.
3. Fit two M2 × 10 screws from underneath (PH0), only just snug.

### Step 75: First power-up, motors unplugged

All four motor plugs stay unplugged. Leave the battery cover off to reach the USB port.

1. Hold BOOTSEL while plugging in USB. Copy MicroPython for the Pico 2, from [micropython.org](https://micropython.org), onto the drive that appears.
2. With Thonny, save these files to the Pico: `config.py`, `settings_check.py`, `sensing.py`, `motors.py`, `calibrate.py`, `controller.py`, `hardware_pico.py`, and `main.py` last. The pins in `config.py` already match the board.
3. Leave `GRIP_ENABLED = False`.
4. Reset the Pico. The console should say OFF.
5. Switch on with the battery. Switch off immediately if anything gets warm or smells.

See the [firmware README](../firmware/README.md) for details.

### Step 76: Learn what the alarms mean

| Sound | Meaning | Action |
|---|---|---|
| Long tones with almost no gap | The glove tried to release, but a band still feels tight | Set the object down or flip the red lever |
| Two short beeps every second | Fault | Open your hand, then switch off and on (unplug USB too), or type `status` for its name |
| Half a second on, half off | Held for 3 minutes | Squeeze quickly twice, or the glove releases in 20 s |
| One long tone, a few seconds after a release. It repeats if your hand had opened | A band still feels a push | If your hand is open, flip the red lever |
| One short beep | Ready | The next press of two fingers grips |
| One chirp every 2 s | Low battery | Set the object down and charge |

> [!CAUTION]
> A sudden power loss makes no sound, and the gears can keep the tendons tight. Flip the red lever. The glove has no buttons, so this lever is the only way out if the power or the firmware fails.

## Closing Up the Motor Pack

| Parts | Tools |
|---|---|
| Release plate · pack lid · red lever · 2 mm craft foam · flexible glue · screws, M2 × 4 (2x) and M2 × 10 (1x) | Multimeter · known weights · fine sandpaper · PH0 screwdriver |

### Step 77: Bench 1: check the readings

1. In `status`, compare the voltages with a multimeter and set `BATTERY_DIVIDER` and `MOTOR_SUPPLY_DIVIDER`.
2. In `sensors`, press each sensor in turn. Unplug one and short one.
3. Set `PALM_GAIN` and `TIP_GAIN` using known weights.

**Pass:** `status` matches the multimeter, and after 5 minutes the slowest trip is under 40 ms. Pressing each sensor changes the right finger, and an unplugged or shorted sensor is detected.

### Step 78: Bench 1: check the motor plugs

- [ ] GP10 and all motor plugs read 0 V, including while the Pico restarts.
- [ ] `bench 1`, then `low`, gives about 2 s of voltage at plug 1 only. Repeat for 2 to 4.
- [ ] `low`, then `freeze`: the voltage stops within about a quarter second. The Pico comes back in FAULT and stays there.
- [ ] With the USB cable plugged in, take the magnet away from the lever switch. `status` shows that the motor supply is gone, and `bench 1` is refused.

Continue only if every check passes.

### Step 79: Lay the release plate over the sleds

1. Lower the plate so its slots drop over the tabs of the four release levers. Its tongue sticks out at the thumb side.
2. Turn it toward the thumb by hand. All four levers must turn together, and their loops must pull them back when you let go.

### Step 80: Glue the lever switch into the lid

1. Lay the glass in the front end of the groove inside the lid's thumb-side wall, 30 mm behind the lid's front edge. Hold it with dots of flexible glue.
2. Press the two wires into the groove behind it with more dots, side by side to the rear end.
3. Check that nothing stands out of the groove. A sled slides past it.
4. Let the glue cure. Hold the magnet against the outside of the lid and check with the multimeter that the switch still works.

### Step 81: Prepare the red lever

The red lever is the glove's only emergency release. It flips up like a bike's quick release.

1. Clear any strings from its fork.
2. Round the front end smooth with fine sandpaper, because that end turns against the lid.
3. Glue the magnet into the round pocket underneath, level with the surface. Either side up works.
4. Test-fit the M2 × 10 screw in its hole once, then take it out again.

### Step 82: Snap the pack lid on

1. Lead the lever switch's two wires over the base's edge into the wire bay.
2. Glue the end of the braided sleeve into the opening with flexible glue. This takes any tug on the cable, so no cable tie goes inside.
3. Lower the lid. The plate's tongue comes out through the open notch on the thumb side. Press until both front ribs click.
4. Start the two M2 × 4 screws at the rear. Tighten them only after the bench tests.

### Step 83: Fit the red lever

The plate's tongue now sticks out on the lid's thumb side, over the base's small tower.

1. Lay the lever flat on the lid, with its fork around the tongue and its long end toward the elbow.
2. Turn the M2 × 10 screw in from below, through the tongue's slotted eye. The lever must still turn freely.
3. Flip the lever up. It must go past the middle and stay up by itself, and the plate must turn all the way.
4. Check the lever switch with the multimeter across its two wires. It must beep with the lever down. Raise the lever slowly: the beep must stop well before the release levers let go of their pins.
5. Fit a dot of hook-and-loop under the long end to keep it down. A fingertip must still fit under that end.

### Step 84: Lay the sensor ribbon under the pack

1. Lay the ten wires flat, side by side and never crossed, in the slot of the 1 mm foam layer. Hold them with a few dots of flexible glue. The slot comes out at the front edge, beside the tendon housings.
2. Glue the whole 2 mm layer over them, so no wire touches the skin. It stops short of the four strap slots.
3. Keep the waves over the wrist as drawn. They are the spare length for bending it.

Nothing runs along the side of the pack.

### Step 85: Mate the four motor plugs

Do this only after bench 1 passes.

1. Switch off and remove the front lid's two screws.
2. Plug in motor 1, and the others as you test them.
3. Close the lid again.

### Step 86: Learn to reset the red lever

Lifting the lever switches the whole glove off and lets the tendons go slack. To set it again:

1. Close your hand about as far as it was. Draw each housing forward until it stops, so its ferrule is back ahead of its pin.
2. Fold the lever down. The release levers must spring shut, and the glove switches itself on again.
3. If a tendon is still wound in, squeeze once and open your hand. The motors let it out.
4. Push each housing back. None may slide in.

Practice this with no load.

## Bench Tests With Weights

| Parts | Tools |
|---|---|
| Tuning resistors, 1.5 to 10 Ω | Load plate · clamp · luggage scale · weights, 1 kg and 3.8 kg (4x) · soldering iron · dummy arm, such as a towel around a pipe |

### Step 87: Bench 2: turn one motor

1. Clamp the pack down and plug in motor 1, with nothing on its tendon.
2. Type `bench 1`, then `low`. The tendon must wind in. If it runs backward, swap that motor's two numbers in `MOTOR_PINS`.
3. Type `out`. It pays the tendon back out.
4. Measure the winding with `cycle`, as described in the [firmware README](../firmware/README.md#2-one-motor-no-tendon). Each motor winds a little faster or slower than the next. Without this number a tendon gets slowly shorter or longer with every grip.
5. Try `freeze`, and then the red lever, each with the motor turning.

**Pass:** After step 4 the pen mark stays within 3 mm over ten cycles. In step 5 the motor stops at once and stays off both times.

### Step 88: Bench 3: lift 1 kg and let go

Keep `GRIP_ENABLED = False`.

1. Rest the housing's end on the load plate and hang 1 kg on the tendon.
2. Type `low`, then `out`, ten times.
3. Type `low`, switch the main switch off and leave the weight hanging for a minute. The gears must hold it.
4. Flip the red lever ten times: five with the power on and five with it off.

**Pass:** Every try releases.

### Step 89: Tune the motor with the scale

1. Hook the scale to the tendon beyond the load plate, type `full` and read the peak. **The target is 3.6 to 3.8 kg,** with the tendon greased. Expect 2.0 to 3.6 kg at first.
2. Unplug the battery and the Pico.
3. Solder a second resistor on top of the motor's 1.2 Ω one. That is RSA2 for motor 1, RSB2 for motor 2, RSA3 for motor 3 and RSB3 for motor 4.

   | Reading up to | Second resistor |
   |---|---|
   | 1.8 kg | 1.5 Ω |
   | 2.0 kg | 1.8 Ω |
   | 2.2 kg | 2.2 Ω |
   | 2.4 kg | 2.7 Ω |
   | 2.6 kg | 3.3 Ω |
   | 3.0 kg | 5.6 Ω |
   | 3.3 kg | 10 Ω |

4. Put the Pico and battery back and read it again. If the reading is over 3.8 kg, use the next higher value.
5. At the full value, switch the motor off and leave the scale on for 3 minutes. Write down the force that is still held. Quote this held force, not the peak.
6. Find the heaviest load the tendon holds with the power off: type `full`, switch off, and add weight in small steps, ten minutes each. **Your limit is two thirds of the heaviest load that did not slip.**

By estimate, the gearbox keeps a safety factor of 1.6 at 3.8 kg. This uses the limit Pololu gives for its own 380:1 gearbox (2.5 kg·cm). The maker of this one publishes none. If you already have 298:1 motors, stop at 3.3 kg.

### Step 90: Measure the way out without power

1. Turn the main switch off and flip the red lever up.
2. Draw the tendon out with the scale.

What to expect:

- The red lever alone gives about 14 mm of slack. A finger bent around a bar opens by roughly 25 to 35 degrees at its middle joint, and a tight fist stays partly closed.
- Beyond that, the tendon turns the stopped motor backward. By rough estimate this takes 3 to 4 kg.

The red lever therefore loosens the squeeze and releases an object. To open a finger fully with no power, flip the lever first, then cut that finger's white cord at the knot behind its ring. It needs a new knot afterward.

### Step 91: Test the other three fingers

Repeat bench 2, bench 3 and the tuning for motors 2, 3 and 4, one at a time.

**Pass:** The same marks for each.

**Tune motor 4 (little finger) lower: 1.9 to 2.0 kg.** At full pull its ring would press too hard on that small finger. In the simulation this costs about 5 N of the added grip. Its first resistor, RSB3, is 1.8 Ω. Choose the second one from this table:

| Reading up to | Second resistor |
|---|---|
| 1.0 kg | 2.7 Ω |
| 1.1 kg | 3.3 Ω |
| 1.3 kg | 5.6 Ω |
| 1.6 kg | 10 Ω |
| More | None |

### Step 92: Flip the red lever with all four loaded

1. Hang 3.8 kg on each of the four tendons. Lift the red lever by its long end with the scale. **Pass:** all four release, under 1.1 kg.
2. Flip the lever twenty times with the tendons loaded. Then open the lid and inspect the tongue, the screw and the fork. A crack or white mark means a new part.
3. If this passes, tighten the lid's two rear screws.
4. With the pack on a taped dummy wrist and hand and the tendons still loaded, flip the lever once with the wrist bent 30 degrees and once with the knuckles bent. **Pass:** it releases every time.

> [!WARNING]
> Never lift the lever with more than 1.6 kg at its end. By estimate that is 8 kg at the plate, where a poor print can break.

### Step 93: Flip the red lever on a dummy arm

1. Strap the pack to an arm-shaped dummy, such as a rolled towel around a pipe, with the straps as tight as on your arm. Nobody holds the lid.
2. With all four tendons loaded, lift the red lever with the scale.
3. Repeat five times.

**Pass:** Everything releases at 0.8 kg or less, the lever stays up by itself, and the pack does not turn or slide.

## Rings and Finger Tendons

| Parts | Tools |
|---|---|
| Rings and bands (4x each) · PTFE tube · 3 mm metal beads (4x) · braided line · force sensors from step 66 · flexible glue · super glue · cloth tape · patches from the second glove | Smooth tapered awl, warmed · 6 mm steel ball on a stick · dowel · luggage scale · weights up to 4 kg · needle and thread |

### Step 94: Line the tunnels with PTFE tube

1. Warm the end of the 1.6 mm PTFE tube and stretch it thin. Thread it through each band crossing and each ring's working tunnel, and pull it in.
2. In the rings, trim the socket end at the bottom of the cone-shaped floor, so the housing's flared end can sit in the cone.
3. Open each mouth with a warm tapered awl. Press the warm end into its printed seat with a smooth 6 mm steel ball, so it curves out evenly with no edge. A tight or sharp flare wears through quickly.
4. Put no tube in the ring's other passage, where the tendon ends. Clear it by pulling a rough cord through a few times. Never use a drill, because the passage is curved. The bare tendon must slide through it freely.

### Step 95: Try a bead and knot in each ring

A 3 mm metal bead and a knot hold the end of each tendon.

1. Drop a bead into the hole at the back of each ring. It must slide in to its seat and not go through. If it sticks, clear the hole with a 3.2 mm drill turned by hand.
2. On a spare piece of braided line, tie a double figure-eight knot. It must be too big for the bead's hole. If it slips through, tie the knot three times over.

### Step 96: Pull-test one ring and one band

Do this before any ring or band is used under load.

**Test the working path**

1. Take the middle and little finger's rings and one band, all lined. Push each onto a dowel wrapped with tape to your finger's size, and clamp the dowel.
2. Pull 5 kg ten times on a spare tendon through the ring's working tunnel and through the band. Pull straight along the finger, then bent down as when the finger closes.
3. For the held end, use a real bead and knot, and hang 4 kg on it for ten seconds.

**Pass:** No slip, tear, white mark or opened layer. By calculation the mouths hold 1.5 to 1.7 times this load in good TPU and 1.2 to 1.3 in a softer one, so this test decides.

**Test the beads in all four rings,** while each ring still fits on a dowel. Hang 4 kg on the held end for ten seconds, three times.

**Pass:** The bead stays on its seat, the knot does not slip and the hole's edge is not torn.

**Practice the way out.** With 2.7 kg hanging, cut one spare cord right behind its knot. It must run out through the ring at once.

### Step 97: Slide a ring onto each finger

Battery out, glove on. Place each ring with its socket on the back, two thirds of the way from the knuckle to the middle joint. It should be snug, and the finger must stay pink.

### Step 98: Slide a band onto each middle segment

1. Slide each band on with its mouths low on both sides and the tendon crossing over the back.
2. With the glove on, mark each band's place.
3. Take the glove off, push a strip of card into the finger and glue the band on with flexible glue.
4. Glue the rings the same way.

Never glue with a finger inside.

### Step 99: Glue the housings into the rings

Do not cut anything now. The lengths were cut before the tendons went in.

1. Lead each housing through the guide, with index nearest the thumb.
2. Feed the free end of its tendon down the ring's tunnel.
3. Seat the flared end in the socket's cone with a drop of flexible glue, and none in the bore. Glue with the glove off your hand, on card.
4. Put the glove on with the pack strapped and nothing powered. Close your hand as far as the rings let you, with your wrist bent each way. No housing may stop you or drag a ring. If one does, it was cut too short, so make a new one as in [step 37](#step-37-cut-and-flare-the-four-housings).

### Step 100: Thread each finger's tendon

1. Lead the tendon from the ring's tunnel, over the back through the band, and into the ring's other side.
2. Bring the end out through the small hole on the back of the ring. On the little finger it comes out at the wrist edge.

The little finger is mirrored.

### Step 101: Tie on the beads

Battery out, motor plugs disconnected.

1. Check that the pen mark on each tendon sits where it leaves the collar, with both turns on. If it does not, turn the motor with the two AA cells at its plug. This is where the motors start from.
2. Put the glove on and strap the pack to your arm, with your wrist straight.
3. Lead each tendon in at the ring's free mouth and out through the hole at the back.
4. **Hold the finger straight.** Pull the tendon until it is just tight and mark it at the hole.
5. Thread a bead on and tie a double figure-eight right behind it, so that the bead ends up 4 mm beyond the mark, toward the free end. Wet the knot before pulling it tight.
6. Pull the tendon back from the mouth until the bead sits on its seat, then tug. Nothing may move.
7. **Check:** With the finger straight, the tendon must be loose by about 4 mm. If it is tight or looser than 8 mm, tie the knot again.
8. Trim the end to 3 mm, touch it with a warm tip and add a drop of super glue to the knot.
9. On the little finger, the knot faces the palm. Cover it with a small piece of cloth tape.

> [!IMPORTANT]
> A tendon that is too short keeps the finger from straightening, because the gears hold it. One that is too long makes the glove close more slowly.

### Step 102: Fit the force sensors

1. Place a 5 kg sensor on the palm side of each band and a 2 kg sensor under each fingertip.
2. Wrap each flat tail once around the finger as drawn, away from the wires, so its solder joints sit off the gripping side.
3. Cover each sensor with a patch cut from the coated palm of the second glove, rubber side out. Sew it along the edges, loose enough that it does not press on the sensor.
4. Sew the wires flat along the drawn path, with the drawn slack at the wrist and knuckles.

**Pass:** With the glove on and the hand open, every fingertip reads under 0.4 N.

## Dummy Hand and Final Check

| Parts | Tools |
|---|---|
| 15 mm dowel · cloth tape · 3 mm foam pad | Bench supply with a 2 A limit · weights up to 3.8 kg · PH0 screwdriver |

### Step 103: Bench 4: grip with a dummy hand

Do this only after the release test, motor test, fit checks, tug test and benches 1 to 3 have all passed.

**Set up**

1. Make four fingers from 15 mm dowel, hinged with cloth tape. Match the length of your finger segments and build each up with tape to your finger's width. Pull the glove over them.
2. Set `GRIP_ENABLED = True` and `FORCE_MAX_N = 4`.
3. Switch on with the fingertips free. The glove beeps once after 2 s. A press with two fingers, on the band or the tip, then makes it grip.
4. Measure `TIP_FROM_LINE` and `PALM_N_PER_VOLT` with the command `measure`, as described in the [firmware README](../firmware/README.md#4-dummy-hand). Release depends on them.

**Test**

| Test | Pass |
|---|---|
| Grip and release 50 times. Open the dummy hand during the pull, just after the motors stop and after a minute | It releases every time |
| Unplug and short each of the eight sensors while it closes, holds and releases | The hand is released within 5 s and the motors stay off |
| Flip the red lever | The motors stop and stay stopped |
| Ease the press to about half for 3 s, 20 times | It holds with less pull. A short release followed by a new grip is also a pass |
| Open the dummy hand while the motors ease off, 20 times, quickly and slowly | It releases every time |
| Hold for 4 minutes | It warns, then releases, and no ring creeps along its finger |

If anything fails, set `GRIP_ENABLED` back to `False`.

### Step 104: Bench 4: check the bands stay put

1. On the dummy hand, mark each band's edge.
2. Hang 3.8 kg (37 N) on a tendon. Hold the dummy finger bent 45 degrees for 60 seconds, then 90 degrees.
3. Repeat for all four fingers.

**Pass:** No band moves 2 mm or more. If one does, glue a strip of shelf liner inside the glove under it.

### Step 105: Bench 4: make it fail on purpose

Still on the dummy hand. For the low-battery tests, use a bench supply with a 2 A limit, plus to the XT30 and minus to the GND test pad.

| Test | Pass |
|---|---|
| **Too heavy:** hang more on the held tendons than you measured | The tendons may creep out, but nothing breaks, and it still releases when the dummy hand opens |
| **Low battery:** slowly from 7.2 to 6.9 V | It chirps, then releases |
| **Low battery:** quickly to 6.4 V | It releases at once |
| **Low battery:** at 5.8 V | The motors stay off |
| **Power off** with all four tendons at full load | One flip of the red lever loosens all four fingers and releases the object, ten times out of ten |
| **Cut** the four spare cords at their knots | Every finger straightens freely |
| **Hand opened** with something still pressing two fingertips | It releases |
| **Small shifts** of the grip | It holds |

The steps are in the [firmware README](../firmware/README.md#4-dummy-hand).

### Step 106: Shut the box and stick on the pad

1. Tighten the two front screws.
2. Tuck in the cover's front tongues and press its rear until the catch snaps.
3. Stick the 3 mm pad underneath, with its two holes over the front screws. It has no slots under the strap loops.

### Step 107: Have it checked before a hand goes in

Ask a qualified person, such as an engineer together with a hand therapist, to inspect the finished glove and your results.

> [!CAUTION]
> Apart from the no-power fittings listed in [step 1](#step-1-read-this-before-you-start), put no hand in until they agree and all of these have passed: the release test, motor test, fit checks, first power-up, all four bench steps, the tug test and the red lever test on the dummy arm. Until then, `GRIP_ENABLED` stays `False` except on the dummy hand.

## Wearing It

| Parts | Tools |
|---|---|
| Finished glove · thin sleeve | Trauma shears · luggage scale · a helper who knows the emergency steps |

### Step 108: Strap both onto your forearm

1. Wear a thin sleeve.
2. Strap the pack on first, with its front edge about 28 mm behind the wrist crease. Strap the box on 4 mm behind it.
3. Pull the straps firm, about 0.8 kg on the scale, so the pack does not turn when the red lever is flipped. If it still turns, glue more grippy shelf liner inside the straps.

Loosen the straps if your fingers tingle or turn pale.

### Step 109: Try it on your own hand

> [!CAUTION]
> Have a helper next to you, with one hand on the red lever and trauma shears within reach.

1. Start with an empty hand, the lowest `FORCE_MAX_N`, and one motor plugged in at a time.
2. First test releasing by opening your hand, and then the red lever.
3. Squeeze lightly, then firmly, then ease off. The help must follow. If a light squeeze feels too strong, lower `HELP_SHARE`.
4. Raise `FORCE_MAX_N` in small steps on later days, never past the firmware's own limit.

Stop if a joint is pushed past where it bends by itself, or if anything hurts.

### Step 110: Put it on

1. Main switch off.
2. Put the glove on first, over a clean, dry hand, with your fingers right to the ends.
3. Lay the pack and box on your forearm and close the straps, front one first.
4. Check that the red lever lies flat with nothing over it, all four beads sit in their holes, and no tendon is tight with your fingers straight.
5. Switch on. Never do this before the glove is on. Keep your hand open until it beeps once, after about 2 s.

| Action | How |
|---|---|
| Grip | Press with two or more fingers and squeeze steadily until the motors stop, about 6 s. Hold your knuckles steady while they pull |
| More or less help | The glove adds about half of your own squeeze. Press harder and it tightens. Ease off a little for a second and it eases off too. If you ease off by more than about half, it lets go for some seconds and grips again only if you still squeeze, so the object may drop. If your squeeze drops while the motors still pull, or gets very light, it also lets go: squeeze again for help |
| Release | Open your hand. The force should be gone in 1 to 2.5 s. Lifting two fingers for 0.8 s also releases, so the object drops |
| Let go for sure | If the glove holds on although your hand is open: squeeze strongly three times within 4 s, and open your hand after each squeeze. If that does not help, take the object away or flip the red lever |
| Wake from sleep | Three quick squeezes. The glove sleeps after 5 minutes without a grip |
| Tendon check | The glove stops after 10 grips. Check the tendon marks, then switch off and on |

Switch off before taking the glove off. Otherwise a sleeve or bag that presses two bands or fingertips could start a pull.

### Step 111: Take it off

1. Let the glove open your hand fully, then switch off.
2. Open the straps, box first.
3. Lift the pack and box together and slide the glove off by its cuff, not by pulling on the tendons or housings.

### Step 112: Get out in an emergency

Follow this order and stop as soon as the hand is free.

1. **Flip the red lever up.** It is designed to loosen all four fingers.
2. **Turn the main switch off.**
3. **Cut the glove's white cord on each finger** with the trauma shears kept with the glove. Cut where it runs bare beside the finger, or at the knot behind its ring. Each finger should then straighten. Try the shears on spare cord beforehand.
4. **Open the straps.** This alone does not ease the squeeze.

If the battery is hot, swollen or smoking, get the box off the arm first.

> [!IMPORTANT]
> Your helper must learn these steps before you put the glove on.

### Step 113: Look after it

**Before each use, and whenever the firmware stops for a tendon check**

- Check the pen marks on the tendons. If one has moved by more than 3 mm, take the glove off and bring it back with [`trim`](../firmware/README.md#serial-commands).
- Flip the red lever up and down.
- Check that all four beads sit in their holes and no knot has slipped.

**Once a month, and after a hard jerk or drop**

Hold the dummy hand's fingers straight so they cannot move. Drive one motor at a time to `full`, as in the tuning step, and hold for 1 minute. **Pass:** nothing slips, no pen mark shows, and there is no crack at a ring, band or bead.

This loads each tendon with the motor's pull only, which is less than the first proof load. Any new or reprinted sled, spool or tendon needs the full proof load on the bench first. Replacing a white cord means cutting out the old one and tying new knots.

**Replacement schedule**

| Part | Interval |
|---|---|
| PTFE liners | Inspect from about 300 grips |
| Motor wires in the pack | 500 grips. Each grip bends them once |
| Four sleds and spools, liners, return cords and bead cords | 1,000 grips or three months, whichever comes first |

None of these lifetimes have been tested.

**Cleaning**

- Wear a thin sleeve and glove, and dry everything after use.
- Clean the straps and rings with a damp cloth and mild soap.
- Wash the glove only with the pack, the rings' tendons and the sensors removed. Otherwise wipe it.
- Keep water away from the pack and box. Let everything dry fully before charging or wearing.
- Replace the glove, straps or foam when they smell, stretch or crack.
