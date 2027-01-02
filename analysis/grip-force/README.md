# Grip-Force Calculation

Estimates whether the glove adds 50 N of grip. These results are calculated, not measured.

> [!NOTE]
> This is an older calculation, for the design of 22 December 2026 with ratchets and motors tuned to 33 to 36 N. The [grip simulation](../grip-sim/README.md) replaces it for the current design.

- [Usage](#usage)
- [Summary](#summary)
- [Definition of "+50 N"](#definition-of-50-n)
- [Results by Finger](#results-by-finger)
- [Results by Object Size](#results-by-object-size)
- [Knuckle Torque](#knuckle-torque)
- [Uncertainty](#uncertainty)
- [Minimum Tendon Pull for +50 N](#minimum-tendon-pull-for-50-n)
- [Motor Load](#motor-load)
- [Differences from the Design Notes](#differences-from-the-design-notes)
- [Recommended Bench Test](#recommended-bench-test)
- [Assumptions](#assumptions)
- [Not Covered](#not-covered)
- [Verification](#verification)

## Usage

```bash
cd analysis/grip-force
python -I grip_calc.py     # about 20 s
```

The script uses `geom.py` and the design files in `inputs/`.

**Legend:** **[F]** measured from the design files, **[C]** calculated, **[A]** assumed.

## Summary

| Measure | Best estimate | Median | 5th percentile | Cases reaching 50 N |
|---|---|---|---|---|
| (a) Sum of the forces from the four middle segments | 62 N [C] | 50 N | 28 N | 50% |
| (b) Hand dynamometer reading | 54 N, or 49 N with the wrist bent 40° | 43 N | 25 N | 33% |

- **(a) meets +50 N only under certain conditions.**
- **(b) is not shown to meet +50 N.**

Both depend on the following:

- Tendon friction no higher than about 0.14 for (a) or 0.13 for (b) with a straight wrist, or 0.13 and 0.12 with the wrist bent 40°
- All four fingers working
- The object bearing on the bands
- 35 N measured where the tendon leaves the pack
- The wearer's own muscles holding the knuckles, at about 0.6 N·m per finger on a 50 mm object

## Definition of "+50 N"

**(a)** adds up the push of each middle segment on the object. **(b)** is the force between the two bars of a dynamometer, so it counts one side only and only the part along the instrument's axis.

(b) is about 0.87 × (a) [A]. This comes from a published ratio: the total normal force around a cylinder is about 2.3 x the split-cylinder grip force (Seo and Armstrong 2008, taken from a search summary, not the full paper). A dynamometer reading of 50 N therefore needs about 57.5 N of (a), and passing (a) does not mean passing (b).

The figure of 12.5 N per finger is 50/4, so it belongs to (a). The design files do not list it as a grip target. The only 12.5 N in the notes is a tendon tension. The design aimed at 25 N per finger.

## Results by Finger

Conditions: 50 mm object, straight wrist, 35 N, friction 0.12.

| | Index | Middle | Ring | Little |
|---|---|---|---|---|
| Housing turning in a grip, deg [F + A] | 136 | 106 | 121 | 142 |
| Ring tunnel turning, deg [F] | 215 | 208 | 214 | 260 |
| Turning over the back of the band, deg [F] | 310 | 303 | 308 | 344 |
| Middle-joint bend, deg [C] | 60 | 62 | 54 | 34 |
| Tendon pull at the ring, N [C] | 26.3 | 28.0 | 27.2 | 26.0 |
| Near / far strand, N [C] | 15.7 / 7.4 | 17.0 / 8.3 | 16.1 / 7.6 | 14.0 / 5.8 |
| Lever near / far, mm [C from F] | 11.8 / 11.1 | 12.0 / 11.6 | 11.4 / 10.5 | 9.6 / 10.5 |
| Distance from joint to object contact, mm [F, sensor center] | 15.1 | 15.3 | 14.9 | 14.1 |
| Joint torque, before and after losses, N·mm [C] | 268, 237 | 300, 266 | 264, 236 | 195, 181 |
| **Push on the object, N [C]** | **15.7** | **17.4** | **15.8** | **12.8** |
| Knuckle torque the wearer must supply, N·m [C] | 0.60 | 0.64 | 0.63 | 0.55 |

Lever arm of the tendon (index, near strand) at 0/20/40/60/80°: 7.6 / 9.3 / 10.7 / 11.8 / 12.6 mm. dL/dtheta gives the same values to within 0.01 mm.

## Results by Object Size

All values [C].

| Object | (a), N | (b), N | (a), wrist bent 40° | (b), wrist bent 40° | Knuckle torque per finger, N·m |
|---|---|---|---|---|---|
| 25 mm | 62.7 | 54.6 | 57.1 | 49.7 | 0.32 |
| 35 mm | 63.4 | 55.2 | 57.9 | 50.3 | 0.46 |
| 50 mm | 61.8 | 53.8 | 56.5 | 49.2 | 0.61 |
| 70 mm | 59.2 | 51.5 | 54.3 | 47.2 | 0.69 |

The contact point also matters. Values of (a) at the 50 mm bend:

| Contact point | (a), N |
|---|---|
| Band center | 74 |
| Hook sensor | 62 |
| End-joint crease | 37 |
| Fingertip pad (also needs the wearer's own end-joint muscle) | 28 |

## Knuckle Torque

The housing's push and the tendon's pull cancel at the ring, so the glove puts no torque on the knuckle. This was checked with a force balance. The object, however, tries to push the knuckle open.

The table shows (a) in N for the spare knuckle torque the wearer can add per finger, with skin friction 0.5 [A]:

| Object | 0 N·m | 0.1 N·m | 0.2 N·m | 0.3 N·m | 0.4 N·m | 0.6 N·m |
|---|---|---|---|---|---|---|
| 25 mm | 26 | 46 | 55 | 60 | 62 | 63 |
| 35 mm | 0 | 35 | 47 | 55 | 60 | 63 |
| 50 mm | 0 | 15 | 31 | 44 | 51 | 61 |
| 70 mm | 0 | 11 | 21 | 32 | 42 | 54 |

## Uncertainty

40,000 samples, 50 mm object. Each cell shows median / 5th percentile / share at or above 50 N.

| Case | (a) | (b) |
|---|---|---|
| Base | 49.9 / 28.4 / 50% | 43.4 / 24.6 / 33% |
| Motor off, ratchet holding | 46.6 / 26.0 / 42% | 40.7 / 22.5 / 27% |
| Friction +25% | 36.9 / 18.1 / 21% | 32.1 / 15.7 / 12% |
| Middle finger not working | 35.9 / 20.2 / 15% | 31.3 / 17.5 / 7% |
| Little finger not working | 39.3 / 22.3 / 22% | 34.2 / 19.2 / 11% |
| Friction +25% and no middle finger | 26.2 / 12.7 / 4% | 22.8 / 11.0 / 1% |
| Friction centered on 0.08 | 74.9 / 50.4 / 95% | 65.3 / 43.4 / 86% |

Single estimates:

- Friction +25%: (a) 47 N, (b) 41 N
- One finger not working: (a) 44-49 N, (b) 39-43 N

The shares are only as good as the assumed ranges, especially friction. The samples assume that the wearer holds the knuckles and that the object bears on the bands.

Factors with the most effect:

1. **Tendon friction:** rank correlation -0.87. (b) goes from 68 to 26 N between its lowest and highest tenth.
2. **Contact point:** rank correlation -0.29, 52 to 37 N.
3. **Handle angle, for (b):** rank correlation +0.17, 40 to 48 N. **Lever placement, for (a):** 45 to 54 N.

## Minimum Tendon Pull for +50 N

Measured where the tendon leaves the pack [C].

| Condition | (a) | (b) |
|---|---|---|
| 50 mm, straight wrist | 28.7 N | 32.7 N |
| 70 mm | 29.7 N | 34.0 N |
| Wrist bent 40° | 31.2 N | 35.5 N |
| Friction +25% | 37.0 N | 42.2 N |
| Friction +25% and wrist bent | 41.1 N | 46.8 N |

The motors are tuned to 33-36 N. A 50% chance of reaching (b) with all unknowns needs about 40 N. At 47 N the chance is about 71%.

## Motor Load

- 35 N at the drum is 107 N·mm. That is 54% of Pololu's 196 N·mm limit, at 0.21 A. This agrees with the design.
- The build steps read 35 N on a scale **after** the tendon's steel post (a turn of about 85° [C from F], friction 0.15 [A]). The drum then carries about 44 N: 133 N·mm, 68% of the limit, 0.26 A, with a stall margin of about 1.5. A load of 47 N on the drum reads only about 38 N on the scale.
- If 35 N is the pull at the drum instead, (a) falls to 49 N and (b) to 42 N.
- All four motors together draw about 1.0 A, against a 3 A fuse. Each needs about 4.8 V [A: 2 ohm of driver and sense resistance], so a 6 V battery is enough. Pololu advises running at 25% of stall current (0.09 A), so this load is for short pulls only, with the ratchet holding afterward.
- The pull is tuned at the output, so it already includes gearbox efficiency.

## Differences from the Design Notes

1. **Force per finger.** The design notes give 23.6 / 24.2 / 23.7 / 21.4 N "at each finger". This is the tendon pull on the band (calculated here as 23.1 / 25.3 / 23.7 / 19.8), not the push on the object. The object bears about 15 mm from the joint and the tendon pulls at about 11 mm, so about three quarters gets through. Losses take about 10% more. The result is 13-17 N, not 21-24. With 25% more friction it is 9.5-13.5 N, not 16-19.
2. **Lever arms.** The design's values (7.9 / 11.0 / 12.4 mm, index) agree to within about 0.4 mm. Friction and turning angles also agree.
3. **Housing factor.** The design uses 1.27 for every finger. This calculation gives 1.25-1.35 in a grip with a straight wrist, and about 9% more with the wrist bent 40°.
4. **Knuckles.** The design notes do not state that the wearer must hold the knuckle.

## Recommended Bench Test

This test uses one finger and no motor.

1. Hinge two sticks with the printed ring and band, lined, at about 60° of bend.
2. Fit a real length of housing, bent as on the hand.
3. Rest the palm face of the band, at the sensor, on a kitchen scale.
4. Pull the tendon with a luggage scale to 3.57 kg.
5. Repeat with the housing bent 40° more, and again after 200 pulls.

| | Index | Middle | Ring | Little |
|---|---|---|---|---|
| Expected reading, kg | 1.8 | 2.0 | 1.8 | 1.4 |

**Pass:** the average over the four fingers is at least 1.27 kg for (a) or 1.46 kg for (b).

Then test on the hand with a dynamometer, or a bathroom scale squeezed between fingers and palm. Compare motors on with motors off over several tries.

## Assumptions

| Input | Nominal (range) | Notes |
|---|---|---|
| Tendon friction on PTFE | 0.12 (0.06-0.20) | No measured value was found for this braid in PTFE. One exoskeleton study assumed 0.04 for Bowden cables (arXiv 2604.20893). Bulk UHMWPE is described as close to PTFE, with fibers higher |
| Knuckle bend | 90/80/70/60° | For 25/35/50/70 mm objects |
| Middle-joint bend | (±15°) | Follows from a cylinder touching both segments |
| Contact point | Sensor center (-18% to +32%) | |
| Glove stiffness | 0.5 N·mm/deg (0.2-1.5) | The finger's own stiffness (about 0.5, J Hand Surg 2005;30A:573) is present without the glove too, so it is not subtracted |
| Slip and give | 5% (0-12) | |
| Lever placement | ±1.2 mm | |
| Tuned pull | 33.3-36.3 N | Steady pull is 90-103% of the scale's peak |
| Finger size | 0.85-1.15 | Parts resized to fit |
| Wrist bend | 0-40° | |
| Handle angle factor | 0.75-1.0 | |
| Ratchet click-back | Up to 1.4 mm of tendon | Up to 25% loss |

## Not Covered

- Wear or creep of the thin PTFE at the 4.6 mm bends
- Part strength
- Sideways forces between fingers
- Thumb force
- Whether the wearer relaxes their own grip when the glove pulls

## Verification

- Hand case: 2 × 10 N x 10 mm / 20 mm = 10 N.
- Torque from lever arms equals torque from tendon length.
- Push and knuckle torque are equal by joint torque and by a full force balance on each segment.
