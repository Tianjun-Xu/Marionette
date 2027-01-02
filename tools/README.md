# Tools

| File | What it does |
|---|---|
| `export_build_docs.py` | Writes [`bom/bom.csv`](../bom/README.md) from the CAD source, and lists the steps of the [assembly guide](../docs/assembly.md) that no longer match the design |
| `assembly_synced.json` | The steps as they were when the guide was last marked as up to date |

Run from the repository root:

```bash
python tools/export_build_docs.py                 # after a change in cad/source/
python tools/export_build_docs.py --mark-synced   # after updating the assembly guide
```
