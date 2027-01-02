# Print Bed Drop Test

Checks in [MuJoCo](https://mujoco.org/) that every file in [`cad/print/`](../../cad/print/README.md) stands on the print bed the way it is printed. Each part falls 3 mm onto the bed as a free body with the weight of its plastic. Then the bed is tilted slowly in four directions.

![Every printed part standing on the simulated print bed](../../media/printed_parts.png)

*MuJoCo, 2 s after the fall.*

## Usage

```bash
pip install mujoco numpy matplotlib pillow
cd analysis/print-bed
python drop_test.py     # about a minute
```

## Results

All 28 parts come to rest within 0.05° of the way they are printed. These tip over first when the bed is tilted:

| Part | Tips over at | By hand |
|---|---|---|
| Battery cover | 6° | 6° |
| Pack lid | 7° | 5° |
| Pack base | 8° | 6° |
| Box body | 8° | 6° |
| Release plate | 10° | 8° |
| Front lid | 12° | 13° |
| Guide | 12° | 11° |
| All others | Over 20° | 23° or more |

- **By hand** is the angle at which the weight passes the edge of the standing face.
- **The simulation reads up to 2° high,** because the bed keeps tilting while the part falls.

## Model

| Item | Value |
|---|---|
| Density | PETG 1270, polycarbonate 1200, TPU 1210 kg/m³, solid |
| Contact | The outer hull of each part on a flat bed. Parts do not touch each other |
| Tilt | 10° per second, up to 20°, with enough friction that nothing slides |

Not covered: supports, brims, adhesion, and the push of the nozzle on a part that is only half printed.
