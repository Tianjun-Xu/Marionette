# Contributing

This is a research prototype that is being built and tested. Reports and corrections are welcome, whatever their size.

## Most Useful Contributions

1. **Bench measurements.** Three numbers decide how well the glove works, and measurements of them are still needed:
   - Tendon friction in its housing ([step 18](docs/assembly.md#step-18-make-and-squeeze-the-housings))
   - The load that one unpowered motor holds ([step 23](docs/assembly.md#step-23-test-what-one-motor-holds))
   - Whether the release test passes ([steps 19 to 22](docs/assembly.md#step-19-put-the-release-test-together))
2. **Build reports.** Say what was unclear, what did not fit and what you changed.
3. **Reviews of the circuit** by someone who knows power electronics.
4. **Fixes** to the firmware, CAD or documentation.

## Reporting a Measurement

Include:

- Date and setup, with a photo
- The pass mark you set before the test
- The raw readings, including failures
- Which parts you used, with the seller

## Before You Open a Pull Request

- Say what you changed and why.
- **Firmware:** run the [tests](firmware/README.md#running-the-tests). Add one for any new behavior.
- **CAD:** include the changed files from `cad/source/`, not only a STEP export. Then run `python tools/export_build_docs.py` and update the steps it lists.
- **Circuit board:** run the [board checks](pcb/README.md#editing-the-board).
- **Pictures:** use results of the simulations in [`analysis/`](analysis/README.md#pictures-in-the-documentation), not drawings. Run the script again after a change to the design.
- **Documentation:** use the terms in the [glossary](docs/README.md#glossary).

## Claims and Evidence

Keep simulated, calculated and measured results apart. If you add a number, say where it comes from. Do not describe a protection as proven unless it was tested on hardware, and say which test.

## Safety Issues

If you find a way for the glove to trap or injure a hand, open an issue and put "Safety" first in the title.
