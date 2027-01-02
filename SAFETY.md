# Safety

> [!CAUTION]
> This glove pulls your fingers closed and holds them there. The worst failure is a hand that cannot be opened. The design has not been built or tested, so treat every protection described here as intended behavior, not proven behavior.

- [Before Wearing the Glove](#before-wearing-the-glove)
- [Operating Limits](#operating-limits)
- [Emergency Release](#emergency-release)
- [Known Hazards](#known-hazards)
- [Bench Testing](#bench-testing)

## Before Wearing the Glove

Do not put a hand in the glove until all of the following are true:

- [ ] The release test and the motor test have passed.
- [ ] Every bench test has passed, including the dummy hand tests.
- [ ] A qualified person has inspected the finished glove, ideally an engineer and a hand therapist.
- [ ] A helper is next to you, with one hand on the red lever and trauma shears within reach.

## Operating Limits

| Limit | Value |
|---|---|
| First load | 2 kg across all four fingers |
| Working load | Two thirds of the heaviest load the gears hold with the power off |
| Never exceed | 6 kg in total, 2 kg on the fingertips, or a quarter of either on one finger |

- **Do not lift 10 kg.**
- **Do not grip anything fixed, moving or overhead,** such as railings, dog leads or machines. The object can pull the tendons out or keep your hand from opening.
- **Keep holds short.** A full pull presses hard enough to stop blood flow. Release right away if a finger turns pale, cold or numb.
- **Do not use the glove alone** or on a hand with reduced feeling.

## Emergency Release

If your hand is stuck:

1. **Put the object down.**
2. **Flip the red lever up** with your other hand. It is designed to loosen the grip, even with a dead battery, and to switch the glove off.
3. **If the hand is still stuck, cut the glove's white cord** on that finger with the shears, at the knot behind its ring.

The lever gives about 14 mm of slack by calculation. This should loosen the grip but will not open a finger fully. A tight fist stays partly closed. With the knuckles fully bent and the wrist bent forward there is less slack, and least for the index finger, so straighten the wrist first if you can. Housings that were cut too short also leave less, see [step 37](docs/assembly.md#step-37-cut-and-flare-the-four-housings).

> [!IMPORTANT]
> A sudden power loss gives no warning sound, and the gears can keep the tendons tight. Use the red lever.

## Known Hazards

| Hazard | Details | What to do |
|---|---|---|
| Load too heavy to hold | Only the gears hold the tendons between pulls. A heavy load can pull them slowly out, and you may drop it. The firmware tightens a slipping tendon up to 20 times per grip, but not with the power off | Stay within the limits above |
| Red lever switch failing | A magnet in the lever holds a small switch closed. If the magnet is lost, the glove switches off. If the switch sticks closed, the lever still loosens the tendons, but the motors stay on | Check it before each use: the glove must beep about 2 s after the lever is folded down, with your hand open |
| Open hand not noticed | The tendons and the object press the fingertips too, which can look like a grip. In 8,603 random three-minute sessions on a PC, one open hand was not noticed and one only after 1.8 s. Objects were pulling on two or three fingers. In the first case the glove would have held on until its time limit, a little over three minutes. Real hands may do worse than simulated ones | Squeeze strongly three times within 4 s, and open your hand after each squeeze. If that does not help, take the object away or flip the red lever |
| Tendon still tight after a release | If a motor or a wire fails, one finger can stay pulled. The alarm sounds when the firmware sees this. If your hand moves during the release it may not see it, and then only a long tone sounds after about 4 s. It repeats if your hand had opened | If you hear the alarm or a long tone and your hand is open, flip the red lever |
| Easing off looks like opening | If you ease off by more than about half at once, the glove releases for some seconds and grips again only if you still squeeze. If your squeeze drops while the motors still pull, or gets very light, it also releases and waits for a new squeeze. Lifting two fingers for 0.8 s releases as well. You may drop the object | Ease off in small steps, and set delicate or dangerous objects down first |
| Object resting on two bands | A heavy object on two bands of an open hand looks like a grip, so the motors may close those fingers on it | Take the object away or flip the red lever |
| Two fingertip sensors failing while reading normally | The firmware cannot detect this | Only the red lever helps |
| Circuit errors | The copper matches the [schematic](pcb/rev3/README.md), and KiCad finds no electrical rule errors in it. Nobody who knows power electronics has reviewed it yet | Have it reviewed before ordering the board |
| Battery | The protection board and 3 A fuse are untested in this design | Charge with a LiPo balance charger set to 2S and 0.4 A, and stay in the room. Use a current-limited bench supply for the first power-up |
| Weak prints | Strength estimates assume good layer bonding. A poor print can break below its normal load | Proof-load every tendon |
| Sensor or battery faults | Most of these release the grip by design, so you may drop what you are holding | Do not hold anything that is dangerous to drop |

## Bench Testing

- Wear eye protection.
- Keep hanging weights within 5 cm of the floor.
- Keep hands and feet out from under them.
