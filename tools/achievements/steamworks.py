#!/usr/bin/env python3
"""Writes the achievements as they are typed in on the Steamworks site: the table in docs/achievements.md, and with --out FOLDER also a .csv, a page to read and the pictures.
    python3 tools/achievements/steamworks.py [--out FOLDER]"""
import csv, json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LIST = json.loads((ROOT / "godot/data/achievements.json").read_text())
HEAD = ["API name", "Name", "Description", "Visibility", "Achieved icon", "Unachieved icon"]
rows = [[a["id"], a["name"], a["text"], "Spoiler" if a.get("hidden") else "Visible", a["id"] + ".png", a["id"] + "_locked.png"] for a in LIST]
table = "\n".join(["| " + " | ".join(HEAD) + " |", "|" + "---|" * len(HEAD)] + ["| " + " | ".join(r) + " |" for r in rows])

doc = ROOT / "docs/achievements.md"
text = doc.read_text()
a, b = "<!-- table -->\n", "\n<!-- /table -->"
doc.write_text(text[:text.index(a) + len(a)] + table + text[text.index(b):])

if "--out" in sys.argv:
    out = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    (out / "icons").mkdir(parents=True, exist_ok=True)
    with open(out / "Achievements for Steamworks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)
    (out / "Achievements for Steamworks.md").write_text("# Not Another Step: achievements for Steamworks\n\nThe pictures are in the icons folder, 256 by 256 pixels. \"Spoiler\" is Steam's word for hidden.\n\n" + table + "\n")
    for r in rows:
        for pic in r[4:]:
            shutil.copyfile(ROOT / "godot/ui/achievements" / pic, out / "icons" / pic)
