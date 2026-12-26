# Unit models made in Blender

Each unit is one Python script in `units/` built on `kit.py`. A script models the unit from shaped parts, paints
it (the bake turns flat colours into a hand-painted texture with the lighting painted in, the Warcraft 3 look), binds
the parts to a skeleton, keys four actions and exports `assets/units/<slug>.glb`. `units/fallen_lancer.py` is the
finished example and the quality bar: read it first.

Run one: `cd tools/blender && timeout 900 /home/claude/bl/bin/python units/<slug>.py`
(Blender 5 as a Python module, `pip install bpy`, in the venv at /home/claude/bl here.) It prints a `UNIT {...}`
line with the triangle count and a `REVIEW` path: `/tmp/blendwork/<slug>/review.png` shows four turnaround views,
the battle camera's view (50 degrees up, from the side), then six frames each of walk, attack and die (and ability,
where the unit has one).
It also writes `assets/units/previews/<slug>_strips.jpg` and `<slug>.jpg` for the viewer page.
To view it, serve the repository over http (`python3 -m http.server`) and open `tools/model-viewer.html?unit=<slug>`.

## In the game
The battles draw the light copies in `assets/units/lod/` (see `godot/battle/battle_units.gd`). After building or changing a
unit, make its light copy and check it: `cd tools/blender && timeout 900 /home/claude/bl/bin/python lod.py <slug> --sheet`
(the sheet, full above light from the battle camera, goes to `/tmp/blendwork/lod_sheet_0.png`), then
`godot/tests/unit_models_test.gd`. The frame on which the attack's blow lands (or the arrow or shot leaves) is listed per unit
in `HIT` in `godot/battle/battle_units.gd` for the Classic units: keep it in step with the unit's `act_attack`. Shots leave from a bone named
`arrow`, `load`, `flash`, `barrel` or `tip`. Sizes on the lane follow the heights below (1 m = 1.2 world units).

## Race parts (races.py)
Every unit of a faction must read as its race at a glance on a phone, from silhouette, skin, face and armour, never
from cloth colour (the team colour is the only cloth tint). `races.py` holds the shared parts so a faction speaks one
language: elves (`elf_face`, `elf_ears`, `elf_hair`, `elf_circlet`, `leaf_pauldron`: long swept ears that always show,
glowing eyes, long hair, leaf-cut armour), undead (`skull_head`, `ribcage`, `bone_hand`), demons (`horn`, `claws`,
`hoof_leg`, `tail`), dwarves (`dwarf_head`: big beard, nose, horned helm) and orcs (`orc_head`: heavy jaw, tusks).
Siege engines carry a crew of their race: `crew_bones` / `build_crew` add a small humanoid on prefixed bones (never
`foot_L`/`foot_R` or `head`, which the battle reads), and `crew_walk` / `crew_idle` / `crew_fall` pose it. `lod.py`
keeps crews and riders (its `KEEP` list) from being cut away in the light copies, and `lod_cut.py` every thin part.

## Conventions (kit.py has the details)
- Blender Z is up, the unit faces -Y (glTF +Z, like the game). The unit's own right side is -X.
- Feet on z = 0, sizes in metres. Rough heights to the top of the head: human soldier 1.8 to 1.9, dwarf 1.35,
  elf 1.9, orc 2.0, goblin 1.1, skeleton 1.7, brutes 3 to 4, flyers about 1.5 to 2.5 off the ground at rest with a
  wingspan of 2.5 to 4, siege engines about 2.5 m long.
- Every bone points +Y with roll 0, so a pose rotation is in armature axes about the bone's head:
  rx < 0 swings a limb forward, rx > 0 leans the spine or nods the head forward, ry > 0 swings a right-side (-X)
  limb outward and ry < 0 a left one, rz > 0 turns the right shoulder forward.
- Parts follow one bone each (rigid binding), so overlap plates and pads at the joints to hide the seams.
- Paint names map to a colour and a kind (metal, gold, stone, cloth, fabric, leather, wood, feather, skin, bone,
  fur, glow). `cloth` is the team colour: paint it near white (`#e9e5df`), the game tints it blue or red. Every unit
  needs some team cloth (a tabard, sash, banner, pennon, hood, shield field, saddle cloth, sail) so the two sides
  can be told apart. `glow` is drawn unlit; the game tints it with the element colour, so keep it pale too.
- Actions, all keyed from frame 0 at 24 fps, named exactly: `idle` (loop, about 2 s), `walk` (loop, in place, one
  stride cycle about 1 s; flyers fly in place), `attack` (once, about 1 s, the hit lands about 40% in), `die`
  (once, about 2 s, ends lying still or gone; scale parts to 0.01 to make them vanish).
- Seven units (Pikeman, Winterguard Knight, Paladin, Frost Wolf, Ironhide, Wyvern Rider, Dawn Cannon) have a fifth
  action, `ability` (once, 0.5 to 0.9 s): the body move of the unit's ability, which the battle plays when it fires.
  It starts and ends on the idle stance so it blends in and out; the review's last row shows it. `kit.py` has posing
  helpers for it: `reach` (put a fist on a point), `bone_point`, `apply_pose`, `leg_ik` and `stance` (feet planted
  while the hips move).
- Use `aims` in a pose for long weapons (spears, bows, staves, cannons) so they point where you want whatever the
  arms do.
- Budget: about 4,000 to 8,000 triangles for foot units, up to 10,000 for brutes, flyers and siege engines.
  The texture is 1024 square.

## What good looks like
- The silhouette reads at a glance from the battle camera, and the unit is clearly the same unit as in the
  browser demo's first drawings (`src/units3d.js` in git history, before 2026-12-22), only far better made.
- Chunky heroic proportions: big hands, feet, shoulders and weapons, a slightly big head.
- Shapes made from several overlapping pieces with trims, straps, rivets and layers, not single boxes.
- Animations with weight: anticipation before a strike, a fast hit, follow-through and recovery, a walk with bob
  and sway, a death that sells the fall.

## Three art sets
This folder builds the **Classic** set. The game shows **Ink Legend** (`tools/blender/ink/`, `docs/ink-legend.md`). The **Warband** set (Warcraft 3 style, bigger and more detailed, with a fifth
action `ability`) is built by `tools/blender/v2/` into `assets/units/v2/`; read `tools/blender/v2/ART.md` and
`docs/art-sets.md`. The game picks the set in Settings > Debug or with `--art=ink|warband|classic`.
