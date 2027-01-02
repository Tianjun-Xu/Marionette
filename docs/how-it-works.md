# How It Works

The glove bends the middle joint of each finger with a tendon that a small motor on the forearm winds in. This page follows the pull from the motor to the finger, and then the firmware that decides how hard to pull.

![The glove with its parts named](../media/overview.png)

*[Grip simulation](../analysis/grip-sim/README.md) in MuJoCo, 40 mm handle, all motors pulling.*

- [Tendon Path](#tendon-path)
- [Motor Pack](#motor-pack)
- [Electronics](#electronics)
- [Control](#control)
- [Limits](#limits)

## Tendon Path

![The fingers open, and closed on a handle](../media/fingers.png)

*[Grip simulation](../analysis/grip-sim/README.md) in MuJoCo with the glove's real parts on the hand.*

1. An N20 gearmotor turns a spool about as thick as a pencil. The spool winds in the tendon at about 32 N, and at up to 37 N.
2. The tendon leaves the pack inside a housing, which is a close-wound spring with a PTFE tube inside. It works like a bike brake cable, so wrist position has little effect on the pull.
3. The housing ends at a soft TPU ring near the base of the finger.
4. The tendon crosses over the back of a band on the middle segment and returns to the other side of the ring. It ends there in a bead and a knot.

Tightening the tendon bends the middle joint. The tendon is greased, because friction in the bends takes a large share of the pull.

## Motor Pack

![The open motor pack with its parts named](../media/motor_pack.png)

*[Motor pack simulation](../analysis/pack-sim/README.md) in MuJoCo at full pull. The lid and the release plate are left out.*

Each finger has a sled that carries its motor and spool. Between pulls the gears inside the motor hold the tendon. The sleds slide on rails because the housings need slack when the wrist and knuckles move. An elastic silicone cord returns each sled.

There are two ways to release:

| Release | What happens |
|---|---|
| **Normal** | The motors unwind the tendons when you open your hand |
| **Red lever** | The lever pulls one plate that lies across all four sleds and turns four small release levers. Each one frees the end of its housing, which slides back and lets the tendon go slack. A magnet in the lever moves away from a small switch in the lid, which switches the whole glove off |

![Motor pack before and after the red lever is flipped](../media/red_lever.png)

*The same simulation before and after the red lever is flipped.*

## Electronics

![Front and back of the circuit board, colored by motor current](../media/circuit_board.png)

*[Current simulation](../analysis/board-current/README.md) in scikit-fem with all four motors pulling.*

The box sits behind the motor pack and holds the battery and one custom board. The board carries the Pico 2, two motor driver chips, the sensor multiplexer, the battery protection and every plug. See [Circuit Board](../pcb/README.md) and [Wiring](wiring.md).

## Control

![Grip force and tendon pull while the wearer squeezes, eases off and opens the hand](../media/session.png)

*The glove's own firmware on the [simulated hand](../analysis/grip-sim/README.md#firmware) in MuJoCo, 40 mm handle. It takes a squeeze of 140 N to 189 N. When the wearer eases off to 82 N, 120 N are left with the glove, and the tendons are slack soon after the hand opens.*

| Phase | What the firmware does |
|---|---|
| **Wait** | Waits for two fingers to press, on their bands or their fingertips, and for the squeeze to settle |
| **Pull** | Works out how hard you squeeze yourself and aims to add half of that, up to 12 N per finger. Winds each finger until it reaches that force. At the end, fingers that press with only the band or only the tip are pulled once more together, so no tendon stays slack |
| **Hold** | Stops the motors and lets the gears hold. If a tendon slips, it is pulled tight again. If you press harder, the help grows with you |
| **Ease** | If you ease off for a second, pays out a little tendon until the help matches your squeeze again |
| **Release** | Pays the tendons out when you open your hand, or after three strong squeezes in a row |

Closing takes about 6 s in the simulation, most of it winding in slack.

### Adaptive Help

![Grip with and without the glove for three handles, and the force the glove adds](../media/adaptive_help.png)

*[Grip simulation](../analysis/grip-sim/README.md#adaptive-help) in MuJoCo with the glove's own firmware, knuckles held steady.*

The glove multiplies your squeeze instead of adding a fixed force. A light squeeze therefore stays light, and the same grip takes about a third less of your own force. Very light squeezes get no help, and the most it aims to add is 12 N per finger.

Each sensor feels your squeeze and the tendon together. The firmware records what your squeeze alone does while the tendon is still slack, and uses the two sensors on each finger to follow it afterwards.

While easing off, the firmware has to tell a hand that squeezes less from one that opens. It pays out in short steps and watches the bands in between. If you ease off by more than about half, or if it cannot tell, it releases, feels again, and grips again if you still squeeze.

The rule behind this is to let go when in doubt. If the squeeze drops while the motors still pull, or gets too light for any help, the glove releases and waits for a new squeeze, because an object that presses on an open hand can feel the same.

If a sensor breaks, the battery runs low or the control loop runs late, the firmware stops the motors and tries to release the grip where it can. See the [firmware README](../firmware/README.md) for every state, alarm and setting.

## Limits

- By rough estimate, the gears hold 3 to 4 kg on one tendon before they turn. [Step 23](assembly.md#step-23-test-what-one-motor-holds) measures it.
- Handles of about 40 mm and larger fit best. On thinner handles the rings touch each other first.
- Replace the tendons after about 500 grips. This number is an estimate.
