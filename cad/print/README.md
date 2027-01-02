# Print Files

STL files for every printed part, in millimeters. They match the design as of 2 January 2027.

![Every printed part standing on the simulated print bed](../../media/printed_parts.png)

*The files of this folder in a [drop test](../../analysis/print-bed/README.md) in MuJoCo. Each one comes to rest the way it is printed.*

Each file already lies the right way up, and the strength figures count on that direction of the layers. An STL carries no settings, so enter these in your slicer:

| File | Qty | Material | Layer (mm) | Walls | Infill | Supports |
|---|---|---|---|---|---|---|
| `pack_catch_test.stl`, release test piece | 1 | PETG | 0.12 | 6 | 100% | No |
| `pack_sled.stl` | 4 | PETG | 0.12 | 6 | 100% | No |
| `pack_spool.stl` | 4 | **PC** | 0.12 | 6 | 100% | From the bed, 4 mm brim |
| `pack_catch.stl`, release lever | 4 | **PC** | 0.12 | 6 | 100% | No, 4 mm brim |
| `pack_base.stl` | 1 | PETG | 0.2 | 3 | 25% | From the bed |
| `pack_lid.stl` | 1 | PETG | 0.2 | 3 | 20% | Yes |
| `pack_plate_print.stl`, release plate | 1 | PETG | 0.2 | 3 | 100% | From the bed, under the tongue |
| `pack_red_lever.stl` | 1 | Red PETG | 0.2 | 4 | 100% | No |
| `ctrl_box.stl`, box body | 1 | PETG | 0.2 | 4 | 40% | Yes |
| `ctrl_cover.stl`, battery cover | 1 | PETG | 0.2 | 4 | 40% | Yes |
| `ctrl_lid.stl`, box front lid | 1 | PETG | 0.2 | 4 | 40% | Yes |
| `hand_guide_print.stl`, back-of-hand guide | 1 | TPU 95A | 0.2 | 3 | 100% | No |
| `hand_bore_gauge.stl` | 1 | TPU 95A | 0.12 | 6 | 100% | No |
| `rings_and_bands.zip` | 4 rings, 4 bands | TPU 95A | 0.12 | 6 | 100% | No |

Start with the release test piece, one sled, one spool and one release lever. They are enough for the [release test](../../docs/assembly.md#test-the-release-and-one-motor-first). The order, times and weights are in [Printing](../../docs/printing.md).

## Rings and Bands

Each finger has a ring on its first segment and a band on its middle segment. The file names give the finger and the size it fits, width × thickness in millimeters: `ring_index_19.5x19.7.stl`. Pick the size nearest to your finger, or the larger one if you are between two.

| Finger | Ring, middle size | Narrows by | To the joint | Band, middle size | Narrows by | To the joint |
|---|---|---|---|---|---|---|
| Index | 19.5 × 19.7 | 1.3 | 15.4 | 16.9 × 15.9 | 0.9 | 12.2 |
| Middle | 19.2 × 20.2 | 1.6 | 15.9 | 17.5 × 16.6 | 1.4 | 13.8 |
| Ring | 17.3 × 17.8 | 1.6 | 14.6 | 16.7 × 15.4 | 1.3 | 13.3 |
| Little | 16.3 × 14.8 | 1.4 | 9.0 | 14.4 × 13.7 | 0.6 | 10.2 |

- **Sizes:** from 2 mm smaller to 2 mm larger, in steps of 1 mm. The rings of the ring and little finger start at 1 mm smaller.
- **Narrows by:** how much the finger gets thinner over the width of the part.
- **To the joint:** from the middle of the part to the crease of the middle joint, the same in every size.

To check the fit, bend each finger fully before you connect a tendon. Ring and band stay apart, and the finger stays pink.

All sizes were checked on the jointed hand model, each time with the same size change on all four fingers:

| Size | Least gap, ring to band of a bent finger | Least gap, rings of neighboring fingers |
|---|---|---|
| 2 mm smaller | 1.3 mm | 1.4 mm |
| 1 mm smaller | 1.3 mm | 1.4 mm |
| Middle | 1.2 mm | 0.3 mm |
| 1 mm larger | 1.1 mm | They touch |
| 2 mm larger | 1.0 mm | They touch |

The model's knuckles stay as far apart as on a medium hand, so thick fingers on a narrow hand are the critical case. If two rings push on each other with the fingers side by side, use the next smaller size and thinner foam for one of them, as in [step 36](../../docs/assembly.md).

## How They Were Made

The files are exported from [`cad/source`](../source/). The guide, rings and bands have fewer triangles than the CAD export and differ from it by less than 0.02 mm. Every file is a closed solid in one piece, and PrusaSlicer 2.9.8 slices all parts. They have not been printed yet.
