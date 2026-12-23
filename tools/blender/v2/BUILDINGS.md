# Warband buildings: art direction

The 36 buildings and the tower get a Warband version (the Classic ones stay in
`godot/battle_ui/data/building_parts.json`, behind the same Classic/Warband switch). Evan asked for Warcraft 3 vibes ("go crazy with the art")
and, on Dec 18: "Buildings should look more distinct from each other and should look like the unit they produce".
Original art only: the feel of a hand-painted RTS base, never a copy of any real game's building.

Read `ART.md` (the Warband look and faction palettes), then `kit.py` and `buildings/_template.py`. Each building is
one script, `buildings/<id>.py`, built with the same kit as the units. Read what the Classic
building shows in `docs/building-models.md`, and its footprint and unit in `godot/data/game_data.json`.

## Every building
- **Shape and origin.** Every building covers its own shape, made of whole tiles (Evan, 2026-12-21: "I want the
  buildings to have more interesting shapes"): the `shape` rows in `godot/data/game_data.json`, back row first, front row last.
  `buildings/shape.py` reads it: `T = Shape(ID)`, then `T.at(col, row)` is the middle of a tile, `T.rect(col, row)` its
  usable part, `T.floor(u, 'earth')` a ground slab. 1 Blender metre = 1 tile at every size (nothing is scaled up any
  more). The origin is the middle of the box around the shape, on the plinth's top (the game draws the stone plinth
  under every tile, its team-colour edge, the level studs and pennants, and the upgrade-path standard).
- **The shape is the building.** From above, and from the camera, the building itself must read as its shape: walls,
  roofs, yards, towers or arms run over every tile, and the gaps between tiles stay open to the ground. Never one house
  on a big empty slab, and never a building that hides its notch or hole. The main body stands on some of the tiles and
  the others carry a real part of the same building (a wing, a yard with a fence, a row of dens, a tower, a stair), high
  enough to see (0.25 m or more, most of it 0.5 m or more). `docs/building-shapes.png` shows all 36 with what each hints at.
- **Inside the tiles.** Below 0.45 m nothing leaves the tiles, because neighbours stand there; higher up, roofs, wings
  and arms may hang over an open edge by up to 0.16 m. `u.shape = T` before `finish()` checks it and shows the plinth in
  the review picture, with a view from straight above as the last turnaround.
- **Front is -Y** (toward the camera; doors, the unit's gate and the most interesting face). The camera looks down at
  about 50 degrees from the front, so roofs and tops matter as much as walls. Players turn buildings a quarter at a time,
  so every side gets some detail. Keep tall parts at the back where the shape allows, so they don't hide the front tiles.
- **Keep clear:** on the shape's front row, the leftmost tile's front left corner (0.36 wide, 0.3 deep), where a
  spawner's own unit stands guard, and a 0.1 spot at the middle of that tile's left edge (the path standard); on the back
  row, the leftmost tile's back left corner and the rightmost tile's back right corner (0.12 square), for the pennants.
- **Height:** 1 tile about 0.9 to 1.3, 2 to 4 tiles about 1.0 to 1.5, 5 and 6 tiles about 1.2 to 1.8, Gold about 1.8 to
  2.6 (to the top of a spire or crest); one or two landmark buildings per faction can go higher (Wraithspire, Winterguard Keep's donjon).
- **Chunky and painted:** bold, slightly exaggerated shapes (thick walls, oversized roofs, big doors, flared bases,
  leaning towers), several overlapping pieces with trims, beams, rivets, banners; nothing thinner than 2 cm.
- **Team cloth** (`cloth` paint, tinted by the game): a banner, awning, tent or flag big enough to read.
- **Element glow** (`glow` paint, tinted by the game with the building's element colour): windows, runes, braziers,
  crystals, a furnace mouth. Fire, Frost, Storm, Earth, Shadow or Light should read from the shape too
  (icicles, lightning rods, mossy rock, shadowy crescent, sun discs, flames).
- **The unit it produces** (spawners): the building says what comes out of it. Stables have stalls and a horse
  head looking out; the kennel has wolf dens and bones; the cannon bastion has a cannon; the catapult pit a catapult;
  the archery range targets and quivers; the aerie a giant nest; weapons and trophies of that unit on racks.
  Aura buildings (no unit) show their effect: an obelisk, a moonwell, a lightning rod, a grove.
- **Faction architecture**, so the six of a faction belong together:
  - Humans: whitewashed stone and timber, blue slate roofs, gold trim, heraldic banners, round towers with crenels.
  - Dwarves: massive rune-cut stone set into rock, bronze and brass fittings, chimneys and forges, glowing runes.
  - Elves: living wood and moon-silver, curved leaf-shaped roofs, tall slender arches, crescent motifs, vines.
  - Orcs: spiked timber palisades, hide roofs on bone frames, tusks and skulls, crude iron plates, war banners.
  - Undead: crypts and grave stone, bone, rusted iron, tattered cloth, sickly ghost glow, leaning broken shapes.
  - Demons: black obsidian and red rock, horns and spines, molten cracks and braziers, jagged points.
- **Budget:** about 3,000 to 7,000 triangles (Gold up to 9,000). A static model: one deform bone `body` for almost
  everything; extra bones only for parts that sway in an `idle` loop (flags, banners, fires), which only the model
  viewer plays. Actions: just `idle` (loop, 2 s).
- **Light copy:** `KIT_OUT=../../../assets/buildings/v2 BL_THREADS=1 BLEND_WORK=/tmp/bw/<you> timeout 2400 /home/claude/bl/bin/python lod.py <id> --sheet`
  (3,000 triangles up to 4 tiles, 3,400 for 5, 3,800 for more, or its own number in `OWN_TARGET`). `../lod_cut.py` keeps the thin posts and
  arms; `left` in the LOD line counts the parts it could not keep: give the building more triangles until it is 0 or 1. Look at the sheet, then
  run `godot/tests/building_models_test.gd`. Parts that must stay finer get their own bone, listed in `KEEP`.
- **Work without the bake:** `BLEND_WORK=/tmp/bw/<you> /home/claude/bl/bin/python quick.py <id>` shows the model in 20 seconds; the full build
  takes minutes.

## The tower (Warband)
`buildings/tower.py`: each side's great tower on the lane, in place of the Classic stone keep.
A fortress keep about 9.3 m tall from the ground to the top of its crown (the game scales it), base radius about 2.3 m,
front -Y, gatehouse at the front, two team banners on the front, a roof in team cloth, and an empty cradle on top
whose centre is at 9.75 m (the game puts its glowing crystal there). Two torch brackets either side of the gate:
add bones named `torch_L` and `torch_R` at the flame points (the game puts its flames there). Warband look: heavier,
taller, more flared, gold and stone, big buttresses, layered roofs. Not tied to a faction (both sides use it). Up to
14,000 triangles; light copy with LOD_TARGET=6000.

## Beastkin and Automata
Built from `cell_parts.py`, `bk_parts.py` and `ba_parts.py`: 5,000 to 17,000 triangles, light copies of 2,600 to 6,400 (`NEW_TILES` in `lod.py`).
