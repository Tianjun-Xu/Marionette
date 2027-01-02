# Power Cut-Off Simulation

Circuit simulation of the red lever switching the glove off while all four motors pull, in [ngspice](https://ngspice.sourceforge.io/).

It covers board rev 3.1: battery, Q1, D3, the capacitors and the motors. The motor current, 1.0 to 1.1 A for all four, is at least as much as the tuned 380:1 motors draw.

![Motor current, motor supply and Q1's gate while the red lever is up](../../media/power_cut.png)

*ngspice, full battery. The red lever goes up at 50 ms and down again at 300 ms.*

## Usage

```bash
ngspice_con -b power_cut.cir
python picture.py          # runs it and draws the plot, needs numpy and matplotlib
```

## Results

| | Full battery, 8.4 V | Low battery, 6.6 V |
|---|---|---|
| Motor current before | 1.0 A | 1.1 A |
| Motor current gone after the switch opens | 22 ms | 19 ms |
| Highest motor supply voltage | 8.4 V, no spike | 6.6 V, no spike |
| Heat in Q1 while switching off | 1.3 mJ | 2.1 mJ |
| Current peak when switched on again | 7.6 A, well under 1 ms | 5.8 A |

Settings on the `.param` line of `power_cut.cir`: `vbat=8.4 duty=0.55` for the full battery, and `vbat=6.6 duty=0.72` for the low one, which gives the motors about the same voltage.

The switch-off takes about 20 ms because C_G has to charge before Q1 closes.

## Assumptions

- Typical part values.
- The reed switch is open once the lever is up. [Step 67](../../docs/assembly.md#step-67-wire-the-lever-switch) checks that the 3 × 1 mm magnet really holds and releases it.
