<div align="center">

<img src="media/glove.png" alt="Simulated hand wearing the glove and gripping a 40 mm handle" width="85%">

# Tendon Glove

Tendon-driven soft exoskeleton glove for grip assistance, with four forearm motors and an open palm

![Status: untested prototype](https://img.shields.io/badge/status-untested%20prototype-orange)
[![Hardware: CC BY-NC 4.0](https://img.shields.io/badge/hardware-CC%20BY--NC%204.0-blue)](LICENSE)
[![Software: PolyForm Noncommercial](https://img.shields.io/badge/software-PolyForm%20Noncommercial-green)](firmware/LICENSE)
[![MCU: Raspberry Pi Pico 2](https://img.shields.io/badge/MCU-Raspberry%20Pi%20Pico%202-red)](firmware/README.md)

[Assembly](docs/assembly.md) · [BOM](bom/README.md) · [CAD](cad/README.md) · [PCB](pcb/README.md) · [Firmware](firmware/README.md) · [Simulation](analysis/README.md) · [Research](docs/research/README.md)

</div>

Tendon Glove is a wearable hand exoskeleton that adds grip strength. Four small gearmotors on the forearm wind braided tendons that run over the back of the hand and bend the middle joint of each finger. The palm and fingertips stay free.

This repository has the files to build one: CAD, circuit board, firmware, bill of materials, assembly guide and simulations. It is free for noncommercial use with credit.

> [!WARNING]
> **This design has not been built or tested on real hardware.** All results come from CAD, calculations and simulation. The glove pulls on fingers and can lock them closed. Read [SAFETY.md](SAFETY.md) and have a qualified person review the design before you build or wear it.

## Contents

- [At a Glance](#at-a-glance)
- [How It Works](#how-it-works)
- [Try It Without Hardware](#try-it-without-hardware)
- [Build Your Own](#build-your-own)
- [Repository Layout](#repository-layout)
- [Project Status](#project-status)
- [Known Limitations](#known-limitations)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)
- [Citation](#citation)
- [Acknowledgements](#acknowledgements)

## At a Glance

Design values, not measurements.

| | |
|---|---|
| **Added grip** | 50 N target. Simulated at a firm squeeze: about 45 N on a 40 mm handle, 20 to 30 N on 50 mm, 10 to 20 N on 70 mm. Light squeezes get less, on purpose |
| **Actuated joints** | 4. The middle joint (PIP) of the index, middle, ring and little fingers |
| **Actuators** | N20 gearmotors, 380:1, 6 V (4x), one per finger |
| **Tendon tension** | About 32 N per finger at the default setting, 37 N at most. Little finger: 20 N |
| **Transmission** | 0.6 mm braided tendons in PTFE-lined spring housings, greased |
| **Sensing** | DF9-40 force sensors (8x), one on each band and one on each fingertip |
| **Controller** | Raspberry Pi Pico 2, MicroPython |
| **Electronics** | One custom 4-layer board, about 54 × 72 mm |
| **Battery** | 2S LiPo, 450 mAh. By calculation about 200 grips in 6 hours |
| **Weight** | About 300 g in the CAD, without the knit glove: motor pack 133 g, electronics box with battery 112 g, about 47 g on the hand, and the straps |
| **Structure** | 3D printed in PETG, polycarbonate and TPU, closed with M2 Phillips screws |
| **Starting load limit** | 2 kg across four fingers |
| **Cost** | About 324 to 339 CAD with shipping, before tax and filament |

## How It Works

```
force sensors (8x) ──▶ Pico 2 ──▶ gearmotors (4x) ──▶ spools ──▶ tendons ──▶ middle joints
```

| Motors pulling | Red lever flipped | Current in the circuit board |
|---|---|---|
| ![Four motor sleds with their tendons at full pull](media/motor_pack.png) | ![The sleds have run forward and the tendons are slack](media/red_lever.png) | ![Current density in the board's copper](media/circuit_board.png) |

*All pictures are simulation results: MuJoCo for the hand and the motor pack, scikit-fem for the board. See [Analysis](analysis/README.md#pictures-in-the-documentation).*

- **Tendons.** Each motor turns a printed spool that winds in one finger's tendon. The tendon runs through a spring housing, like a bike brake cable, to a soft ring near the base of the finger. It crosses a band on the middle segment and returns to the ring. Winding it in bends the middle joint.
- **Control.** There are no buttons. Press with two or more fingers to grip, and open your hand to release. The help follows your squeeze: the glove adds about half of what you press with, so a light grip stays light. Ease off, and it eases off too.
- **Holding.** Once the grip reaches its target force, the motor stops and its gears hold the tendon. If the tendon slips, the firmware pulls it tight again.
- **Emergency release.** One red lever is meant to loosen all four tendons and switch the glove off, even with a dead battery.

More detail: [How It Works](docs/how-it-works.md) and [Design Decisions](docs/design-decisions.md).

## Try It Without Hardware

Both programs run on a PC with Python 3.

**Firmware tests**, against simulated motors and sensors (about 5 minutes):

```bash
cd firmware
python -m unittest discover -s tests -p "test_[abfgpw]*.py"
```

**Grip simulation**, a hand in MuJoCo that closes on a 50 mm handle:

```bash
pip install mujoco numpy scipy pillow
cd analysis/grip-sim
python run_grip.py --quick
```

## Build Your Own

> [!NOTE]
> Building is not recommended until the first prototype has been tested. These steps are for anyone following along.

1. **Read [SAFETY.md](SAFETY.md).**
2. **Source the parts.** See the [bill of materials](bom/README.md).
3. **Test the release and one motor.** Print four small parts, load them with weights and check that one unpowered motor holds a tendon. Do not print anything else until both tests pass.
4. **Print the remaining parts.** See the [printing guide](docs/printing.md).
5. **Order the circuit board.** See [`pcb/`](pcb/README.md).
6. **Assemble the glove.** Follow the [assembly guide](docs/assembly.md), which includes the bench tests in order.
7. **Flash the firmware.** See [`firmware/`](firmware/README.md).

You need a 3D printer that handles PETG and TPU (and polycarbonate, or a print service, for eight small parts), a fine-tipped soldering iron, calipers and a luggage scale. The board has small surface-mount parts, so some soldering experience is recommended.

## Repository Layout

| Folder | Contents |
|---|---|
| [`docs/`](docs/README.md) | Assembly, printing, wiring and testing guides, design decisions and [research](docs/research/README.md) |
| [`bom/`](bom/README.md) | Parts to buy and parts to print |
| [`cad/`](cad/README.md) | STEP files, print files and editable source |
| [`pcb/`](pcb/README.md) | Gerbers, KiCad file and board scripts |
| [`firmware/`](firmware/README.md) | MicroPython firmware and tests |
| [`analysis/`](analysis/README.md) | Grip, motor pack, stress, board and circuit simulations |
| [`tools/`](tools/) | Script that exports the BOM and checks the assembly guide |
| [`media/`](media/) | Pictures, all made by the simulations in `analysis/` |
| [`third-party/`](third-party/README.md) | Hand model by others |
| [`archive/`](archive/README.md) | Old versions. Do not build from these |

## Project Status

**2 January 2027:** designed and simulated, not built.

- [x] CAD model with every part, wire and tendon
- [x] Circuit board layout
- [x] Firmware, tested on a PC against simulated hardware
- [x] Current print files, sliced but not printed
- [ ] Release test
- [ ] Test of what one unpowered motor holds
- [ ] Circuit board reviewed and ordered
- [ ] Single motor lifting and releasing a weight
- [ ] Dummy hand tests
- [ ] Qualified review, then a real hand
- [ ] Grip strength measured on a dynamometer

Results so far are in [Testing](docs/testing.md). Changes are in the [changelog](CHANGELOG.md).

## Known Limitations

- **Heavy loads can slip out.** Only the gears in the motors hold the tendons. By rough estimate one tendon holds 3 to 4 kg before the gears turn, and with the power off nothing pulls it back. Test one motor first, start at 2 kg across four fingers and never attempt 10 kg.
- **The knuckles are not driven.** Your own muscles have to hold them bent. If they give way, most of the added grip is lost.
- **Friction decides the result.** The simulated figures assume a greased tendon in a smooth tube. A rough PTFE tube can halve the added grip, so the assembly guide includes a friction check. On the outside the opposite holds: in the simulation the hand grips 11 to 34% harder in a rubber-coated glove than in an uncoated one, motors included.
- **It works best on handles of about 35 to 40 mm.** Thicker ones gain less.
- **The bands press hard at full pull.** Keep holds short.
- **Some parts are difficult to make,** mainly the four filed release pins and the washers soldered to brass tube.
- **Rings and bands come in up to five sizes per finger,** from 2 mm smaller to 2 mm larger than the hand model. On the model, ring and band never meet in any size. The larger rings of neighboring fingers can touch on a narrow hand.

## FAQ

**Can it carry a heavy bag or a 10 kg weight?**
No. Start at 2 kg across four fingers, then use two thirds of the load your own gears hold in the bench test, and never more than 6 kg. See [SAFETY.md](SAFETY.md#operating-limits).

**Do 298:1 motors work?**
They fit, but the gearbox has less margin. Tune them to 3.3 kg instead of 3.8 kg, which adds less grip. See [step 89](docs/assembly.md#step-89-tune-the-motor-with-the-scale).

**Why is there no thumb?**
The thumb is not driven or simulated. The four fingers press the object into the palm.

**What happened to the ratchet version?**
It is in [`archive/ratchet-version-2026-12-30`](archive/ratchet-version-2026-12-30/). The gears replaced it. See [Design Decisions](docs/design-decisions.md#the-gears-hold-the-grip).

**Is selling gloves or kits based on this allowed?**
No. See [License](#license).

## Contributing

Issues and pull requests are welcome. Bench measurements are the most useful, above all tendon friction, how much one unpowered motor holds, and release tests. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

| What | License |
|---|---|
| Hardware and documentation | [CC BY-NC 4.0](LICENSE) |
| Software: firmware, tools, analysis and board scripts | [PolyForm Noncommercial 1.0.0](firmware/LICENSE) |
| Hand model by Amazon | [MIT](third-party/generic-hand/LICENSE) |

**You may use, modify and share this work for noncommercial purposes as long as you credit it.** Personal builds, study, teaching and research are welcome.

> [!IMPORTANT]
> **Do not sell this work.** This includes the files, modified versions, kits and finished gloves. Contact the author first about any commercial use.

Keep the copyright and license notices in anything you share, and state what you changed. Everything is provided as is, without warranty. See [NOTICE](NOTICE) for details.

## Citation

Use this credit line in a README, documentation, paper or video:

> Based on Tendon Glove by Tianjun Xu, licensed under CC BY-NC 4.0 (hardware) and PolyForm Noncommercial 1.0.0 (software).

If you changed the design, add "modified" and a short description of the changes. Do not suggest that the author endorses your version.

For academic work, use [`CITATION.cff`](CITATION.cff) or this entry:

```bibtex
@misc{xu2026tendonglove,
  author = {Xu, Tianjun},
  title  = {Tendon Glove},
  year   = {2026},
  note   = {Soft robotic glove that adds grip strength using forearm-mounted motors and braided tendons}
}
```

## Acknowledgements

Designed by Tianjun Xu as a personal human-robot interaction project.

- Hand model: [WebXR generic hand](third-party/README.md), © 2019 Amazon, MIT license
- Exo-Glove, RoboGlove and the other projects covered in the [research notes](docs/research/README.md)
