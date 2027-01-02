# Grip Simulation

Physics simulation of a hand wearing the glove, in [MuJoCo](https://mujoco.org/). The joints, rings, bands and tendon paths are read from `cad/source`, so the model follows the design.

![The simulated hand gripping a 40 mm handle, without and with the glove's pull](../../media/sim_hand.png)

*One grip at 40% effort with steady knuckles. Green arrows show how hard each finger segment pushes on the handle. Here the glove adds about 54 N, and the median over eight positions is 52 N.*

The hand's strength, the friction and the skin are assumed values, listed under [Model](#model).

- [Quick Start](#quick-start)
- [Files](#files)
- [Results](#results)
- [Model](#model)
- [Checks](#checks)

## Quick Start

```bash
pip install mujoco numpy scipy pillow
cd analysis/grip-sim
python model.py          # tendon lever arms, a few seconds
python run_grip.py       # added grip, about three minutes
python run_hands.py      # smaller and larger hands, about four minutes
python run_skin.py       # slippery and grippy gloves, about three minutes
python run_release.py    # red lever, a few seconds
python run_sessions.py   # the real firmware on the simulated hand, about four minutes
python run_adaptive.py   # light to firm squeezes, and easing off, about four minutes
python run_session.py    # one session with the firmware from start to release, half a minute
python worn.py           # one grip with the glove's real parts on the hand, half a minute
python pictures.py       # draws that grip, about fifteen minutes
```

`run_grip.py --quick` runs the 50 mm handle only.

## Files

| File | What it does |
|---|---|
| `model.py` | Builds the MuJoCo model of the hand and glove from the CAD source |
| `glove.py` | Tendons with friction, contact forces and muscles |
| `run_grip.py` | Added grip for a steady pull, over many cases |
| `run_skin.py` | The added grip with a slippery and with a grippy glove |
| `run_hands.py` | The added grip for smaller and larger hands |
| `run_release.py` | How much tendon must come free before the hand is let go |
| `run_program.py` | Connects the firmware in `firmware/` to the simulated hand |
| `run_sessions.py` | Many grips with the firmware |
| `run_session.py` | One session with the firmware: squeeze, hold, ease off, let go |
| `run_adaptive.py` | How the firmware's help follows the wearer's own squeeze |
| `worn.py` | One grip with the CAD model's parts on the hand, housings that bend and a thumb. Needs `gmsh`, `pyvista` and `matplotlib` too |
| `pictures.py` | Pictures and a film of that grip, with the knit glove on the hand. Needs the same packages as `worn.py` |

## Results

### Added Grip, Steady Pull

Median over eight ways to hold the handle. Each tendon pulls 37 N, the most the motors are tuned for, and the little finger's 19.6 N. Tendon friction is 0.09, for a greased tendon in a smooth tube. The first two columns are for a wearer who holds the knuckles in place with the small palm muscles. At a full squeeze there is no strength left for that.

| Handle | Light squeeze (10%) | Medium squeeze (40%) | Full squeeze (100%) |
|---|---|---|---|
| 35 mm | 53 N | 55 N | 54 N |
| 40 mm | 50 N | 52 N | 41 N |
| 50 mm | 42 N | 37 N | 11 N |
| 70 mm | 31 N | 18 N | 20 N |

- **The 50 N target is reached on 35 and 40 mm handles.** Thicker ones gain less.
- **Full-squeeze figures are uncertain.** The middle half of the tries on the 50 mm handle ranged from -18 to 31 N.
- **Part of the gain is the wearer's own.** Holding the knuckles against the glove's pull takes more work from the small palm muscles. Without that extra work, the glove's pull alone adds this much at medium squeeze: 55 N at 35 mm, 49 N at 40 mm, 38 N at 50 mm and 7 N at 70 mm.
- **Steady knuckles matter most.** The tendons bend only the middle joints, and the push on the object tries to open the knuckle. If the wearer's muscles do nothing extra, light and medium squeezes gain only 8 to 32 N.
- **Contact matters.** An object that bears on the band gets about twice the push of one that bears on the fingertip.

| Change (medium squeeze, knuckles held) | 40 mm | 50 mm |
|---|---|---|
| As above | 52 N | 37 N |
| Tendon friction 0.06 | 59 N | 38 N |
| Tendon friction 0.12 | 44 N | 29 N |
| Tendon friction 0.16 | 30 N | 25 N |
| Tendon friction 0.21 | 27 N | 19 N |
| Tendon pull 32 N | 47 N | 33 N |
| Wrist bent 40° | 48 N | 34 N |
| Slippery glove (skin friction 0.3 instead of 0.5) | 40 N | 26 N |
| Grippy glove (0.8) | 73 N | 39 N |

### Hand Size

The same steady pull at a medium squeeze with the knuckles held steady, for hands of three sizes. The whole hand is scaled, with the rings, bands and housings on it. The motors stay the same.

| Hand | 30 mm handle | 35 mm | 40 mm | 50 mm |
|---|---|---|---|---|
| 10% smaller | 62 N | 57 N | 45 N | 28 N |
| As in the CAD | 56 N | 58 N | 57 N | 41 N |
| 12% larger | 51 N | 61 N | 58 N | 50 N |

Medians of eight ways to hold the handle. The smaller the hand, the thinner the handle that gains most.

### Glove Surface

Full steady pull at a medium squeeze, knuckles held steady, with three friction values that were measured on an aluminum handle ([Hur et al. 2012](https://stacks.cdc.gov/view/cdc/114984)):

| Surface | Friction | 35 mm handle | 40 mm | 50 mm |
|---|---|---|---|---|
| Polyester knit glove, no coating | 0.32 | 41 N | 40 N | 38 N |
| Bare hand. All other results here use this | 0.50 | 58 N | 57 N | 41 N |
| Latex-coated glove | 0.74 | 73 N | 64 N | 45 N |

Medians of eight ways to hold the handle. This is why the parts list asks for a coated glove.

With the real firmware and the knuckles free (`SKIN=0.74 python run_sessions.py`), medians of 12 grips each:

| Surface | 40 mm handle | 50 mm | 70 mm |
|---|---|---|---|
| Polyester knit glove: whole grip, of that added by the motors | 87 N, 9 N | 74 N, 7 N | 57 N, 11 N |
| Latex-coated glove: whole grip, of that added by the motors | 117 N, 24 N | 91 N, 2 N | 63 N, 13 N |

The whole grip is always higher with the coated glove. The motors' share is not: on the 50 mm handle it was lower.

A grippier surface does not keep the glove closed. The open hand was noticed within 0.50 s in all 36 grips, with the coated and with the uncoated glove.

### Tendon Friction

Friction is the largest unknown, and it has not been measured on this glove. Others have measured a similar 1 mm Dyneema tendon. From the fitted values in Fig. 9 of [MM-Hand](https://arxiv.org/abs/2604.17245):

| Sheath | Friction |
|---|---|
| Plain PTFE tube | 0.21 |
| Smoother PTFE tube inside a spring | 0.12 |
| Bare steel spring | 0.12 |
| Lubricated bike shift housing | 0.09 |

This is why the assembly guide greases the tendons and checks each housing around a half circle. A 2 kg weight that moves at 2.7 kg means a friction of about 0.09.

### Red Lever

In nine different grips with 37 N on every tendon, all tendons were slack after at most 11.0 mm of housing slide. The lever is designed to give about 14 mm. Opening a finger fully needs up to 41 mm of tendon, so the lever loosens the grip but does not open the hand.

### Adaptive Help

The firmware adds about half of the wearer's own squeeze instead of a fixed force. Each row is the mean of two positions, with steady knuckles:

![Grip with and without the glove for three handles, and the force the glove adds](../../media/adaptive_help.png)

| Effort | 40 mm: own → with glove | 50 mm | 70 mm |
|---|---|---|---|
| 5% | 26 → 29 N (1.11 times) | 27 → 31 N (1.13) | 22 → 31 N (1.38) |
| 10% | 36 → 52 N (1.44) | 32 → 48 N (1.49) | 30 → 42 N (1.41) |
| 15% | 54 → 75 N (1.39) | 47 → 76 N (1.62) | 40 → 55 N (1.38) |
| 25% | 84 → 130 N (1.54) | 72 → 99 N (1.36) | 53 → 65 N (1.23) |
| 40% | 136 → 181 N (1.33) | 124 → 150 N (1.21) | 85 → 102 N (1.20) |
| 60% | 200 → 223 N (1.12) | 173 → 181 N (1.05) | 133 → 144 N (1.08) |

The firmware before this one added about 46 N to every grip on the 40 mm handle, so 36 N became 77 N (2.1 times).

A larger share gives more help on thick handles, but light squeezes then grow more too. Help added with `HELP_SHARE` at 0.5, the default, and at 0.75:

| Effort | 40 mm: 0.5, 0.75 | 50 mm | 70 mm |
|---|---|---|---|
| 10% | 16 N, 24 N | 16 N, 22 N | 12 N, 15 N |
| 15% | 21 N, 36 N | 29 N, 40 N | 15 N, 21 N |
| 25% | 46 N, 51 N | 26 N, 32 N | 12 N, 26 N |
| 40% | 46 N, 46 N | 26 N, 35 N | 17 N, 25 N |

With 0.75 a light to firm squeeze (10 to 25%) becomes 1.4 to 1.9 times as strong, instead of 1.2 to 1.6 times.

When the wearer eases off while holding:

| Effort | 40 mm: own, with glove after easing | 50 mm | Still held |
|---|---|---|---|
| 40% to 20% | 74 N, 122 N (1.65 times) | 70 N, 93 N (1.32) | 4 of 4 |
| 25% to 12% | 48 N, 82 N (1.70) | 37 N, 77 N (2.06) | 4 of 4 |
| 40% to 10% | 44 N, 54 N (1.23) | 40 N, 60 N (1.49) | 2 of 4. Easing this far looks like an open hand |

After easing, the help can stay higher than intended, because friction in the housings holds on to some of the pull.

### Firmware

![Grip force and tendon pull while the wearer squeezes, eases off and opens the hand](../../media/session.png)

*One session on a 40 mm handle with steady knuckles. The firmware's states are written along the top, and the motors run in the shaded ones.*

| Moment | Same squeeze without the glove | With the glove |
|---|---|---|
| Firm squeeze, held | 140 N | 189 N |
| Eased off | 82 N | 120 N |

The firmware notices the open hand after 0.5 s, and it is ready for the next grip 2.6 s later.

The firmware also ran on the simulated hand in 72 grips: 40, 50 and 70 mm handles, four positions, three efforts, with and without steady knuckles. In half of them the wearer eases off to half the squeeze.

| Result | Count |
|---|---|
| Grip started and held | 72 of 72 |
| Open hand noticed | 72 of 72, within 0.5 s |
| Kept hold when the wearer eased off to half the squeeze | 30 of 36 |
| Released for a moment and gripped again after easing | 14 of 36 |
| Tendons that ended up pulling more than 5 N | 252 of 288 |
| Time from the start of the pull to the hold | 6.4 s, at most 8.1 s |

Grip added with the default settings, median of four positions:

| Handle | 15% effort | 25% effort | 40% effort |
|---|---|---|---|
| 40 mm, knuckles steady | 20 N | 44 N | 46 N |
| 50 mm, knuckles steady | 23 N | 19 N | 28 N |
| 70 mm, knuckles steady | 12 N | 12 N | 18 N |
| 40 mm, knuckles give way | 8 N | 10 N | 15 N |
| 50 mm, knuckles give way | 6 N | 13 N | 1 N |
| 70 mm, knuckles give way | 1 N | 14 N | 10 N |

With steady knuckles some of the gain comes from the wearer's own palm muscles. By the glove alone it is 21, 45 and 40 N on the 40 mm handle, 21, 10 and 19 N on 50 mm, and 1, 2 and 9 N on 70 mm.

An earlier version of the firmware started only 22 of 36 grips. This simulation is how that was found.

## Model

| Part | How it is modeled |
|---|---|
| Fingers | Three hinges each: knuckle, middle and end joint. No sideways motion, no thumb |
| Muscles | Two finger flexors and the small palm muscles per finger, scaled to about 300 N for a full squeeze |
| Tendon | Three stretches with friction at the housing, ring and band. It grips or slips |
| Handle | A cylinder held in the palm. Grip is the total push of the four fingers into the hand |
| Motors | The same motor model as in `firmware/tests/sim.py` |

## Checks

- With the knuckles held and almost no skin friction, the push on the handle matches joint torque divided by distance within about 5%.
- The two lever arms of each tendon add up to within about 15% of those in [`grip-force`](../grip-force/README.md), although the rings changed since.
- After 1.3 s of pull the grip was still changing by 2.6 N in a typical case. A few cases kept shifting by far more, so medians are used.
