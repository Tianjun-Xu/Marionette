# Archive

Old versions, kept for reference.

The current files are in [`cad/`](../cad/README.md), [`docs/`](../docs/README.md) and [`pcb/`](../pcb/README.md).

| Folder or file | Contents |
|---|---|
| `2026-12-21-concept-page` | First 3D concept. Run `python -m http.server 8765` in the folder to view it |
| `2026-12-21-research` | Original research report and notes. The current versions are in [`docs/research`](../docs/research/README.md) |
| `2026-12-22-parts-list` | First parts list, with more detail on where each price came from |
| `2026-12-23-print-files` | First full set of print files |
| `2026-12-23-lock-test-kit` | Old lock test. Its steps file the pin to 1.4 mm, which is no longer correct. The current design needs 1.20 to 1.25 mm |
| `2026-12-23-README.md` | Previous README |
| `ratchet-version-2026-12-30` | CAD source of the version with ratchets, a servo and a cut-off switch. Use it only if the [motor test](../docs/assembly.md#step-23-test-what-one-motor-holds) shows that the gears do not hold. The firmware runs it with `RATCHET = True` in `config.py` |
