# Documentation

![The glove with its parts named](../media/overview.png)

*[Grip simulation](../analysis/grip-sim/README.md) in MuJoCo, 40 mm handle, all motors pulling.*

## Guides

Read them in this order.

| Document | What it covers |
|---|---|
| [Safety](../SAFETY.md) | Limits, emergency release, checks and known hazards |
| [How It Works](how-it-works.md) | Mechanism, control and limits |
| [Printing](printing.md) | Print settings for every part |
| [Assembly](assembly.md) | Full build and bench tests, step by step |
| [Wiring](wiring.md) | Pinout, connectors and wire lengths |
| [Testing](testing.md) | Results so far and the hardware test plan |
| [Development](development.md) | Setup, checks and conventions for changing the design |

## Background

| Document | What it covers |
|---|---|
| [Design Decisions](design-decisions.md) | Why the glove is built this way, with the trade-offs |
| [Research](research/README.md) | Literature review and notes by topic |

## In Other Folders

| Document | What it covers |
|---|---|
| [Bill of Materials](../bom/README.md) | Parts, suppliers and cost |
| [CAD](../cad/README.md) | STEP files, print files and source |
| [Circuit Board](../pcb/README.md) | Ordering and editing the board |
| [Firmware](../firmware/README.md) | Flashing, use, configuration and bench tests |
| [Analysis](../analysis/README.md) | Grip, stress and circuit simulations |

## Glossary

| Term | Meaning |
|---|---|
| **Tendon** | The 0.6 mm braided line that bends a finger. The firmware's settings, its console and the CAD file names call it `line` |
| **White cord** | The tendon again. The text uses this name wherever you have to cut it, so that it cannot be confused with a tendon in your hand |
| **Housing** | The spring with a PTFE tube inside that the tendon runs through. Also called a Bowden sheath |
| **Ferrule** | The brass tube and washers on the pack end of a housing. The release pin holds it |
| **Ring** | The TPU part near the base of a finger. The housing ends here, and so does the tendon |
| **Band** | The TPU part on the middle segment. The tendon crosses over its back |
| **Sled** | The printed carrier for one motor and its spool |
| **Release pin** | The filed pin that lets a housing slide back when the red lever is flipped |
| **Motor pack, electronics box** | The two units on the forearm. The pack is nearer the hand |
| **Knuckle, middle joint, end joint** | MCP, PIP and DIP in papers |
| **Bench 1 to 4** | The four test stages without a hand in the glove |
