# Wiring

![Front and back of the circuit board, colored by motor current](../media/circuit_board.png)

*[Current simulation](../analysis/board-current/README.md) in scikit-fem with all four motors pulling. Names are the ones printed on the board. Grey copper carries no motor current.*

> [!NOTE]
> If this page disagrees with [`config.py`](../firmware/config.py) or [`connections.txt`](../pcb/rev3/connections.txt), use those files.

- [Pin Map](#pin-map)
- [Sensors](#sensors)
- [Connectors](#connectors)
- [Lever Switch](#lever-switch)
- [Cable Lengths](#cable-lengths)

## Pin Map

| Pico 2 pin | Function | Notes |
|---|---|---|
| GP2, GP3 | Motor 1, index | If a motor runs backward, swap its two pins in `config.py` |
| GP4, GP5 | Motor 2, middle | |
| GP6, GP7 | Motor 3, ring | |
| GP8, GP9 | Motor 4, little | |
| GP10 | Motor driver sleep | High is awake |
| GP11 | Not used | Servo signal in the ratchet version |
| GP12 to GP15 | Multiplexer select, S0 to S3 | |
| GP16, GP17 | Free | |
| GP18 | Buzzer | Driven through a transistor |
| GP19 | Motor driver fault | Active low |
| GP26 | Multiplexer signal | |
| GP27 | Battery voltage | 100k / 33k divider |
| GP28 | Motor supply voltage | Reads 0 V when the red lever is up |

## Sensors

| Multiplexer channels | Fingers | Location | Sensor |
|---|---|---|---|
| 0, 1, 2, 3 | Index, middle, ring, little | Band | DF9-40, 5 kg |
| 4, 5, 6, 7 | Index, middle, ring, little | Fingertip | DF9-40, 2 kg |

> [!WARNING]
> Label the two sensor types and do not swap them. A 5 kg sensor on a fingertip cannot feel a light touch, so the glove would release while you are still holding on.

Solder a 220 kΩ resistor across each sensor at the finger end. Without it, a broken wire looks the same as an unpressed sensor.

## Connectors

Names match the labels printed on the board.

| Label | Connector | Connects to |
|---|---|---|
| LITTLE+RING, MIDDLE+INDEX | JST ZH, 5-pin | Sensors |
| M1 to M4 | JST ZH, 2-pin | Motors |
| CUT-OFF | None | Solder 10 mm of bare 22 AWG wire across the two holes. The motors' supply runs through it |
| SERVO | None | Leave empty |
| LID | JST ZH, 4-pin | Main switch and lever switch, on the two outer pins (SW and G) |
| BAL | JST XH, 3-pin | Battery balance lead, at its original 45 mm length |
| BATT | XT30 on short leads, taped to the strip behind BAL | Battery. Cut the battery's own leads to 80 mm |

> [!WARNING]
> LID has four pins on purpose. A motor could be plugged into a 2-pin socket there, which would keep the glove switched on.

## Lever Switch

The reed switch in the pack lid is in series with the main switch, so the glove is on only with the main switch on and the red lever down.

```
LID plug SW ──▶ lid board SW ──▶ main switch ──▶ lid board G ──▶ reed switch ──▶ LID plug G
```

| From | To |
|---|---|
| LID plug, SW | Lid board, SW |
| LID plug, G | One wire of the reed switch |
| Lid board, G | The other wire of the reed switch |

Either way around works. The switch is a 10 mm glass reed switch, normally open. The magnet in the lever is 3 × 1 mm and sits over one end of the glass.

## Cable Lengths

Cut the wires between the motor pack and the electronics box to these lengths. Every solder joint then sits inside the box, where nothing bends the wires.

| Wires | Cut to | Leads on the new plug |
|---|---|---|
| Motor pairs, 30 AWG silicone | 45 mm past the rear wall of the pack, with the ribbon in place | 15 mm |
| Lever switch pair, 30 AWG silicone | 45 mm past the rear wall of the pack. Start with 20 cm | No plug |

1. Slide the braided sleeve over the wires before fitting the first plug.
2. Overlap each joint by 5 mm.
3. Cover each joint with heat-shrink.
