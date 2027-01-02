# Analysis

The simulations behind the numbers and pictures in this repository. They read the shapes, circuit and firmware straight from the design files, so they follow every change.

![Film of the simulated hand closing on a handle](../media/grip.webp)

| Folder | What it covers | Tool | Run time |
|---|---|---|---|
| [`grip-sim/`](grip-sim/README.md) | Added grip, red lever and firmware on a simulated hand | [MuJoCo](https://mujoco.org/) | Seconds to four minutes |
| [`pack-sim/`](pack-sim/README.md) | Motors, gears and the release inside the motor pack | [MuJoCo](https://mujoco.org/) | About a minute |
| [`part-stress/`](part-stress/README.md) | Stress in the printed parts | [gmsh](https://gmsh.info/), [scikit-fem](https://github.com/kinnala/scikit-fem) | One to three minutes per test |
| [`board-current/`](board-current/README.md) | Motor current in the circuit board's copper | [scikit-fem](https://github.com/kinnala/scikit-fem) | About three minutes |
| [`print-bed/`](print-bed/README.md) | Whether every print file stands on the bed the way it is printed | [MuJoCo](https://mujoco.org/) | About a minute |
| [`power-cut/`](power-cut/README.md) | Red lever switching the power off | [ngspice](https://ngspice.sourceforge.io/) | Seconds |
| [`grip-force/`](grip-force/README.md) | Older grip-force calculation, design as of 22 December 2026 | Python | Seconds |

Two files are shared: `cad_parts.py` turns the CAD model into meshes, and `studio.py` gives all figures the same font, colors, light and layout.

## Main Results

| Question | Result |
|---|---|
| Does the glove add 50 N? | Nearly. On a 40 mm handle the firmware adds about 45 N at a firm squeeze, with a greased tendon and steady knuckles. A full steady pull adds 50 N or more on 35 and 40 mm. Thicker handles gain less |
| Does a light squeeze stay light? | Yes. The glove makes squeezes 1.0 to 1.6 times as strong, and the help follows the squeeze |
| Does the red lever loosen the grip? | In the hand, all tendons were slack after at most 11.0 mm of housing slide. In the pack, all four housings came free and could slide 14.5 mm |
| How hard is the lever to lift? | 2.9 to 5.8 N with a fingertip, depending on the friction |
| Do the printed parts hold? | All 14 tests reach a safety factor of 2 in the CAD program and in a second solver with weaker layers. The lowest are 2.16 and 2.03 |
| Does the red lever cut the power? | Motor current is gone after about 20 ms, with no voltage spike |
| Do the print files stand on the bed? | All 28 parts come to rest within 0.05° of the way they are printed |
| Is the board's copper wide enough? | It loses at most 100 mV with all motors pulling |

These are simulated results. The one measurement that would improve them most is the friction of a tendon inside its own housing, and [step 18](../docs/assembly.md#step-18-make-and-squeeze-the-housings) of the assembly guide describes a simple way to take it.

## Pictures

Every picture in the documentation is the result of one of these simulations. Run the script again after a change to the design.

| Picture in `media/` | Script |
|---|---|
| `glove.png`, `overview.png`, `fingers.png`, `sim_hand.png`, `grip.webp` | `grip-sim/pictures.py` |
| `motor_pack.png`, `red_lever.png`, `release.webp` | `pack-sim/pictures.py` |
| `printed_parts.png` | `print-bed/drop_test.py` |
| `session.png` | `grip-sim/run_session.py` |
| `adaptive_help.png` | `grip-sim/run_adaptive.py` |
| `pack_release.png` | `pack-sim/run_release.py` |
| `part_stress.png` | `part-stress/picture.py` |
| `circuit_board.png`, `circuit_board_inner.png` | `board-current/board_current.py` |
| `power_cut.png` | `power-cut/picture.py` |

Colors mean the same in every figure:

| Color | Meaning |
|---|---|
| Light grey over yellow to red | How much: pull in a tendon, stress in a part, current in the copper |
| Grey | The wearer's own squeeze, and results without the glove |
| Amber | The glove |
| Green arrows | Forces |
| Blue, orange, mint, lilac | Index, middle, ring and little finger |

```bash
pip install mujoco numpy scipy matplotlib pillow gmsh pyvista scikit-fem pyamg
```
