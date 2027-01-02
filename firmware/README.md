# Firmware

MicroPython firmware for the Raspberry Pi Pico 2. It reads eight force sensors, winds four tendons, lets the gears of the motors hold them, and pays them out again.

> [!WARNING]
> **Tested only on a PC with simulated hardware.** The protections described here are intended to stop the motors when something goes wrong. This has not been shown on a real glove. Have a qualified person check the finished device before anyone wears it, and keep the red lever within reach of your other hand at all times. It is the only emergency release.

- [Files](#files)
- [Flashing the Pico](#flashing-the-pico)
- [Serial Commands](#serial-commands)
- [Using the Glove](#using-the-glove)
- [Load Limits](#load-limits)
- [Alarms](#alarms)
- [Troubleshooting](#troubleshooting)
- [Fault Handling](#fault-handling)
- [Configuration](#configuration)
- [Hardware Requirements](#hardware-requirements)
- [Bench Tests](#bench-tests)
- [Running the Tests](#running-the-tests)
- [Known Issues](#known-issues)
- [References](#references)

## Files

| File | What it does |
|---|---|
| `config.py` | Every pin, level and number. The only file you should need to edit |
| `settings_check.py` | Looks for impossible settings before anything can move, and holds the hard ceilings |
| `sensing.py` | Turns raw readings into newtons and volts, and spots bad ones |
| `motors.py` | The only place that switches motors on, and the limits they obey |
| `controller.py` | Decides what the glove does. Never touches a pin itself |
| `calibrate.py` | Measures three settings, for the commands `measure` and `cycle` |
| `hardware_pico.py` | Thin layer that touches the Pico's pins |
| `main.py` | Runs by itself when the Pico gets power |
| `tests/` | Simulated hardware and tests for a PC. Not needed on the Pico |

The settings, the console and the code call a tendon a `line`.

## Flashing the Pico

1. Unplug all four motors.
2. Hold **BOOTSEL** while plugging in USB. Copy MicroPython for the **Pico 2**, from [micropython.org](https://micropython.org), onto the drive that appears.
3. With Thonny, save the eight `.py` files from the table above to the Pico, with `main.py` last.
4. Reset the Pico and open the serial console. It should say OFF.

To edit the files again, press <kbd>Ctrl</kbd>+<kbd>C</kbd>. If the watchdog was running, the chip restarts first (into FAULT). Press <kbd>Ctrl</kbd>+<kbd>C</kbd> again.

## Serial Commands

| Mode | Commands |
|---|---|
| Normal | `start` `release` `confirm` `reset` `status` `sensors` `log` `stream` |
| Bench | `bench 1` to `bench 4`, then `low` `full` `measure` `cycle` `moved` `trim` `out` `freeze` `off` |

`stream` prints the forces, your estimated squeeze, the help and the battery as a table, five lines a second, until you type it again. Copy it from the console into a `.csv` file to plot a grip.

`trim 3` pays out 3 mm of the chosen tendon, `trim -3` winds 3 mm in, and the tendon starts from there from now on. Use it when a tendon has become a little too short or too long. No knot has to be tied again.

`GRIP_ENABLED = False` in `config.py` refuses every start. Only bench mode can then turn a motor.

## Using the Glove

The glove has no buttons. The firmware reads the sensors to decide when to pull and when to release.

### Start

1. Put the glove on, **then** switch it on.
2. Keep your hand open. When nothing is wrong and every sensor has been relaxed for 2 s without a break, the glove beeps once (READY).

This automatic start happens only once each time the glove is switched on.

### Grip

Press with two or more fingers and squeeze steadily until the motors stop, about 6 s. A finger counts if its band, its fingertip or both press on the object. The motors start once the squeeze has settled, after 0.5 s at most.

The help adapts to your squeeze. The glove adds about half of what you press with yourself, so a light squeeze stays light and a firm one gets more help:

| You | The glove |
|---|---|
| Squeeze lightly, under about 4 N per finger | Adds nothing |
| Squeeze harder | Adds about half of your own squeeze, up to 12 N per finger |
| Press clearly harder on a held grip | Tightens to match |
| Ease off for about a second | Pays out a little tendon, until its help matches your squeeze again |
| Open your hand | Releases |

Ease off in small steps. If you ease off by more than about half, the glove cannot tell your hand from an opening one. It then releases completely, feels your squeeze again, and grips again by itself if you still press hard enough. For those seconds only your own hand holds the object. Each new grip counts toward the 10 grips between tendon checks.

### Release

Open your hand, or type `release`. In the PC tests the force is gone 1 to 2.5 s later. Any of these counts as an open hand:

- Nothing on the fingertips for 0.4 s (at most one still feels something).
- The average fingertip force falls below 40% of what it was, and below 2.5 N, for 0.4 s.
- Two fingertips that were pressing are off for 0.8 s, even if the object still presses the other two.
- The force has just fallen by most of what you pressed with, and the tendons' own pull could account for the rest.

**To let go for sure,** squeeze strongly three times within 4 s, and open your hand after each squeeze. This releases whatever the sensors feel. A strong squeeze raises the fingertip force by at least 4 N and by 70% of what it was. Walking or shifting a load does not reach that.

The firmware also releases when it cannot tell. In these cases it lets go completely and shows `letting go to feel your squeeze again`:

- While the motors pull, the fingertips feel less than 60% of what they felt before, for 0.2 s.
- Three fingers have fallen below 30% of their usual force for 0.4 s, whatever the fourth one shows.
- Your squeeze has been too light for any help (under 3.4 N per finger) for 0.6 s. If you eased off while the motors pulled, the rise after that counts as the tendons' doing.

While any of these signs shows, the motors stop winding. Otherwise the tendons would press on the fingertips and hide the open hand.

After these it grips again only when you open your hand first, or squeeze clearly harder again. What it still feels without that may be an object on an open hand.

During a release the firmware also watches whether each finger's force falls while its tendon is paid out:

- It goes on paying out while the force still falls, for up to 1.5 s longer than planned.
- If the force of a finger does not fall at all, its motor or a wire may be broken and the tendon still tight. The alarm sounds as soon as the hand is open.
- If a band still feels a push 4 s after a release, one long tone sounds. Most likely your hand is still holding on. If the hand had opened, the tone repeats every 4 s until the push is gone. **If your hand is open, flip the red lever.**

In a finger that presses with only its band or only its tip, both count together as the fingertip.

> [!IMPORTANT]
> - Lifting two fingers for 0.8 s drops the load.
> - Squeezing much harder during the pull and then relaxing can count as a release. Squeeze steadily until the motors stop.
> - Lifting the fingertips off the object during a grip can count as an open hand.
> - If the squeeze drops while the motors still pull, the glove lets go. Squeeze again for help.
> - An open hand can still go unnoticed if an object keeps pulling on the fingers. Squeeze strongly three times as described above, take the object away, or flip the red lever.
> - A heavy object that rests on two bands of an open hand looks like a grip. The motors may then close those fingers on it.

To release, the motors unwind the tendons at once. They do not pull first, so the squeeze does not grow.

### Slipping Tendons

Between pulls the motors are off and only their gears hold the tendons. If a band loses more than 3 N for 0.3 s and the fingertips do not explain it, the firmware treats the tendon as slipping and pulls it back to the force it had. It does this up to 20 times in one grip (`SLIP_TRIES`), then stops and warns, because the load is too heavy for the gears.

### Sleep and Rest

- **Sleep:** After 5 minutes without a grip the glove goes to sleep (OFF) without a sound. Three quick squeezes of the fingertips within 5 s wake it, with the same beep.
- **Hold limit:** After 3 minutes the glove warns, and 20 s later it releases. Two quick squeezes keep the hold. This is accepted twice.
- **Motor rest:** After many quick grips the firmware refuses the next one until the motors have rested, so that a grip never stops halfway.

> [!WARNING]
> Switch the glove off before taking it off. While it is READY, anything that presses two bands or fingertips starts a pull, including a sleeve, a bag or your other hand.

### States

| State | Motors | Exits when |
|---|---|---|
| OFF | Off, drivers asleep | Automatically **once** after switching on. After that, only by three squeezes |
| READY | Off | Two or more fingers press |
| CLOSING | Winding, with more force the harder the fingers press. Paying out in short steps when you ease off | Each finger reaches its own target or limit |
| HOLDING | Off, gears hold. Short pulls if a tendon slips | The hand opens. Pressing clearly harder tightens the grip, and easing off loosens it |
| RELEASING | Paying out | READY. OFF after a typed release, a hold that was too long or a low battery. FAULT after a fault or a failed release |
| FAULT | Off | Tries to release (as in RELEASING) if the hand is still held. A new grip needs the power switched off and on, or a typed `reset` and a start |

### Automatic Start Rules

| Event | Result |
|---|---|
| Switched on, nothing wrong, hand open for 2 s | READY, once |
| Switched on while something presses a sensor | Waits until all sensors are relaxed for 2 s |
| Switched on with a bad sensor, or a low battery | OFF, even after it recovers. Squeeze three times, or switch off and on |
| Red lever up | The whole glove is off. Folding the lever down switches it on again |
| Hand opened after a grip | READY. The next press grips again |
| Asleep, typed release, held too long, or low battery | OFF. Squeeze three times if nothing is wrong |
| 10 grips | OFF. Check the tendon marks, then switch off and on |
| Any fault, program error or watchdog restart | FAULT. Switch off and on, or type `reset` and then squeeze three times |

## Load Limits

The motors unwind the tendons to release, so the load does not have to be lifted first. The limits come from what the gears hold.

- **Carry no more than 2 kg across all four fingers until you have measured the limit** in [bench test 3](#3-one-motor-with-a-weight). By rough estimate one tendon holds 3 to 4 kg before the gears turn, perhaps more with the 380:1 motors.
- **With the power off, nothing pulls a slipping tendon back.** A heavy load can then open your hand slowly.
- **Never grip anything fixed (a rail, a door handle, a strap), moving or overhead.** You cannot set these down, so you may not be able to get your hand out.

If a band still feels tight after a release, long tones sound and the console prints how much force is left. The firmware retries after about 1 s, twice, then about every 6 s for 2 minutes, waiting longer if the motors get warm. After that it retries only on request.

To recover, set the object down. To retry immediately, squeeze and open your hand. This waits only if the motors are too warm.

## Alarms

Listed with the most urgent first.

| Sound | Meaning | Action |
|---|---|---|
| Long tones with almost no gap | The glove tried to release, but a band still feels tight | Set the object down, or flip the red lever |
| Two short beeps every second | Fault, with nothing held as far as the glove can feel | Open your hand, then switch off and on |
| Half a second on, half off | Held for 3 minutes | Squeeze quickly twice, or the glove releases in 20 s |
| One chirp every 2 s (every 10 s when OFF) | Low battery | Set the object down and charge |
| One long tone (1 s), 4 s after a release. Every 4 s if the hand had opened | A band still feels a push: your hand still holds on, or a tendon is still tight | If your hand is open, flip the red lever |
| One short beep | Ready | Press with two fingers to grip |

> [!CAUTION]
> **A sudden power loss gives no warning.** If the switch, the fuse, a plug or the battery's own protection cuts the power, the Pico stops immediately. There is no sound and no release, and the gears can keep the tendons tight. Flip the red lever.
>
> If power returns, the glove starts in OFF and has forgotten the grip. **Squeeze once and open your hand.** If a band is still tight, the firmware finds the pull it needs and releases. It does not become READY while a sensor is still pressed.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| No beep after switching on | A sensor is pressed or bad, the battery is low, or `GRIP_ENABLED` is `False` | Open your hand and take everything off the sensors. Type `status` and `sensors`. After a repair, switch off and on |
| The glove stays OFF after a while | It went to sleep after 5 minutes, or reached 10 grips | Squeeze three times quickly. After 10 grips, check the tendon marks and switch off and on |
| Pressing does nothing | Only one finger presses, or the motors are resting after many quick grips | Press with two or more fingers, or wait |
| A motor runs backward | Its two leads or pins are swapped | Swap its two numbers in `MOTOR_PINS` |
| The motor supply reads 0 V | The red lever is up, or the CUT-OFF wire is missing | Fold the lever down, or see [Wiring](../docs/wiring.md#connectors) |
| The glove releases while you still hold on | You eased off by more than about half at once, lifted the fingertips, or swapped the two sensor types | Ease off in smaller steps. Check that the 2 kg sensors are on the fingertips |
| The glove holds but adds nothing | Your squeeze is under `HELP_FROM_N`, or the console says `open your hand once for more help` | Press harder, or open your hand and grip again |
| It pulls one tendon tight again and again, then warns | The load is too heavy for the gears | Set the object down |
| Long tones after a release | A band still feels tight | Set the object down, or flip the red lever |

## Fault Handling

Every fault ends the grip, and no fault leads to a new one. A new grip needs the power switch, or a typed reset followed by a deliberate start.

| Fault | Motors | Hand |
|---|---|---|
| Low battery (6.0 to 6.6 V), wrong battery reading, one or more bad sensors, fingers that disagree, or a failed release | Help to release once more, within all their limits, then off | Released |
| Driver fault, motor supply missing, battery under 6.0 V, slow loop, program error, watchdog restart, or force that rises while paying out | Off until a reset | **The tendons stay tight.** Nothing unwinds them |

In the second case, flip the red lever. If the cause is gone, you can also switch off and on, squeeze once and open your hand.

To reset after a fault, switch off and on or type `reset`. If USB is connected, unplug it too, or the Pico stays on.

Details:

- **Broken band sensor:** That finger gets its last pull and then one harder try, because nothing can feel whether it came free. The console says which finger to check.
- **`FAULT_LOCK = "release"`** (default) releases automatically after the first kind of fault. A held load may drop. This is the default because a dropped load is usually the smaller harm.
- **`FAULT_LOCK = "hold"`** keeps the grip until you open your hand or flip the red lever.
- **Red lever:** It switches the whole glove off through the main switch's lead. If USB is connected, the Pico stays on and reports that the motor supply is gone.

### Low Battery

Voltage is measured with the motors off for half a second and averaged over about 2 s, so the dip during a pull does not count.

| Voltage | Result |
|---|---|
| Under 7.0 V at rest | Chirps. No start, no new grip, no tightening |
| Under 6.9 V at rest during a hold | Releases, at least 10 s after the chirps began |
| Under 6.6 V at any time | Fault. Releases at once using the motors |
| Under 6.0 V at any time | Too low to use the motors, so they stay off |

## Configuration

All settings are in `config.py`. Set the values marked `MEASURE` for your own build.

| Setting | How to set it |
|---|---|
| `BATTERY_DIVIDER`, `MOTOR_SUPPLY_DIVIDER` | Compare `status` with a multimeter |
| `PALM_GAIN`, `TIP_GAIN` | Put a known weight on each sensor (100 g is 0.98 N). New gain = old gain × true force / force shown by `sensors` |
| `WIND_CREDIT` | One number for each motor, from the command `cycle`. See [bench test 2](#2-one-motor-no-tendon) |
| `RATCHET` | `False` for the current glove. `True` runs the older one with ratchets and a servo |
| `SLIP_N`, `SLIP_MS`, `SLIP_TRIES` | When a tendon counts as slipping, and how often it is pulled back. Set `SLIP_N` to clearly more than the normal variation in a band's reading |
| `LINE_SHOWS_N` | How much more a band must rise than the fingertip explains before the tendon counts as tight |
| `LET_GO_SHARE`, `LET_GO_BELOW_N`, `LET_GO_TWO_MS` | See [bench test 4](#4-dummy-hand) |
| `DROP_MS`, `LET_GO_THREE`, `FAINT_N`, `FAINT_MS` | When the glove lets go because your hand may have opened. See [Release](#release) |
| `PULL_EASED` | While the motors pull, a finger that falls below this share of its squeeze counts as eased |
| `JUMP_N` | A sensor that rises this much more than the others within 20 ms is ignored when the firmware looks for an open hand |
| `FALL_MS`, `FALL_N` | How the firmware sees in a release that a tendon still gives. `FALL_N` must be clearly more than the noise of a sensor |
| `DOUBT_MS` | How long a band may feel a push after a release before the long tone, and how often it repeats |
| `SQUEEZES_TO_LET_GO`, `STRONG_RISE_N`, `STRONG_SHARE`, `STRONG_FALL`, `STRONG_WINDOW_MS` | The strong squeezes that always release: how many, how clear and how quick |
| `FEEL_AGAIN` | The least share of your hardest squeeze that starts a new grip after that |
| `FORCE_MAX_N` | The most help per finger. Start at 4. Raise it in small steps, only after every bench test has passed |
| `HELP_SHARE` | How much the glove adds for each newton of your own squeeze. 0.5 by default, 1.0 at most. 0.75 adds 6 to 14 N more on handles of 50 to 70 mm at a firm squeeze in the [simulation](../analysis/grip-sim/README.md#adaptive-help), but light squeezes grow more too |
| `HELP_FROM_N`, `DEADBAND_N` | How hard you must squeeze before the glove helps, and before it notices a press |
| `EASE_BELOW`, `EASE_MS` | How far and how long your squeeze must drop before the glove eases off |
| `EASE_LEAST` | The furthest the glove eases in one go. Below this it releases and feels your squeeze again |
| `EASE_DUTY`, `EASE_PHASE_MS`, `EASE_FALL_N_PER_S`, `EASE_OPENS` | How the glove pays out while easing, and when it takes the hand for an open one. See [bench test 4](#4-dummy-hand) |
| `MOTOR_PINS` | If a motor runs backward, swap its two numbers |
| `TIP_ALONE`, `PULL_TIME_MS`, `EVEN_OUT_MS` | See [Fingers That Press Unevenly](#fingers-that-press-unevenly) |
| `TIP_FROM_LINE`, `PALM_N_PER_VOLT` | **The supplied values are guesses, and release depends on the first.** See [bench test 4](#4-dummy-hand) |

> [!WARNING]
> The bands use the 5 kg sensor and the fingertips use the 2 kg sensor. Label them and never swap them. A 5 kg sensor under a fingertip feels nothing below about 1.5 N, so the glove would release. A band that reads too low makes its motor pull harder than requested.

### Grip Force

Each band feels your own squeeze and the tendon together. While the tendon is still slack, the firmware records what your squeeze alone does and subtracts it. The rest is what the glove adds.

- **`HELP_SHARE`** sets the help. The target is half of your own squeeze, which is band and fingertip together, averaged over the four fingers. One finger that presses much harder than the others counts for at most twice the second-hardest.
- **`HELP_FROM_N`** (4 N per finger) is the least squeeze that gets help.
- **`FORCE_MAX_N`** is the most the firmware tries to **add** at each band, however hard you squeeze.
- **`TOTAL_MAX_N`** (90 N) limits your squeeze and the glove together. A motor stops when its finger feels this much. It is high on purpose, so that a hard squeeze still gets help.
- **Motor voltage** is also limited, to 1.25 times what the target should need, whatever the bands read. There is no margin when tightening a held grip.
- **The target can only fall while a motor pulls on something.** The tendon also presses your fingertips, and this must not request more pull.

With the default settings the help stops growing once your own squeeze reaches 24 N per finger (`FORCE_MAX_N` / `HELP_SHARE`). With `FORCE_MAX_N = 4` that point comes at 8 N. Values above 12 add little, because the motors reach their own limit, and the tendons then press harder on the backs of the fingers.

In the [grip simulation](../analysis/grip-sim/README.md#adaptive-help), with greased tendons and the knuckles held steady:

| Your own squeeze on a 40 mm handle | With the glove | Times |
|---|---|---|
| 26 N | 29 N | 1.11 |
| 36 N | 52 N | 1.44 |
| 54 N | 75 N | 1.39 |
| 84 N | 130 N | 1.54 |
| 136 N | 181 N | 1.33 |
| 200 N | 223 N | 1.12 |

#### Fingers That Press Unevenly

A handle deep in the hand presses the bands and not the fingertips. A thick one does the opposite. While the tendons pull, the force also moves between them and from finger to finger. A finger that carries nearly everything on one sensor is therefore judged by both added together (`TIP_ALONE`).

In such a finger the tendon cannot be told apart from your own squeeze, so the firmware goes by the motor: it applies the voltage that makes the target force (`PALM_N_PER_VOLT`) for `PULL_TIME_MS`. When every finger is done, these fingers are pulled once more together for `EVEN_OUT_MS`, because one tendon can go slack while the other fingers still close.

For a small target such a finger stops as soon as its push has grown by the target, so that a light grip is not squeezed hard.

Force per finger in the PC model, with bands and fingertips feeling your squeeze equally:

| Fingertip press | Own squeeze, band and tip | Target | Added | Total compared with your own |
|---|---|---|---|---|
| 1.5 N | 3 N | – | 0 N | 1.00 times |
| 2 N | 4 N | 2 N | 1.6 N | 1.39 times |
| 4 N | 8 N | 4 N | 3.5 N | 1.44 times |
| 6 N | 12 N | 6 N | 5.5 N | 1.46 times |
| 8 N | 16 N | 8 N | 7.5 N | 1.47 times |
| 10 N | 20 N | 10 N | 9.5 N | 1.48 times |
| 14 N | 28 N | 12 N | 11.5 N | 1.41 times |
| 20 N | 40 N | 12 N | 11.5 N | 1.29 times |

## Hardware Requirements

The default `config.py` matches the circuit board in [`pcb/`](../pcb/README.md). See [Wiring](../docs/wiring.md) for the full pinout.

| Function | Pins |
|---|---|
| Motors 1 to 4 (index, middle, ring, little) | GP2 to GP9 |
| Both nSLEEP | GP10 |
| Multiplexer select | GP12 to GP15 |
| Buzzer | GP18 |
| Both nFAULT | GP19 |
| Multiplexer signal | GP26 |
| Battery divider, 100k/33k | GP27 |
| Motor supply divider, 100k/33k | GP28 |
| Free | GP11, GP16, GP17 |

- Each sensor connects 3.3 V to its channel, with 10 kΩ from the channel to ground and 220 kΩ across the sensor.
- Channels 0 to 3 are the palm-side band sensors and 4 to 7 are the fingertips, in the order index, middle, ring, little. Check this order on your build.
- If you leave out the buzzer, nFAULT, a divider or the sensor resistors, set that entry to `None`.

### Required Before a Hand Goes In

All of these except tendon position sensing are covered in the [assembly guide](../docs/assembly.md).

| Part | Reason | Implementation |
|---|---|---|
| Power switch within reach of the other hand | Without buttons, it is the only reset that needs no cable | In the battery wire |
| Buzzer | The Pico's LED is hidden, so sound is the only sign that the glove is ready or in trouble | Small active buzzer on GP18. Use a transistor if it needs more than 4 mA |
| Motor supply sensing | The firmware cannot otherwise know that the motors have no power, and may continue when it returns | Second divider on the motor supply, on GP28 |
| Resistor across each sensor | A broken wire looks the same as an unpressed sensor | 220 kΩ at the finger end of each (`SENSOR_PARALLEL_OHMS`) |
| nFAULT | The driver restarts by itself after overheating or overcurrent | Both FLT pins to GP19 |
| Pull-down on nSLEEP | The Pololu carrier board pulls it high, so the drivers are awake while the Pico starts | 1 kΩ from GP10 to ground |
| Tendon position sensing | The firmware only estimates how much tendon is wound. The error may grow by about 1 mm per grip | A magnet on each spool and four analog Hall sensors on spare multiplexer channels (needs new code). Until then, the glove stops every 10 grips for a check of the tendon marks |

The four fingertip sensors are **required**. Without buttons they are the only way to control the glove. If two of them fail while appearing healthy, only the red lever is left.

## Bench Tests

> [!CAUTION]
> **Do not skip ahead, and do not put a hand in the glove until all four tests have passed.** Clamp the pack down. Leave `GRIP_ENABLED = False` for tests 1 to 3.

### 1. No Motors Connected

Battery on.

- [ ] `status` shows the correct voltages. After 5 minutes, "slowest trip" is under 40 ms.
- [ ] `sensors`: pressing each sensor changes the right finger. Unplug one and short one.
- [ ] A multimeter reads 0 V on GP10 and all motor outputs, including while the Pico restarts.
- [ ] `bench 1`, then `low`, gives about 2 s of voltage at motor 1 only. Repeat for 2 to 4.
- [ ] `low`, then `freeze`: the voltage stops within about a quarter second. The Pico comes back in FAULT and stays there.
- [ ] With USB connected, flip the red lever, or take the magnet away from its switch. `status` shows that the motor supply is gone and `bench 1` is refused.

### 2. One Motor, No Tendon

- [ ] `bench 1`, then `low`: the tendon winds in. If it does not, swap the motor's pins.
- [ ] `out`: the motor turns back.
- [ ] Repeat `freeze` and the red lever with the motor turning.

**Measure the winding.** The motors do not measure how far they turn, so a wrong `WIND_CREDIT` moves the tendon's start with every grip: about 1 mm per grip for an error of 0.05.

1. Make a pen mark on the tendon where it leaves the collar. Nothing may hang on the tendon.
2. Type `bench 1`, then `cycle`. The motor winds in and pays out ten times, about 13 mm each time.
3. Measure how far the mark has moved. Type `moved 6` if it has come out by 6 mm, `moved -6` if it has gone in.
4. Copy the printed line into `config.py` and restart the Pico. Repeat the cycles: the mark must now move by less than 3 mm.

Repeat this for each motor. Use `trim` to bring the mark back to the collar.

**Low battery check.** Replace the battery with a bench supply limited to 2 A and lower the voltage slowly.

- [ ] At 7.0 V the glove chirps and `status` says LOW.
- [ ] Under 6.6 V `bench 1` is refused.
- [ ] The displayed voltages match a multimeter.

### 3. One Motor With a Weight

Use the loads in the assembly guide, starting at 1 kg. Repeat for each motor.

1. Run `low`, then `out`, ten times. For the tuning step use `full`, which is the strongest pull the grip can ever request.
2. Leave the weight hanging and use the red lever, with power on and with power off.
3. Find the holding limit. Type `full`, switch off, and add weight to the hanging tendon in small steps, ten minutes each.
4. Write down the heaviest load that did not slip and divide it by 1.5. **Never carry more than that.**

### 4. Dummy Hand

Start with a dummy finger: two hinged sticks with the ring, band and sensors. Set `GRIP_ENABLED = True` and `FORCE_MAX_N = 4`.

**Calibrate the tendon's effect on the sensors.** The firmware recognizes an open hand with these two numbers, so do not skip this.

1. Press the dummy's fingertips and bands on an object with a resting weight. It must not move.
2. Type `bench 1`, then `measure`. The motor takes up the slack, pulls gently for up to 3 s and pays the tendon out again.
3. Repeat with `bench 2` to `bench 4`. After each one the console prints both settings from all motors measured so far.
4. Copy the last two lines into `config.py`: `PALM_N_PER_VOLT`, the highest of the four, and `TIP_FROM_LINE`, the highest of the four plus 0.1.

If it says `not measured`, the reason follows. Repeat this each time you raise `FORCE_MAX_N`.

**Tune the easing.** Hold a grip with a steady weight on the fingertips, then take about half of the weight away for 3 s.

- The motors must pay out in short steps. If the tendons do not move, raise `EASE_DUTY` by 0.05 at a time, to 0.5 at most.
- The console must show the help falling, and the grip must hold. If it shows `letting go to feel your squeeze again` on most tries, raise `EASE_OPENS` a little, to 0.5 at most.
- Then take all of the weight away while the motors pay out. The dummy must be released. If it is not, lower `EASE_OPENS`.

**Run the grip tests.** Grip and release 50 times. Then unplug a sensor, short a sensor and flip the red lever while the dummy closes, holds and releases. Hold for 4 minutes.

| Test | Pass |
|---|---|
| Bad sensor. Repeat for each of the eight sensors, and with a band sensor on the finger that carries the load | The dummy is released within about 5 s, then the motors stay off |
| Red lever | The motors stop and stay stopped. After the lever is folded back down, nothing moves until the hand has been open for 2 s and presses again |
| Low battery, from a bench supply during a hold: slowly from 7.2 V to 6.9 V | Chirps first, then releases |
| Low battery: quickly to 6.4 V | Releases at once |
| Low battery: to 5.8 V | The motors stay off, with long tones. Free the dummy with the red lever |
| Too heavy: hang more on the held tendon than it holds | The tendon may creep out and is pulled back a few times. It still releases when the hand opens. Repeat, this time using the red lever under full load |
| Power cut during a hold | No sound. Use the red lever. Repeat, but switch back on, squeeze once and open |
| Switched on with an object already pressed | No beep, no motor. One beep about 2 s after the object is removed |
| Switched on with a sensor unplugged | No beep |
| Hand opened during the pull, just after the motors stop, and after a minute | Releases every time |
| Object still presses two fingertips after the hand opens | Releases |
| Grip shifted, relaxed slightly, or one finger lifted | Holds. Adjust the `LET_GO_...` settings if needed |
| Squeeze eased to about half for 3 s | Holds with less pull. A short release followed by a new grip is also a pass |
| Squeeze eased to almost nothing for 3 s, then opened | Released, and stays released |
| Hand opened while the motors ease off, 20 tries, quickly and slowly | Releases every time |

After all tests pass, have a qualified person check the device before anyone wears it.

## Running the Tests

The tests need only Python 3. Run them from this folder:

```bash
python -m unittest discover -s tests -p "test_[abfgopw]*.py"  # main tests, about 7 minutes
python -m unittest discover -s tests -p "test_random.py"   # randomized, 10 minutes or more
python tests/break_it.py 1                                 # mutation tests, parts 1 to 8, 10 minutes or more each
```

`break_it.py` breaks a copy of the code and expects a test to fail. `test_findings.py` covers the ways in which a hand could stay clamped, `test_gearbox.py` covers slipping tendons, swapped motor leads and the red lever, `test_adaptive.py` covers the help that follows your squeeze, `test_bench.py` covers the commands `measure`, `cycle`, `trim` and `stream`, `test_openings.py` covers open hands that were once missed, tendons that stay tight and the strong squeezes, and `test_whole_push.py` covers fingers that press with only the band or only the fingertip.

The tests run as `config.py` says, without a ratchet. A few that are only about the older glove switch the ratchet on themselves. Set `GLOVE_RATCHET=1` to run all of them that way.

The simulated hardware cannot show real forces, friction, heat, electrical noise, timing on the Pico, brown-outs, or how a wearer behaves. Some numbers in it are estimates: the gears of a stopped motor hold 36 N and then let the tendon creep out, and a motor pulls 37 N at most.

## Known Issues

- **Closing is slow,** about 6 s in the [grip simulation](../analysis/grip-sim/README.md). The motors first have to wind in the slack that the closing fingers leave.
- **Most of the gain needs steady knuckles.** The tendons bend only the middle joints. On a 40 mm handle, 8 to 15 N is then left instead of 20 to 46 N.
- **Easing off can release the grip.** In the simulation the glove kept hold in 30 of 36 tries when the wearer eased off to half the squeeze. In 14 of the 36 it released for a moment and gripped again.
- **An open hand can go unnoticed while an object pulls on two fingers.** This happened in 1 of 8,603 random sessions. The glove then holds on until its time limit, until the object is gone, or until you squeeze strongly three times.
- **The older glove can miss an open hand in more cases.** With `RATCHET = True` the firmware does not release to feel your squeeze again, because a ratchet may not come free at once.
- **A hand that moves during a release can hide a stuck tendon.** Then the alarm stays quiet, and only the one long tone asks you to check.
- **After easing, the help can stay too high.** Friction in the housings holds on to some of the pull, up to twice your own squeeze in the worst simulated case.
- **Fingers are not equal.** Some tendons end up with much less pull than others, because the fingers shift while the tendons tighten. The force sensors do not show it, because the object then presses harder on that finger. A longer final pull (`EVEN_OUT_MS` 2200) was simulated and not adopted: it took a second longer and made the glove let go more often. [Tendon position sensing](#required-before-a-hand-goes-in) would help.

## References

**TI DRV8833 datasheet, SLVSAR1E**

- Both inputs low lets the motor coast.
- One input high with PWM on the other drives and brakes ("slow decay"), so the motor gets duty × battery voltage. PWM on one input with the other low gives far less and is not used.
- nSLEEP low (under 0.5 V) turns the outputs off. The driver needs up to 1 ms to wake.
- The current limit is 0.2 V / sense resistor. With 1.2 Ω this is about 0.17 A, with 1.8 Ω about 0.11 A.
- After overcurrent, overheating or low supply, the driver restarts by itself.

**Pololu 2130 product page**

- nSLEEP is pulled high on the board.
- nFAULT is open-drain and needs a pull-up. The firmware uses the Pico's internal one.
- There is no current limit until the sense links are cut and resistors are fitted.
