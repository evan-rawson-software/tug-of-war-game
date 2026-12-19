# Warband buildings: art direction

The 36 buildings and the tower get a Warband version (the Classic ones stay in `src/buildings3d.js` and
`src/lane3d.js`, behind the same Classic/Warband switch). Evan asked for Warcraft 3 vibes ("go crazy with the art")
and, on Dec 18: "Buildings should look more distinct from each other and should look like the unit they produce".
Original art only: the feel of a hand-painted RTS base, never a copy of any real game's building.

Read `ART.md` (the Warband look and faction palettes), then `kit.py` and `buildings/_template.py`. Each building is
one script, `buildings/<id>.py`, built with the same kit as the units. Read the Classic building's builder in
`src/buildings3d.js` (the `B` table; its comment line says what it is) and its footprint and unit in `src/data.js`.

## Every building
- **Footprint and origin.** 1 Blender metre = 1 tile. The origin is the middle of the plinth's top (the game draws the
  stone plinth, its team-colour edge, the level studs and pennants, and the upgrade-path standard itself). Keep the
  model inside the plinth's inner top: (w * 0.9 - 0.08) by (h * 0.9 - 0.08) tiles, w along X, h along Y. A Gold 3x3
  building is built at 2x2 (1.72 by 1.72) and the game scales it up 1.5 times. A 2x1 or 1x2 is built as listed
  (w along X): the game turns it when it is placed turned.
- **Front is -Y** (toward the camera; doors, the unit's gate and the most interesting face). The camera looks down at
  about 50 degrees from the front, so roofs and tops matter as much as walls.
- **Keep clear:** the front-left corner (x < -W/2 + 0.36, y < -D/2 + 0.3), where a spawner's own unit stands
  guard at the door in the game; and the two back corners (about 0.12 square), where the level pennants go.
- **Height:** 1x1 about 0.9 to 1.3, 1x2 and 2x1 about 1.0 to 1.5, 2x2 about 1.3 to 2.0 (to the top of a spire or
  crest); one or two landmark buildings per faction can go higher (Wraithspire, Winterguard Keep's donjon).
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
- **Light copy:** `KIT_OUT=../../../assets/buildings/v2 LOD_TARGET=1800 BL_THREADS=1 BLEND_WORK=/tmp/bw/<you> timeout 2400 /home/claude/bl/bin/python lod.py <id> --sheet`.

## The tower (Warband)
`buildings/tower.py`: each side's great tower on the lane, in place of the Classic stone keep (src/lane3d.js `tower`).
A fortress keep about 9.3 m tall from the ground to the top of its crown (the game scales it), base radius about 2.3 m,
front -Y, gatehouse at the front, two team banners on the front, a roof in team cloth, and an empty cradle on top
whose centre is at 9.75 m (the game puts its glowing crystal there). Two torch brackets either side of the gate:
add bones named `torch_L` and `torch_R` at the flame points (the game puts its flames there). Warband look: heavier,
taller, more flared, gold and stone, big buttresses, layered roofs. Not tied to a faction (both sides use it). Up to
14,000 triangles; light copy with LOD_TARGET=6000.
