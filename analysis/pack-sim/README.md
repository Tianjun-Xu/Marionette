# Motor Pack Simulation

Physics simulation of the motor pack in [MuJoCo](https://mujoco.org/): four motors pull, the gears hold, and the red lever lets go. The shapes come from the CAD model.

![Motor pack before and after the red lever is flipped](../../media/red_lever.png)

*MuJoCo, full pull on all four tendons. The lid and the release plate are left out.*

Friction, springs and the force the gears hold are estimates, listed under [Model](#model). The release test in [steps 19 to 22](../../docs/assembly.md#step-19-put-the-release-test-together) measures the real parts.

## Quick Start

```bash
pip install mujoco numpy matplotlib gmsh pyvista
cd analysis/pack-sim
python run_release.py     # the numbers and the plot, about a minute
python pictures.py        # the pictures and the film, about seven minutes
```

The first run also converts the CAD model, which takes two to five minutes.

## Files

| File | What it does |
|---|---|
| `pack.py` | The model: shapes, joints, springs, motors and the assumed values |
| `run_release.py` | Runs the pull, the hold and the release, and plots them |
| `pictures.py` | Pictures and a film of the same run |

## Results

![Pull in the tendons over time and over the lever's angle](../../media/pack_release.png)

| | Index, middle, ring | Little |
|---|---|---|
| Pull after 4.5 s | 36.5 N | 19.4 N |
| Held by the gears, motors off | 36.3 N | 19.4 N |
| Red lever at the release | 48 to 50° | 52° |
| Release pin at the release | 21 to 22° | 23° |
| Sled runs forward | 12 mm | 11 mm |
| Left to run | 3 mm | 4 mm |

- **All four tendons go slack.** About 1 N stays, from the silicone return cords.
- **The lever is easy to lift.** A fingertip at its end needs at most 2.9 N (0.3 kg). The pass mark in step 92 is 1.1 kg.
- **The lever stays up by itself,** because its front end has turned past the middle.

How much the result depends on the assumptions:

| Change | Lever at the release | Fingertip force |
|---|---|---|
| As above | 48 to 52° | 2.9 N |
| Rougher pins and lid, stiffer elastic loops | 47 to 53° | 5.8 N |
| Time step twice as long | 34 to 50° | 2.8 N |

The coarser time step lets the loaded pins creep a little, so the finer one is used.

## Model

| Part | How it is modeled |
|---|---|
| Release pin and ferrule | Real contact between the filed 2.5 mm pin and the 4 mm flange, friction 0.2 |
| Motor | Torque falls with speed, from the tuned pull at standstill to 36 rpm without load |
| Gears of a stopped motor | Friction that holds up to 36 N, by rough estimate |
| Tendon | A spring that goes slack after 11 mm, the worst grip in the [grip simulation](../grip-sim/README.md#red-lever) |
| Housing | A spring, 40 N/mm |
| Red lever | Its front end rolls on the lid and pulls the screw out, up to 6.9 mm |
| Release plate | Pushes the release levers one way only, after the play in its slots |

Not covered: bending and breaking of parts, the friction of the cross pin, dirt, wear and a lid that gives way.
