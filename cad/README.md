# CAD

The complete mechanical design, with every part, wire and tendon in place.

![The glove with its parts named](../media/overview.png)

*[Grip simulation](../analysis/grip-sim/README.md) in MuJoCo, 40 mm handle, all motors pulling.*

| File | Contents |
|---|---|
| `grip_glove_whole.zip` | Full assembly without the hand model, as a STEP file. Unzip it first (72 MB, slow to open) |
| `motor_box.step` | Motor pack |
| `electronics_box.step` | Electronics box |
| [`print/`](print/README.md) | Print files (STL) for every printed part, with rings and bands in up to five sizes |
| [`source/`](source/) | Editable design as text files. The main dimensions are the `param` lines. They need the 3D Builds CAD program, so other CAD programs cannot open them |

The files match the design as of 2 January 2027.

## Opening the STEP Files

The STEP files are intended for Onshape, SolidWorks, Fusion or FreeCAD. They contain geometry only, without joints or feature history, so parts will not move until you add mates.

## Source Naming

| Prefix | Belongs to |
|---|---|
| `pack_` | Motor pack |
| `n20_` | Gearmotor |
| `ctrl_` | Electronics box and circuit board |
| `hand_` | Rings, bands, guide, housings and tendons (`hand_line_`) |
| `sens_`, `fsr` | Force sensors and their wires |
| `skin_`, `arm` | Hand and arm model, for fit only |
| `test_` | Strength tests |

Files ending in `_print` are print versions with a foot that is removed afterward.

After changing a part in the source, export its print file again and replace it in [`print/`](print/README.md).

## Updating the Source

After copying in a newer `source/`, run this from the repository root:

```bash
python tools/export_build_docs.py
```

This updates [`bom/bom.csv`](../bom/bom.csv) and lists the steps in the [assembly guide](../docs/assembly.md) that no longer match the design.

## Adapting It to Your Hand

The rings and bands of the assembly fit one hand model. Measure your fingers as in [step 24](../docs/assembly.md#step-24-measure-each-finger-for-its-ring-and-band) and pick the nearest size from [`print/rings_and_bands.zip`](print/README.md#rings-and-bands).
