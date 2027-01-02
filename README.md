<div align="center">

<img src="media/glove.png" alt="The glove gripping a 40 mm handle: tendons run over the back of the hand to four blue rings and bands, with the motor pack and its red lever on the forearm" width="100%">

# Tendon Glove

**A soft robotic glove that makes a grip stronger, with the motors on the forearm and the palm left free**

[![Hardware: CC BY-NC 4.0](https://img.shields.io/badge/hardware-CC%20BY--NC%204.0-2459d8)](LICENSE)
[![Software: PolyForm Noncommercial](https://img.shields.io/badge/software-PolyForm%20Noncommercial-2459d8)](firmware/LICENSE)
[![Firmware: MicroPython on Pico 2](https://img.shields.io/badge/firmware-MicroPython%20on%20Pico%202-2459d8)](firmware/README.md)
[![PCB: KiCad 8](https://img.shields.io/badge/PCB-KiCad%208-2459d8)](pcb/README.md)
[![Simulation: MuJoCo](https://img.shields.io/badge/simulation-MuJoCo-2459d8)](analysis/README.md)

[How It Works](docs/how-it-works.md) · [Assembly](docs/assembly.md) · [BOM](bom/README.md) · [CAD](cad/README.md) · [PCB](pcb/README.md) · [Firmware](firmware/README.md) · [Simulation](analysis/README.md) · [Research](docs/research/README.md) · [Safety](SAFETY.md)

</div>

Tendon Glove is a wearable hand exoskeleton for grip assistance. Four small gearmotors in a pack on the forearm wind braided tendons that run over the back of the hand and bend the middle joint of each finger. Nothing covers the palm or the fingertips, so objects still feel like objects.

This repository holds the complete design: CAD, circuit board, firmware, bill of materials, a step-by-step assembly guide and the simulations behind every number.

- **Follows the hand.** The glove adds about half of the wearer's own squeeze. A light touch stays light, and a firm grip gets up to 12 N per finger.
- **No buttons.** Press with two fingers to grip, open the hand to let go. Eight force sensors do the rest.
- **Holds without power.** The gears keep the tendons tight, so the motors rest during a hold.
- **One release.** A red lever frees all four tendons at once and switches the glove off.
- **Made to be built at home.** 3D printed parts, one circuit board, M2 screws and knots, for under 350 CAD.

## Contents

- [See It Grip](#see-it-grip)
- [How It Works](#how-it-works)
- [Performance](#performance)
- [Specifications](#specifications)
- [Try It Without Hardware](#try-it-without-hardware)
- [Build Your Own](#build-your-own)
- [Repository Layout](#repository-layout)
- [FAQ](#faq)
- [License](#license)
- [Citation](#citation)
- [Acknowledgements](#acknowledgements)

## See It Grip

<div align="center">
<img src="media/grip.webp" alt="Film of the simulated hand closing on a handle. The wearer squeezes with 140 N, then the glove pulls and adds 53 N" width="100%">
</div>

*[Grip simulation](analysis/grip-sim/README.md) in MuJoCo with the real parts from the CAD, here with all motors at full pull. Grey is the wearer's own squeeze, amber what the glove adds.*

## How It Works

![The glove with its parts named](media/overview.png)

*[Grip simulation](analysis/grip-sim/README.md) in MuJoCo, 40 mm handle, all motors pulling.*

- **Tendons.** Each motor turns a printed spool that winds in one finger's tendon. The tendon runs through a spring housing, like a bike brake cable, to a soft ring near the base of the finger. From there it crosses a band on the middle segment and returns to the ring. Winding it in bends the middle joint.
- **Control.** While the tendon is still slack, the firmware learns how hard the wearer squeezes. It then aims to add half of that, tightens when the squeeze grows, and pays out tendon when it eases.
- **Holding.** At the target force the motors stop and their gears hold the tendons. If one slips, the firmware pulls it tight again.
- **Release.** Opening the hand unwinds the tendons. The red lever does the same by hand: it lets the housings slide back, which makes all four tendons slack even with a dead battery.

![The open motor pack with its parts named](media/motor_pack.png)

*[Motor pack simulation](analysis/pack-sim/README.md) in MuJoCo with all four motors pulling.*

<div align="center">
<img src="media/release.webp" alt="Film of the release: the red lever flips, the sleds run forward and the tendons go slack" width="100%">
</div>

*The same simulation as a film: the motors pull, the gears hold, and the red lever lets go.*

Read on in [How It Works](docs/how-it-works.md) and [Design Decisions](docs/design-decisions.md).

## Performance

![Grip with and without the glove for three handles, and the force the glove adds](media/adaptive_help.png)

| Handle | Light squeeze (15%) | Firm squeeze (25 to 40%) |
|---|---|---|
| 40 mm | +20 N | **+44 to 46 N** |
| 50 mm | +23 N | +19 to 28 N |
| 70 mm | +12 N | +12 to 18 N |

*Added grip in simulation with the glove's own firmware, greased tendons and steady knuckles. The table gives the median of four hand positions, the chart the mean of two. The design target is 50 N, which a full steady pull reaches on 35 and 40 mm handles.*

| Check | Result | Details |
|---|---|---|
| Printed parts | Safety factor of 2 or more in all strength tests, in two separate solvers | [Part stress](analysis/part-stress/README.md) |
| Red lever | All four tendons slack at about half of its travel, with a fingertip force of 2.9 to 5.8 N | [Motor pack](analysis/pack-sim/README.md) |
| Power cut | Motor current gone about 20 ms after the lever's switch opens | [Power cut-off](analysis/power-cut/README.md) |
| Circuit board | At most 100 mV lost in the copper with all motors pulling. No errors in KiCad's electrical rule check | [Board current](analysis/board-current/README.md) |
| Firmware | 555 tests pass, and all 164 deliberate code breaks are caught | [Testing](docs/testing.md) |

## Specifications

| | |
|---|---|
| **Actuated joints** | 4: the middle joint (PIP) of the index, middle, ring and little fingers |
| **Actuators** | N20 gearmotors, 380:1, 6 V (4x), one per finger |
| **Tendon tension** | About 32 N per finger at the default setting, 37 N at most. Little finger: 20 N |
| **Transmission** | 0.6 mm braided tendons in PTFE-lined spring housings, greased |
| **Sensing** | DF9-40 force sensors (8x), one on each band and one on each fingertip |
| **Controller** | Raspberry Pi Pico 2, MicroPython |
| **Electronics** | One custom 4-layer board, about 54 × 72 mm |
| **Battery** | 2S LiPo, 450 mAh, for about 200 grips in 6 hours |
| **Weight** | About 300 g without the knit glove: motor pack 133 g, electronics box with battery 112 g, hand 47 g, and the straps |
| **Structure** | 3D printed in PETG, polycarbonate and TPU, closed with M2 Phillips screws |
| **Working load** | 2 kg across four fingers to start with, then two thirds of what the gears hold on the bench |
| **Cost** | About 324 to 339 CAD with shipping, before tax and filament |

*Design values from CAD and calculation.*

## Try It Without Hardware

Both programs run on a PC with Python 3.

**Grip simulation**, a hand in MuJoCo that closes on a 50 mm handle:

```bash
pip install mujoco numpy scipy pillow
cd analysis/grip-sim
python run_grip.py --quick
```

**Firmware tests**, against simulated motors and sensors (about 5 minutes):

```bash
cd firmware
python -m unittest discover -s tests -p "test_[abfgpw]*.py"
```

## Build Your Own

![Every printed part standing on the simulated print bed](media/printed_parts.png)

*[Drop test](analysis/print-bed/README.md) in MuJoCo: every print file falls onto the bed and comes to rest the way it is printed.*

| | Step | Guide |
|---|---|---|
| 1 | Read the limits and the emergency release | [Safety](SAFETY.md) |
| 2 | Source the parts | [Bill of materials](bom/README.md) |
| 3 | Print four small parts, then test the release and one motor | [Assembly, steps 13 to 23](docs/assembly.md#test-the-release-and-one-motor-first) |
| 4 | Print the rest in your size | [Printing](docs/printing.md) |
| 5 | Order the circuit board | [Circuit board](pcb/README.md) |
| 6 | Assemble the glove and run the bench tests | [Assembly](docs/assembly.md) |
| 7 | Flash and tune the firmware | [Firmware](firmware/README.md) |

**Tools:** a 3D printer for PETG and TPU (and polycarbonate, or a print service, for eight small parts), a fine-tipped soldering iron, calipers and a luggage scale. The board has small surface-mount parts, so some soldering experience helps.

## Repository Layout

| Folder | Contents |
|---|---|
| [`docs/`](docs/README.md) | Assembly, printing, wiring and testing guides, design decisions and [research](docs/research/README.md) |
| [`bom/`](bom/README.md) | Parts to buy and parts to print |
| [`cad/`](cad/README.md) | STEP files, print files and editable source |
| [`pcb/`](pcb/README.md) | Schematic, KiCad board, Gerbers and board scripts |
| [`firmware/`](firmware/README.md) | MicroPython firmware and tests |
| [`analysis/`](analysis/README.md) | Grip, motor pack, stress, board and circuit simulations |
| [`media/`](media/) | Pictures, all drawn by the scripts in `analysis/` |
| [`tools/`](tools/README.md) | Script that exports the BOM and checks the assembly guide |
| [`third-party/`](third-party/README.md) | Hand model by others |
| [`archive/`](archive/README.md) | Earlier versions |

## FAQ

**Can it carry a heavy bag or a 10 kg weight?**
No. It is made for gripping, not for carrying. Start at 2 kg across four fingers and stay within the [operating limits](SAFETY.md#operating-limits).

**Will it fit my hand?**
The rings and bands come in up to five sizes per finger. [Step 24](docs/assembly.md#step-24-measure-each-finger-for-its-ring-and-band) shows how to measure.

**Do 298:1 motors work?**
They fit, but the gearbox has less margin. Tune them to 3.3 kg instead of 3.8 kg, which adds less grip. See [step 89](docs/assembly.md#step-89-tune-the-motor-with-the-scale).

**Why is there no thumb?**
The four fingers press the object into the palm, and the thumb stays free for fine control.

**What happened to the ratchet version?**
The motors' gears replaced it. It is kept in [`archive/ratchet-version-2026-12-30`](archive/ratchet-version-2026-12-30/), and [Design Decisions](docs/design-decisions.md#the-gears-hold-the-grip) explains why.

## License

| What | License |
|---|---|
| Hardware and documentation | [CC BY-NC 4.0](LICENSE) |
| Software: firmware, tools, analysis and board scripts | [PolyForm Noncommercial 1.0.0](firmware/LICENSE) |
| Hand model by Amazon | [MIT](third-party/generic-hand/LICENSE) |

**Use, modify and share this work for noncommercial purposes, with credit.** Personal builds, study, teaching and research are welcome. Selling it is not allowed, and that includes the files, modified versions, kits and finished gloves. Contact the author first about any commercial use.

Keep the copyright and license notices in anything you share, and state what you changed. Everything is provided as is, without warranty. See [NOTICE](NOTICE) for details.

## Citation

Credit line for a README, documentation, paper or video:

> Based on Tendon Glove by Tianjun Xu, licensed under CC BY-NC 4.0 (hardware) and PolyForm Noncommercial 1.0.0 (software).

For a changed design, add "modified" and a short description of the changes, without suggesting that the author endorses it.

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
