# Board Rev 3.1

> [!WARNING]
> Not built or powered yet. Have a qualified person review the design before ordering.

## Files

| File | Contents |
|---|---|
| `glove_board_gerbers.zip` | Manufacturing files. **Order from these** |
| `glove_board_schematic.pdf` | Schematic on one page |
| `glove_board.kicad_sch`, `glove.kicad_sym`, `sym-lib-table` | The same schematic for KiCad 8 |
| `glove_board.kicad_pcb`, `glove_board.kicad_pro` | Editable copy for KiCad 7 or later, and its rules. Keep them in the same folder |
| `glove_board_sheets.pdf` | Drawings. Page 1 is full size |
| `connections.txt` | Netlist |
| `parts_list.csv` | 63 pieces of 34 kinds: 62 on the main board, 1 slide switch on the lid board |
| `part_positions.csv` | Part positions |

## Order Settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | About 53.7 × 72.4 mm |
| Thickness | 1.6 mm |
| Copper | 1 oz outer, 0.5 oz inner |
| Minimum gap | 0.2 mm |
| Minimum track | 0.2 mm |
| Minimum hole | 0.3 mm, plated through |
| Edge clearance | At least 0.3 mm from every edge, slot and snap-off line |
| Finish | Lead-free HASL, or ENIG for easier soldering of the driver chips |
| Layer order | F_Cu (top), In1_Cu (ground), In2_Cu (supplies), B_Cu (back) |
| Designs | 1. The small lid board is a snap-off corner |

If the maker charges the lid board as a second design, order without it and build it on perfboard.

Estimated price: 10 to 25 CAD plus shipping. This is not a quote, so get one first.

## Before You Pay

- [ ] Print page 1 of `glove_board_sheets.pdf` at 100% and place the real modules, plugs and switch on it.
- [ ] Check every layer in the maker's viewer and read its rule check.
- [ ] Have a qualified person review the design.

## Assembly Notes

**LID plug (slide switch lead)**

- The socket has 4 pins but only the two end pins are used. Board labels: G, X, X, SW. X means leave empty.
- Use a 4-pin ZH plug with a wire in position 1 (G, ground) and position 4 (SW). Remove the two middle wires.
- Solder the two wires to G and SW on the lid board. Swapping them does no harm.

> [!WARNING]
> Do not fit a 2-pin socket at LID. The motor sockets are 2-pin. A motor plugged into LID would hold the glove switched on, and the switch plugged into a motor socket would short a motor driver.

**Pico 2**

- Pins 1 and 40 (GP0 and VBUS) are not used. Their holes have no pad, so leave them unsoldered.
- Pins 21 and 22 (GP16 and GP17) are not connected on this board. Use the firmware version without buttons.

## Editing in KiCad

Keep all the KiCad files in one folder. The schematic shows the circuit but does not drive the board: both come from the scripts in [`source/`](../source/).

The copper areas in `glove_board.kicad_pcb` are filled. After a change, press <kbd>B</kbd> to fill them again, then run the design rule check. The scripts write an unfilled copy to [`source/`](../source/). Order from the Gerbers, not from this copy.

## Changes

**Rev 3.1** (nothing has moved since rev 3)

- D3 is an SMBJ8.5A instead of an SMBJ10A. It should hold a voltage spike closer to the motor drivers' 11.8 V limit.
- Tight gaps are wider.
- Loose bits of copper that touched nothing are gone from the Gerbers. Use the files from 2027-01-02 or later.

**Rev 3** (same parts as rev 2)

- BAL socket: moved to the front of the left strip, within reach of the battery's own 45 mm balance wires.
- F2, F3 (0.5 A): moved directly behind BAL, on the back.
- BATT pads: moved to the rear end of the strip. The XT30 pair lies on the bare strip between the two white lines.
- F1, Q1: moved to the back so the plug can lie flat. The dot on Q1 marks its gate, pin 1.
- Buzzer holes: 5.25 mm apart and 1.0 mm wide, to fit buzzers with 5 or 5.5 mm pin spacing.

Do not mix rev 2 files with the rev 3 box, or rev 3 files with the rev 2 box.
