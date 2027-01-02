# Board Current Simulation

Current and voltage drop in the circuit board's copper while all four motors pull, solved with finite elements in [scikit-fem](https://github.com/kinnala/scikit-fem). It reads the finished Gerber and drill files of [rev 3.1](../../pcb/rev3/README.md), so it checks the copper that would be made.

![Current in the outer layers of the board](../../media/circuit_board.png)

*scikit-fem, 0.275 A in each motor. Blue-grey copper carries no motor current.*

## Quick Start

```bash
pip install scikit-fem pyamg scipy numpy matplotlib pillow
cd analysis/board-current
python board_current.py     # about three minutes
python picture.py           # draws the last result again
```

## Results

| Part of the path | Voltage drop |
|---|---|
| Battery plug to main fuse and Q1 | 2 mV |
| Q1 to the CUT-OFF wire | 18 mV |
| CUT-OFF wire to the motor drivers | 27 mV |
| Drivers to a motor plug and back, motor 1 (the longest) | 33 mV |
| Ground | 2 mV |
| Protection board back to the battery plug | 17 mV |
| **Battery to motor 1 and back** | **100 mV** |

- **The copper loses little.** 100 mV, the most of the four motors, is about 1.4% of a 7.4 V battery.
- **It stays cool.** All the copper together turns 94 mW into heat.
- **The busiest copper** is the battery's minus track, at about 30 A/mm².

![Current in the two inner layers](../../media/circuit_board_inner.png)

## Model

| Item | Value |
|---|---|
| Mesh | 1.05 million square elements, 0.08 mm a side, on four layers |
| Copper | 35 µm outside, 17.5 µm inside, at 20 °C |
| Plated holes | 20 µm wall. They join the layers |
| Motor current | 0.275 A each, 1.1 A together, as in the [power cut-off simulation](../power-cut/README.md) |
| Pico and sensors | 0.06 A |

**Check:** the power that goes in at the pads (94.0 mW) matches the heat in the copper (93.9 mW).

Not covered: the parts themselves, solder joints, plugs, wires, heating of the copper and short current peaks.
