# Part Stress Check

Second opinion on all fourteen strength tests in `cad/source/test_*.test.txt`, and on three loads that are not among them. It uses the same loads and clamps with a different mesher ([gmsh](https://gmsh.info/)) and solver ([scikit-fem](https://github.com/kinnala/scikit-fem)).

![Stress in the spool, the sled, the red lever and a strap slot](../../media/part_stress.png)

*Four of the seventeen cases. Green arrows are the loads, and the bending is drawn 10 times larger.*

Every load reaches the target of 2 with the layer strengths listed under [Accuracy](#accuracy). The proof load in [step 49](../../docs/assembly.md#step-49-one-finger-proof-load-the-tendon) of the assembly guide checks the real print.

## Usage

```bash
pip install gmsh scikit-fem pyamg scipy numpy
python stress.py --beam                 # compares the solver with beam theory, seconds
python stress.py spool_spread catch     # single tests, one to three minutes each
python stress.py                        # all seventeen, about 25 minutes
python picture.py                       # the picture above, needs pyvista and matplotlib
```

The loads and clamps come from `cad/source/test_*.test.txt` and the three `test_*.json` files here, and the shapes from the STEP files in this folder.

## Results

| Test | Factor here | Factor in the CAD test |
|---|---|---|
| Red lever's tongue | 2.03 | 4.08 |
| Lid, under the red lever | 2.03 | 2.48 |
| Front strap slot, 50 N tug | 2.04 | 2.16 |
| Hole of the spool's front pin | 2.04 | 2.85 |
| Box strap slot, 50 N tug | 2.06 | 2.13 |
| Tower under the red lever | 2.10 | 2.30 |
| Rear strap slot, 50 N tug | 2.16 | 2.29 |
| Spool's drum, held for 10 minutes | 2.24 | 2.40 |
| Red lever | 2.22 | 3.19 |
| Spool's drum, tendon at one point | 2.41 | 2.83 |
| Sled's front, where the release pin sits | 2.53 | 2.55 |
| Release lever | 2.59 | 2.98 |
| Spool's drum, tendon turns side by side | 2.70 | 4.15 |
| Battery cover's catch, 23 N knock | 2.84 | 4.99 |
| Spool's drum, motor pulling | 3.20 | 2.76 |
| Sled's cross pin holes, held for an hour | 3.23 | 3.67 |
| Sled's cross pin holes, motor pulling | 5.21 | 4.93 |

- **Spool.** Every drum is loaded with 47 N, the most the motor pulls with. Where the tendon leaves the pack it is 37 N. The spools and release levers are calculated for polycarbonate.
- **Red lever, tongue, lid and tower.** These tests use 13 N on the lever's end, 60 N on the tongue and 24 N on the lid and the tower. The [pack simulation](../pack-sim/README.md) needs only 2.9 to 5.8 N and 12 to 20 N, so in normal use the margin is two to four times larger.
- **Strap slots.** A 50 N tug is far more than the 0.8 kg the straps are pulled to.
- **Tower.** The CAD program also reports a buckling factor of 0.6 for it, which is why it is not among the design's tests. A separate buckling calculation with scikit-fem gives 33, so that figure is taken as a false alarm.

## Accuracy

- **Solver.** A bar with a known answer bends 1.3% less than beam theory, and its stress matches.
- **Layer bonding decides the factor.** This check assumes 22 MPa across the layers and 40 MPa along them for PETG, and 29 and 53 MPa for polycarbonate. The polycarbonate figures are the lowest of three data sheets: [PolyMax PC](https://polymaker.com/wp-content/uploads/lana-downloads/PolyMax_PC_TDS_EN_V5.4.pdf) (53 and 41 MPa), [PolyLite PC](https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/polycarbonate/polylite-tm-pc) (69 and 53 MPa) and Raise3D Premium PC (60 and 29 MPa).
- **Published values vary.** [Ultimaker's PETG data sheet](https://um-support-files.ultimaker.com/materials/2.85mm/tds/PETG/Ultimaker-PETG-TDS-v1.00.pdf) gives 19 ± 6 MPa for upright samples in tension and 50 MPa in bending. At 19 MPa across the layers, the lowest PETG factors here would drop by about a seventh.
- **Loads at one point.** Such a load is spread over a patch of 0.76 mm radius, and the stress within 1.5 mm of its middle is left out. The stress there depends on how the load is drawn: with patches of 0.55 to 1 mm it gave different factors close to the load, but the same from 1.2 mm on. What the tendon does right under itself is not covered, so look for a groove after the proof load.
- **Pins in holes.** A pin presses only on the side it is pushed to, and if the load acts outside the hole it bends, so it presses mostly on the hole's mouth.
- **Mesh size.** For the spool a finer mesh changed the stress by less than 1%. For the sled's catch the factor moved by about 10% with the mesh.
