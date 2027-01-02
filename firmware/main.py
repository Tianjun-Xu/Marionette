# main.py - the Pico runs this by itself when it gets power.

# First of all, before anything else can go wrong: every ordinary pin low.
# That keeps the drivers asleep and all eight motor inputs off, whichever pins
# config.py uses for them.
from machine import Pin


def all_pins_low():
    for number in range(23):
        Pin(number, Pin.OUT, value=0)


all_pins_low()


def run():
    import config
    import settings_check
    problems = settings_check.find_problems(config)
    if problems:
        import time
        while True:                  # nothing is set up, so nothing can move
            print("STOPPED. Fix config.py:")
            for line in problems:
                print("  " + line)
            time.sleep(5)

    from hardware_pico import Hardware
    from controller import Controller
    hw = Hardware(config)
    controller = Controller(hw, config)
    while True:
        controller.run_once()
        hw.wait_next_loop()


if __name__ == "__main__":
    try:
        run()
    finally:
        # Ctrl-C, or a mistake so bad that the program ended. If the watchdog
        # was running, the chip restarts a moment later, in FAULT.
        all_pins_low()
