# Development

How to change the design and keep the CAD, circuit board, firmware and documentation in step.

## Setup

| Work on | Needs |
|---|---|
| Firmware and its tests | Python 3, nothing else |
| Simulations and pictures | `pip install mujoco numpy scipy matplotlib pillow gmsh pyvista scikit-fem pyamg` |
| Circuit simulation | [ngspice](https://ngspice.sourceforge.io/) |
| Circuit board | [KiCad 8](https://www.kicad.org/) and Python with NumPy, SciPy and Pillow |
| CAD | The STEP files open in any CAD program. The source in `cad/source/` needs 3D Builds |

## Checks

| After a change to | Run |
|---|---|
| Firmware | The [tests](../firmware/README.md#running-the-tests). Add one for any new behavior |
| CAD | `python tools/export_build_docs.py`, then update the steps it lists. Export the changed print files again |
| Circuit board | The [board checks](../pcb/README.md#editing-the-board) |
| Anything that shows in a picture | The script behind it, see [Pictures](../analysis/README.md#pictures) |

## Conventions

- **Evidence.** Simulated, calculated and measured results are kept apart, and every number says where it comes from.
- **Pictures.** Every picture is the result of a simulation in MuJoCo, scikit-fem or ngspice, drawn by a script in [`analysis/`](../analysis/README.md) in the shared style of `analysis/studio.py`: one font, one background, one light, and one meaning for each color.
- **Terms.** The documentation uses the words of the [glossary](README.md#glossary).

## Recording a Measurement

Three numbers decide how well the glove works: the friction of a tendon in its housing ([step 18](assembly.md#step-18-make-and-squeeze-the-housings)), the load that one unpowered motor holds ([step 23](assembly.md#step-23-test-what-one-motor-holds)), and the result of the release test ([steps 19 to 22](assembly.md#step-19-put-the-release-test-together)).

For each measurement, record:

- Date and setup, with a photo
- The pass mark set before the test
- The raw readings, including failures
- The parts used, with the seller
