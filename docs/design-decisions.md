# Design Decisions

The main design choices, why they were made and what they cost.

| Decision | Why | Trade-off |
|---|---|---|
| [Tendons over the back of the hand](#tendons-over-the-back-of-the-hand) | Keeps the palm and fingertips free | Longer path, more bends, more friction |
| [Undriven knuckles](#undriven-knuckles) | Nothing has to brace against the palm | Your own muscles hold each knuckle |
| [The gears hold the grip](#the-gears-hold-the-grip) | No ratchet, no servo, and a heavy load cannot lock the hand | Holding force is an estimate and ends when the gears slip |
| [380:1 motors](#3801-motors) | Safety factor of about 1.6 at the pull needed for 50 N | Closing is about 20% slower |
| [One red lever](#one-red-lever) | One emergency release to remember | No second way to release without power, except cutting |
| [Reed switch in the lid](#reed-switch-in-the-lid) | Lifting the lever also switches the glove off, with no bulge in the lid | No separate switch in the motor supply |
| [Beads and knots](#beads-and-knots) | No wire bending | A tendon has to be cut to free a finger by hand |
| [Rubber-coated glove](#rubber-coated-glove) | Friction on the object adds grip without any motor | Warmer, and a little harder to put on |
| [No buttons](#no-buttons) | The force sensors already detect a press and an open hand | The fingertip sensors are essential |
| [Help that follows the squeeze](#help-that-follows-the-squeeze) | A light squeeze stays light | Less added grip at light squeezes |
| [One custom board](#one-custom-board) | Easier to build and check than loose modules | Has to be ordered |
| [No motor current sensing](#no-motor-current-sensing) | Little gain for a board that would have to be laid out again | The firmware cannot see how hard a tendon pulls |
| [All four fingers at once](#all-four-fingers-at-once) | One build instead of two | A mistake is repeated four times |
| [Safety factor of 2](#safety-factor-of-2) | Fewer prints break | Spools and release levers have to be polycarbonate |

## Tendons Over the Back of the Hand

An early concept used a palm plate and fingertip caps, which sit between the hand and the object. Routing the tendons over the back keeps the palm clear.

**Trade-off:** The path is longer and has more bends, and every bend adds friction. Friction is the largest unknown in the design, so the tendons are greased and each housing gets a friction check. See [Tendon Routing](research/tendon-routing.md) for the literature.

## Undriven Knuckles

The housing pushes on the ring as hard as the tendon pulls. The two forces cancel, so the ring stays simple and nothing has to brace against the palm.

**Trade-off:** Your own muscles hold each knuckle, at about 0.6 N·m per finger on a 50 mm object. A finger that cannot do this adds less grip.

## The Gears Hold the Grip

Holding with a stalled motor drains the battery and overheats the motor. Earlier versions used a ratchet on each spool, lifted by a servo. A loaded ratchet does not lift, so the motor had to take the weight first, and a load could be too heavy to release.

The current version has no ratchet and no servo. The gearboxes hold the tendons, and the motors unwind them to release. This removes the servo and four printed ratchets, and a heavy load can no longer lock the hand.

**Trade-off:** The holding force is a rough estimate, 3 to 4 kg per tendon. A heavy load can pull the tendons slowly out, and with the power off nothing pulls them back. One motor has to be tested before the pack is printed. The ratchet version is kept in [`archive/ratchet-version-2026-12-30`](../archive/ratchet-version-2026-12-30/), and the firmware still supports it (`RATCHET = True`).

## 380:1 Motors

The added grip needs about 37 N on each tendon.

| | 298:1 | 380:1 |
|---|---|---|
| Safety factor of the gearbox at 37 N | About 1.3 | About 1.6 |
| Size, weight and winding | Same | Same |
| Closing speed | Faster | About 20% slower |

The factor for 380:1 uses the rating that Pololu gives its own version, which is 25% higher than for 298:1. The 380:1 motor also needs less current for the same pull.

**Trade-off:** Closing takes longer, and the price at the chosen store is not confirmed.

## One Red Lever

The release began as a strap on the hand and then became a red loop on the pack. The loop needed sewing and a cord threaded through the lid. The current version is one printed lever and an M2 screw, and it flips up like a bike's quick release.

There is only one emergency release, so there is only one thing to remember.

## Reed Switch in the Lid

A slide switch under the lid used to cut the motors' power. It was the tallest part on that side and needed a bulge in the lid. Now a small magnet in the lever holds a reed switch in the lid's wall closed. The reed switch carries only the main switch's small signal, so it can be thin, and the lid is one plain curve.

**Trade-off:** The power is now cut by the same transistor as the main switch, not by a separate switch in the motor supply. If that transistor fails closed, the lever still loosens the tendons, but the motors keep their power.

## Beads and Knots

Each tendon used to end on a small steel pin bent into a hook. A 3 mm metal bead and a knot replace it, so no wire bending is needed.

**Trade-off:** The pins could be pulled out by hand to free a finger. Now the white cord has to be cut.

## Rubber-Coated Glove

The first versions used an uncoated knit glove. A study measured a friction of 0.32 for a polyester glove on an aluminum handle, 0.50 for a bare hand and 0.74 for a latex glove ([Hur et al. 2012](https://stacks.cdc.gov/view/cdc/114984)). In the grip simulation, a full steady pull then adds 40, 57 and 64 N on a 40 mm handle. With the real firmware and free knuckles the whole grip is 11 to 34% higher with the latex glove than with the polyester one, but on a 50 mm handle the motors add no more than before. See [Glove Surface](../analysis/grip-sim/README.md#glove-surface).

**Trade-off:** A coated glove is warmer and a little harder to put on. Use nitrile instead of latex if you are allergic to latex. The study did not measure nitrile, so its friction is not known here.

## No Buttons

Earlier versions had Start and Release keys. The sensors already detect when you press and when you open your hand, so the keys only added parts.

**Trade-off:** The fingertip sensors are now essential.

## Help That Follows the Squeeze

The first firmware aimed for the full 12 N per finger as soon as the squeeze was more than light. In the simulation it added about the same 46 N to every grip, so a 36 N squeeze became 77 N. That can crush something delicate.

The glove now adds half of your own squeeze and eases off when you do. The same 36 N squeeze becomes 52 N, and firm squeezes still get the full help. The share is one setting, `HELP_SHARE`.

**Trade-off:** Light squeezes get less help than the 50 N target. The target applies to firm squeezes on handles of about 40 mm. Easing off is also the hardest thing for the sensors to read, so the glove sometimes releases for a moment and grips again. When in doubt it lets go: a dropped object was judged a smaller harm than a hand that stays held.

## One Custom Board

The first version used separate modules joined by loose wires in a box that had to close. A single board with a row of plugs is easier to build and check. It has four layers, and board quality is deliberately not a place to cut cost.

## No Motor Current Sensing

The force sensors cannot tell how hard each tendon pulls, so some fingers end up with less help than others. Motor current would show it, and the multiplexer has free inputs.

Simulated with ideal current sensing, a grip closed in 5.2 to 5.5 s instead of 6.4 s and 263 to 269 of 288 tendons ended up with more than 5 N instead of 252. The added grip stayed the same or got slightly smaller. Shorter and longer pulls without current sensing were simulated too, and none was better overall than the current timing.

**Trade-off:** The four tracks do not fit without laying out the board again, so this is an idea for a later version.

## All Four Fingers at Once

Building one finger first would be the more cautious approach. This project builds all four at once, so any mistake is repeated four times. The release test, the motor test and the proof loads are there to catch problems early.

## Safety Factor of 2

This target is for the printed parts. It was 1.5 for a while, to keep them small. It is 2 again since 1 January 2027. According to the CAD program, about 1 printed bar in 7 in published tests would have broken at a factor of 1.5, and 1 in 50 at 2.

Most parts only needed a little more plastic in the right place. The spool is the exception. The tendon presses on it over a very small spot, and even in its stronger shape it only reaches about 1.7 in PETG, so the spools are polycarbonate. The release levers are printed with them, because they are thin where their elastic loop passes.

**Trade-off:** These eight small parts need a printer that reaches about 270 °C, or a print service. The target does not cover bought parts: the gearbox stays at about 1.6, because a smaller load would cost grip and a stronger gearbox would be larger.
