# Printing the Parts

![Every printed part standing on the simulated print bed](../media/printed_parts.png)

*[Drop test](../analysis/print-bed/README.md) in MuJoCo, with every print file at rest on the bed.*

The print files are in [`cad/print/`](../cad/print/README.md). They match the design as of 2 January 2027, and each one already lies the right way up.

Keep that orientation in the slicer, because the strength figures depend on it.

## Before You Print

| Setting | Value |
|---|---|
| Nozzle | 0.4 mm |
| Materials | PETG for the pack and box, polycarbonate (PC) for the spools and release levers, TPU 95A for everything on the hand |
| Print times and weights | PrusaSlicer 2.9.8 estimates for these files, supports included. Outer walls at 40 mm/s for PETG and PC, 20 mm/s for TPU |

- **Measure bought parts first.** Buy and measure the battery and electronics modules before printing the parts they sit in. Sellers do not always agree on sizes.
- **Measure your fingers** before printing the rings and bands. There are up to five sizes for each finger, see [step 24](assembly.md#step-24-measure-each-finger-for-its-ring-and-band).
- **Print the spools and release levers in PC.** It needs a nozzle of 260 to 280 °C, a bed of about 100 to 110 °C and dry filament. All eight weigh about 4 g together, so a print service or a school workshop is a good option. A PETG spool only reaches a safety factor of about 1.7.

## Step 1: Print the Test Parts

0.12 mm layers, 6 walls, 100% infill. PC for the spool and the release lever, PETG for the rest. About three and a half hours in total.

- Release test piece, `pack_catch_test.stl` (1x)
- Spool, `pack_spool.stl` (1x)
- Release lever, `pack_catch.stl` (1x)
- Sled, `pack_sled.stl` (1x)

The spool, lever and sled are the first set for the glove itself. Use them for the release test and the motor test before printing the rest. See [steps 13 to 23](assembly.md#test-the-release-and-one-motor-first) of the assembly guide.

## Step 2: Print the Pack Base

Print the base before the other pack parts and hold it on your forearm. If it rocks or pinches, reshape it before printing anything else.

## Step 3: Print the Remaining Parts

**Motor pack**

| Part | File | Qty | Material | Layer (mm) | Walls | Infill | Supports | Time each | Weight |
|---|---|---|---|---|---|---|---|---|---|
| Pack base | `pack_base` | 1 | PETG | 0.2 | 3 | 25% | From the bed | 5 h 32 min | 43 g |
| Pack lid | `pack_lid` | 1 | PETG | 0.2 | 3 | 20% | Yes | 3 h 48 min | 28 g |
| Sled | `pack_sled` | 3 more | PETG | 0.12 | 6 | 100% | No | 1 h 15 min | 5.5 g |
| Spool | `pack_spool` | 3 more | **PC** | 0.12 | 6 | 100% | From the bed, 4 mm brim | 17 min | 0.9 g |
| Release lever | `pack_catch` | 3 more | **PC** | 0.12 | 6 | 100% | No, 4 mm brim | 5 min | 0.3 g |
| Release plate | `pack_plate_print` | 1 | PETG | 0.2 | 3 | 100% | From the bed, under the tongue | 1 h 33 min | 11 g |
| Red lever | `pack_red_lever` | 1 | Red PETG | 0.2 | 4 | 100% | No | 15 min | 2.5 g |

**Electronics box**

| Part | File | Qty | Material | Layer (mm) | Walls | Infill | Supports | Time each | Weight |
|---|---|---|---|---|---|---|---|---|---|
| Box body | `ctrl_box` | 1 | PETG | 0.2 | 4 | 40% | Yes | 4 h 02 min | 33 g |
| Battery cover | `ctrl_cover` | 1 | PETG | 0.2 | 4 | 40% | Yes | 1 h 19 min | 12 g |
| Box front lid | `ctrl_lid` | 1 | PETG | 0.2 | 4 | 40% | Yes | 1 h | 8 g |

**Hand**

| Part | File | Qty | Material | Layer (mm) | Walls | Infill | Supports | Time each | Weight |
|---|---|---|---|---|---|---|---|---|---|
| Back-of-hand guide | `hand_guide_print` | 1 | TPU 95A | 0.2 | 3 | 100% | No | 2 h 54 min | 11 g |
| Bore gauge | `hand_bore_gauge` | 1 | TPU 95A | 0.12 | 6 | 100% | No | 1 h 25 min | 5.4 g |
| Finger ring | `ring_…` in `rings_and_bands.zip` | 4 | TPU 95A | 0.12 | 6 | 100% | No | 55 min to 1 h 27 min | 2.3 to 3.8 g |
| Finger band | `band_…` in `rings_and_bands.zip` | 4 | TPU 95A | 0.12 | 6 | 100% | No | 38 to 54 min | 1.7 to 2.3 g |

One full set takes about 167 g of PETG, 5 g of PC and 37 g of TPU, with the test pieces and without failed prints.

Print orientations are in [steps 26 to 30](assembly.md#measure-and-print) of the assembly guide. All print files and source files are listed in [`printed-parts.csv`](../bom/printed-parts.csv).

## Tips

- **Mind the tall parts.** In a [drop test](../analysis/print-bed/README.md) in MuJoCo every part lands and stays within 0.05° of the way it is printed. The tall, thin parts tip first when the bed is tilted: the battery cover at 6°, the pack lid at 7°, the pack base and the box body at 8°. Give these good bed adhesion.
- **Print matching parts as a pair.** Use the same printer and filament for the pack base and lid, and for the box body and battery cover.
- **Use the `_print` versions** of the release plate and the back-of-hand guide. They include a foot that is removed after printing.
- **Print the rings and bands last,** with dry TPU. Bend one hard. If the layers peel, print it again.
