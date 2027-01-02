# Analysis

Calculations and simulations of the glove. All results are estimates until the glove is measured.

| Folder | What it covers | Tool | Run time |
|---|---|---|---|
| [`grip-sim/`](grip-sim/README.md) | Added grip, red lever and firmware on a simulated hand | [MuJoCo](https://mujoco.org/) | Seconds to four minutes |
| [`pack-sim/`](pack-sim/README.md) | Motors, gears and the release inside the motor pack | [MuJoCo](https://mujoco.org/) | About a minute |
| [`part-stress/`](part-stress/README.md) | Stress in the printed parts | [gmsh](https://gmsh.info/), [scikit-fem](https://github.com/kinnala/scikit-fem) | One to three minutes per test |
| [`board-current/`](board-current/README.md) | Motor current in the circuit board's copper | [scikit-fem](https://github.com/kinnala/scikit-fem) | Under a minute |
| [`power-cut/`](power-cut/README.md) | Red lever switching the power off | [ngspice](https://ngspice.sourceforge.io/) | Seconds |
| [`grip-force/`](grip-force/README.md) | Older grip-force calculation, design as of 22 December 2026 | Python | Seconds |

`cad_parts.py` turns the CAD model into meshes for the pictures. It is used by `grip-sim` and `pack-sim`.

## Main Results

| Question | Result |
|---|---|
| Does the glove add 50 N? | Nearly. On a 40 mm handle the firmware adds about 45 N at a firm squeeze, with a greased tendon and steady knuckles. A full steady pull adds 50 N or more on 35 and 40 mm. Thicker handles gain less |
| Does a light squeeze stay light? | Yes. The glove makes squeezes 1.0 to 1.6 times as strong, and the help follows the squeeze |
| Does the red lever loosen the grip? | In the hand, all tendons were slack after at most 11.0 mm of housing slide. In the pack, all four housings came free and could slide 14.5 mm |
| How hard is the lever to lift? | 2.9 to 5.8 N with a fingertip, depending on the friction |
| Do the printed parts hold? | All 14 tests reach a safety factor of 2 in the CAD program and in a second solver with weaker layers. The lowest are 2.16 and 2.03 |
| Does the red lever cut the power? | Motor current is gone after about 20 ms, with no voltage spike |
| Is the board's copper wide enough? | It loses at most 100 mV with all motors pulling |

A friction measurement for the tendon inside its own housing would improve the grip estimates more than anything else. [Step 18](../docs/assembly.md#step-18-make-and-squeeze-the-housings) of the assembly guide describes a simple one.

## Pictures in the Documentation

Every picture in the documentation is the result of one of these simulations. Run the script again after a change to the design.

| Picture in `media/` | Script |
|---|---|
| `glove.png` | `grip-sim/cover.py` |
| `fingers.png`, `sim_hand.png` | `grip-sim/worn.py` |
| `motor_pack.png`, `red_lever.png`, `red_lever_steps.png`, `pack_release.png` | `pack-sim/run_release.py` |
| `circuit_board.png`, `circuit_board_inner.png` | `board-current/board_current.py` |
| `part_stress.png` | `part-stress/picture.py` |
| `adaptive_help.png` | `grip-sim/run_adaptive.py` |
| `power_cut.png` | `power-cut/picture.py` |

```bash
pip install mujoco numpy scipy matplotlib pillow gmsh pyvista scikit-fem pyamg
```
