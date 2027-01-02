"""Export the parts list and check the assembly guide against the design.

Usage, from the repository root:

    python tools/export_build_docs.py                 # update bom/bom.csv, check docs/assembly.md
    python tools/export_build_docs.py --mark-synced   # after updating docs/assembly.md

Reads cad/source/build_it.tab.txt. Run it after replacing cad/source with a newer
copy of the design. bom/bom.csv is generated, so do not edit it by hand.

docs/assembly.md is written by hand. This script lists the steps that were added,
removed or changed in the design since the guide was last marked as synced.
"""
import csv
import hashlib
import json
import os
import re
import sys

# Bought parts that the design draws as solids, so its shopping list leaves them out.
# Quantities and part numbers are from the ordering steps in docs/assembly.md.
DRAWN = (
    (4, "N20 gearmotor, 380:1, 6 V, LP (low power), 36 rpm, by E-S Motor", "RobotShop, price not confirmed; or Pololu 4790. Winding should measure about 17 ohm"),
    (1, "Raspberry Pi Pico 2, SC1631", "DigiKey"),
    (1, "Glass reed switch, normally open, 10 mm long, Littelfuse MDSR-10 type", "DigiKey. Lies in the pack lid"),
    (1, "Neodymium magnet, 3 x 1 mm, round", "AliExpress. Glued into the red lever; not a bigger one"),
    (1, "2S 450 mAh LiPo battery, 56 x 31 x 11 mm", "AliExpress 1005012783396389"),
    (8, "Force sensor, DF9-40", "AliExpress 32963251918. Four 5 kg (bands), four 2 kg (fingertips); order ten"),
    (4, "Close-wound spring, 3 x 300 mm, 0.5 mm wire", "AliExpress 1005012759172799. Cable housings"),
    (4, "Hardened pin, 2.5 x 20 mm", "Spool front pin. DIN 6325 or ISO 8734, not soft stainless"),
    (4, "Hardened pin, 2 x 14 mm", "Cross pin"),
    (4, "Soft stainless pin, 2.5 x 10 mm", "AliExpress 1005013137229256. Filed into trip pins"),
    (1, "XT30 plug pair", "Battery connection"),
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNCED = os.path.join(ROOT, "tools", "assembly_synced.json")


def read(name):
    with open(os.path.join(ROOT, "cad", "source", name), encoding="utf8") as f:
        return f.read()


def param(part, name):
    return re.search(r"param %s: length = ([\d.]+)" % name, read(part)).group(1)


def values():
    """Sizes that the design's text takes from the model."""
    out = {}
    main = read("main.asm.txt")
    for finger in ("index", "middle", "ring", "little"):
        w, h = re.search(r"use %s_ring = .*?finger_w: ([\d.]+), finger_h: ([\d.]+)"
                         % finger, main).groups()
        out[finger + "_ring.finger_w"], out[finger + "_ring.finger_h"] = w, h
    for size in ("length", "width", "thick"):
        out["ctrl_bat_foam." + size] = param("ctrl_bat_foam.part.txt", size) + " mm"
    # Filament: the sliced weights in bom/printed-parts.csv, for the glove itself.
    with open(os.path.join(ROOT, "bom", "printed-parts.csv"), encoding="utf-8-sig", newline="") as f:
        parts = [p for p in csv.DictReader(f) if "bench test" not in p["part"]]
    for key, plastic in (("pack.base.grams", "PETG"), ("4 * pack.index.spool.grams", "PC"),
                         ("hand_p1_ring.grams", "TPU")):
        out[key] = "%.0f g" % sum(int(p["quantity"]) * float(p["grams each"]) for p in parts
                                  if p["material"].startswith(plastic))
    return out


def main():
    guide, known = json.loads(read("build_it.tab.txt")), values()

    def fill(text):
        def one(match):
            key = match.group(1).split(" as ")[0]
            key = key if key in known else key.split(" + ")[0]
            return known.get(key, "[amount from your slicer]")
        return re.sub(r"\{([^{}]+)\}", one, text)

    with open(os.path.join(ROOT, "bom", "bom.csv"), "w", encoding="utf-8-sig",
              newline="") as f:
        rows = csv.writer(f)
        rows.writerow(("item", "quantity used", "part", "notes"))
        listed = [(b.get("count", ""), b["name"], fill(b.get("note", ""))) for b in guide["buy"]]
        for i, row in enumerate(list(DRAWN) + listed, 1):
            rows.writerow((i,) + row)

    steps = guide["before"] + guide["steps"]
    print("bom/bom.csv: %d parts" % (len(DRAWN) + len(guide["buy"])))
    check_guide([(s["title"], fill(s.get("note", ""))) for s in steps], "--mark-synced" in sys.argv)


def check_guide(steps, mark):
    """Compare the design's steps with docs/assembly.md and the last synced version."""
    with open(os.path.join(ROOT, "docs", "assembly.md"), encoding="utf8") as f:
        found = re.findall(r"^### Step (\d+): (.+)$", f.read(), re.M)
    # The guide says "tendon" where the design says "line".
    written = [(n, title.replace("tendon", "line")) for n, title in found]
    expected = [(str(i), title) for i, (title, _) in enumerate(steps, 1)]
    problems = ["in the design but not in the guide: %s. %s" % s for s in expected if s not in written]
    problems += ["in the guide but not in the design: %s. %s" % s for s in written if s not in expected]
    now = {title: hashlib.sha256(note.encode("utf8")).hexdigest()[:16] for title, note in steps}
    if mark and not problems:
        with open(SYNCED, "w", encoding="utf8", newline="\n") as f:
            json.dump(now, f, indent=1, ensure_ascii=False)
            f.write("\n")
    synced = {}
    if os.path.exists(SYNCED):
        with open(SYNCED, encoding="utf8") as f:
            synced = json.load(f)
    problems += ["changed in the design: %d. %s" % (i, title)
                 for i, (title, _) in enumerate(steps, 1) if synced.get(title) != now[title]]
    print("docs/assembly.md: %d steps, %s" % (len(written), "up to date" if not problems else "needs updating"))
    for p in problems:
        print("  - " + p)


if __name__ == "__main__":
    main()
