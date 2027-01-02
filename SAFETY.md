# Safety

The glove pulls the fingers closed and holds them there, so the one thing that must always work is letting go. This page has every limit, check and precaution in one place. The other guides link here.

- [Operating Limits](#operating-limits)
- [Emergency Release](#emergency-release)
- [Before the First Use](#before-the-first-use)
- [During the Build](#during-the-build)
- [Bench Testing](#bench-testing)
- [Wearing the Glove](#wearing-the-glove)
- [Known Hazards](#known-hazards)

## Operating Limits

| Limit | Value |
|---|---|
| First load | 2 kg across all four fingers |
| Working load | Two thirds of the heaviest load the gears hold with the power off, from [bench 3](docs/assembly.md#bench-tests-with-weights) |
| Never exceed | 6 kg in total, 2 kg on the fingertips, or a quarter of either on one finger |

- **Do not lift 10 kg.** Between pulls only the gears in the motors hold the tendons, and a load that is too heavy slowly pulls them out.
- **Do not grip anything fixed, moving or overhead,** such as railings, door handles, dog leads or machines. You cannot set these down, so the object can pull the tendons out or keep your hand from opening.
- **Avoid swings and drops.** Either can double a load. Set heavy objects down before releasing.
- **Keep holds short.** A full pull presses hard enough to stop blood flow. Release right away if a finger turns pale, cold or numb.
- **Do not hold anything that is dangerous to drop.** Most faults release the grip by design.
- **Do not use the glove alone** or on a hand with reduced feeling.

## Emergency Release

If your hand is stuck:

1. **Put the object down.**
2. **Flip the red lever up** with your other hand. It is designed to loosen the grip, even with a dead battery, and to switch the glove off.
3. **If the hand is still stuck, cut the glove's white cord** on that finger with trauma shears, at the knot behind its ring.

The glove has no buttons, so the red lever is the only way out if the power or the firmware fails. A sudden power loss gives no sound, and the gears can keep the tendons tight.

The lever gives about 14 mm of slack by calculation. This should loosen the grip but will not open a finger fully. A tight fist stays partly closed. With the knuckles fully bent and the wrist bent forward there is less slack, and least for the index finger, so straighten the wrist first if you can. Housings that were cut too short also leave less, see [step 37](docs/assembly.md#step-37-cut-and-flare-the-four-housings).

## Before the First Use

Rely on a protection only after it has passed its bench test on your own glove. The design has been calculated and simulated, and its first prototype is in testing. Do not put a hand in the glove until all of the following are true:

- [ ] A qualified person has checked the design, and has inspected the finished glove, ideally an engineer and a hand therapist.
- [ ] The release test and the motor test have passed.
- [ ] Every bench test has passed, including the dummy hand tests and the red lever test on the dummy arm.
- [ ] A helper is next to you, with one hand on the red lever and trauma shears within reach. The helper knows the steps above.

Until then, only these may go on your body: the bare glove, calipers on your fingers, the empty pack base and box on their straps, rings and bands tried for fit, housings being measured, and knots being set. Do this with no battery in, the motor plugs disconnected and nothing pulling.

## During the Build

| Stage | Precaution |
|---|---|
| Ordering the board | Have the circuit reviewed by someone who knows power electronics. KiCad's checks show that the board matches its schematic, not that the circuit is right |
| Release test and motor test | Stop if either fails. The emergency release depends on the first, and the grip on the second |
| Release pins | A filed pin under 1.15 mm may let go by itself. One over 1.25 mm may not release |
| Load tests | Always use the load plate. Without it the tendon drags the sled against its thin end stops, which can break |
| Housings | One that is too short leaves the red lever too little slack to free the finger |
| Soldering the battery leads | The battery is always live. Work on a surface that cannot burn, wear eye protection, and finish one lead before touching the other. If you have not done this before, ask someone with experience |
| Battery | Never use one that is swollen, dented or punctured, and keep sharp edges away from it. Pull it out by its ribbon, not by the wires. Charge it off the arm with a LiPo balance charger set to 2S and 0.4 A, and stay in the room |
| First power-up | Use a bench supply limited to 2 A, not the battery |
| Sensors | Never swap the 5 kg and the 2 kg type. A 5 kg sensor on a fingertip cannot feel a light touch, so the glove would let go by itself, and a band that reads too low makes its motor pull too hard |
| Plugs | The four motor plugs are identical, and a swapped pair pulls the wrong finger. Fit no 2-pin socket at LID: a motor plugged in there would keep the glove switched on |
| Red lever | Never lift it with more than 1.6 kg at its end. A poor print can break there |
| Glue | Never glue a ring or band with a finger inside |

## Bench Testing

- Wear eye protection.
- Keep hanging weights within 5 cm of the floor.
- Keep hands and feet out from under them.
- Run the tests in order. Leave `GRIP_ENABLED = False` until the dummy hand.

## Wearing the Glove

- Put the glove on before switching it on, and switch it off before taking it off. Anything that presses two bands or fingertips starts a pull, including a sleeve, a bag or your other hand.
- Keep the red lever within reach of your other hand, with nothing over it.
- Start with an empty hand, the lowest `FORCE_MAX_N` and one motor plugged in at a time. Test the release first.
- Loosen the straps if your fingers tingle or turn pale. Stop if a joint is pushed past where it bends by itself, or if anything hurts.
- If the battery is hot, swollen or smoking, get the box off the arm first.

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
| Band pressure | At full pull the bands press harder than the comfort limit of 188 kPa | Start with a light grip, keep holds short, and stop if a finger hurts, goes numb or changes color |
| Circuit errors | The copper matches the [schematic](pcb/rev3/README.md), and KiCad finds no electrical rule errors in it. Nobody who knows power electronics has reviewed it yet | Have it reviewed before ordering the board |
| Battery protection | The protection board and 3 A fuse are first checked at power-up | Use a current-limited bench supply for the first power-up |
| Weak prints | Strength estimates assume good layer bonding. A poor print can break below its normal load. Repeated loading, screws and glue are not covered | Proof-load every tendon, and give the bead's seat in the soft ring a 4 kg pull test |
| Sensor or battery faults | Most of these release the grip by design, so you may drop what you are holding | Do not hold anything that is dangerous to drop |

If you find a way for the glove to trap or injure a hand, open an issue and put "Safety" first in the title.
