# Building models

The 3D models of the 48 buildings, as they show on the build board, the war table, rewards, the market, events, the forge
and the battle report. The Godot version draws them in `godot/battle_ui/building_models.gd`, on the same plinths and with the same
level pieces (`docs/art-sets.md` has the Warband part). The browser demo builds them in `src/buildings3d.js`; `src/screens3d.js` asks it for a model with
`buildingModel(def, { team, lv, rot, f, e, path })`.

## What each model shows

- **Which building:** every building covers its own shape of tiles (`docs/building-shapes.png`) and has its own form, so it can be told
  apart by its outline alone (table below).
- **Faction:** the walls, roof and trim colours and materials (table below). An event that changes a building's faction
  repaints it in the new faction's colours but keeps its form.
- **Element:** one small effect beside the building and a glowing gem on it (list below).
- **Level:** gold studs on the front edge of the plinth's gate tile (one per level, up to six) plus pieces on the model (list below).
- **Team:** the plinth's edge and the pennants are in the team colour from Settings > Accessibility, so the
  colourblind-safe colours (blue against orange) apply here too.
- **Calm effects** (Settings) stills the moving parts (flames, pulsing glows, floating orbs), the same as the system's
  reduced-motion setting.

## The buildings

Tiles are the board tiles a building covers, drawn row by row from the back row to the front (`#` a tile, `.` open ground), as in
`src/data.js`. Ways is how many ways round it can be placed (1, 2 or 4). The front of every model faces the camera (+z). The last
column is what the Classic model shows; the Warband models follow `tools/blender/v2/BUILDINGS.md`.

| Building | Faction, element | Kind | Tiles | Ways | What stands on them |
|---|---|---|---|---|---|
| Ember Range | Humans Fire | spawner | 5: `#. / #. / #. / ##` | 4 | an archery range, an open shed at the back and two round targets in front |
| Winterguard Keep | Humans Frost | spawner | 7: `#.# / ### / #.#` | 2 | a stone keep with four round corner towers and a tall donjon |
| Thunderhoof Stables | Humans Storm | spawner | 5: `#.# / ###` | 4 | a timber stable with two half-doors, a horse looking out, hay and a horseshoe over the door |
| Pikeyard | Humans Earth | spawner | 3: `###` | 2 | a palisade yard with a barracks and racks of tall crossed pikes |
| Spymaster's Lodge | Humans Shadow | aura | 2: `# / #` | 2 | a tall, narrow house with a jutting upper floor and a raven on the ridge |
| Chapter of Dawn | Humans Light | spawner | 6: `.#. / ### / .#. / .#.` | 4 | a long nave and a tall bell tower with a spire (the old Tithe Chapel model) |
| Flamecaster Foundry | Dwarves Fire | spawner | 6: `#..# / ####` | 4 | a long foundry with two great chimneys, a glowing mouth and an anvil out front (the old Rune Forge model) |
| Frostbreaker Hall | Dwarves Frost | spawner | 5: `### / .#. / .#.` | 4 | a squat hall dug into a rock, with a giant warhammer standing on its roof |
| Lightning Rod | Dwarves Storm | aura | 1: `#` | 1 | an iron mast with copper coils on an eight-sided stone base |
| Stonebreaker Gate | Dwarves Earth | spawner | 7: `### / #.# / #.#` | 4 | a rune-cut gate between two squat towers, with a stone golem kneeling on guard in front |
| Runecaster's Vault | Dwarves Shadow | spawner | 4: `.# / .# / ##` | 4 | a heavy vault with a round door, behind a row of glowing runestones |
| Dawnfire Battery | Dwarves Light | spawner | 6: `##.. / ####` | 4 | a round stone bastion with a great bronze cannon on a carriage |
| Sunfire Circle | Elves Fire | spawner | 4: `.## / ##.` | 2 | a ring of slender leaf-tipped pillars round a fire bowl, a small pavilion behind |
| Frostwing Aerie | Elves Frost | spawner | 5: `#.. / ##. / .##` | 4 | a tall tree with a nest high up and a white bird on it, a lodge at its foot |
| Stormbow Lodge | Elves Storm | spawner | 5: `.#.. / ####` | 4 | a long lodge with a giant bow standing over its door and a target |
| Heartwood Grove | Elves Earth | aura | 5: `.#. / ### / .#.` | 1 | one huge old tree with wide roots and a broad canopy, ringed by mossy stones |
| Nightblade Den | Elves Shadow | spawner | 3: `#. / ##` | 4 | a low hollow log under a leafy bush, crossed blades and a crescent moon |
| Moonwell | Elves Light | aura | 8: `### / #.# / ###` | 1 | a round glowing pool under four slender arches and a floating crescent moon |
| Doomflinger Pit | Orcs Fire | spawner | 7: `.#. / ### / ###` | 4 | a war catapult in a spiked pit, with a goblin in its sling |
| Frostfang Kennels | Orcs Frost | spawner | 4: `..# / ###` | 4 | a low log kennel under a hide roof, two den holes, tusk posts and a frost wolf on watch |
| Wyvern Roost | Orcs Storm | spawner | 5: `#... / ####` | 4 | a tall crag of stacked rock with a perch beam, a nest and a wyvern skull |
| Grunt Warrens | Orcs Earth | spawner | 5: `.### / ##..` | 4 | earthen mounds with a tusk-framed tunnel, a war drum and stakes |
| Headhunter Camp | Orcs Shadow | spawner | 6: `#.#. / ####` | 4 | a lookout hut on four tall stilts, skull poles and a small tent |
| Ironhide Stockade | Orcs Light | spawner | 5: `##. / ###` | 4 | a square fort of iron-plated walls with spikes all along the top |
| Cinder Crypt | Undead Fire | spawner | 4: `##. / .##` | 2 | a columned mausoleum with burning urns on pillars either side |
| Bone Chill Obelisk | Undead Frost | aura | 1: `#` | 1 | a tall obelisk on stepped stone, ringed with bones and frost |
| Barrow of Wights | Undead Storm | spawner | 4: `####` | 2 | a long grassy burial mound with a stone doorway and standing stones on top |
| Boneyard | Undead Earth | spawner | 6: `.## / ##. / ##.` | 4 | a catapult built from bones, a ribcage frame and a long bone arm, by a pile of skulls |
| Wraithspire | Undead Shadow | spawner | 6: `##.. / .##. / ..##` | 2 | the tallest building, a twisted spire of dark stone with floating rings |
| Pale Sanctum | Undead Light | spawner | 5: `.## / ##. / .#.` | 4 | a ruined chapel of broken pointed arches round a glowing altar |
| Brimstone Altar | Demons Fire | aura | 4: `.#. / ###` | 4 | a stepped altar with two great horns and a basin of lava |
| Rimefiend Gallery | Demons Frost | spawner | 5: `#####` | 2 | a colonnade of jagged black-ice pillars with lintel slabs |
| Tempest Throne | Demons Storm | spawner | 7: `#.. / #.. / ### / #.#` | 4 | a great horned throne on a three-step dais under a storm orb |
| Gargoyle Perch | Demons Earth | spawner | 1: `#` | 1 | a tall square pillar with a winged gargoyle crouched on top |
| Imp Warren | Demons Shadow | spawner | 5: `##. / .#. / .##` | 2 | a scorched mound riddled with glowing burrows, ringed by horns, with an imp perched on top |
| Fallen Bastion | Demons Light | spawner | 5: `#.. / #.. / ###` | 4 | a black wall with gold trim and a gate, two great stone wings and a broken halo behind |
| Cinderfox Burrow | Beastkin Fire | spawner | 3: `#. / ##` | 4 | a grassy bank with three glowing dens |
| Rimehorn Pasture | Beastkin Frost | spawner | 8: `#### / ####` | 2 | a stockade round a hide barn under a pair of great horns |
| Stormcrow Rookery | Beastkin Storm | spawner | 6: `#.. / ### / #.#` | 4 | a crooked dead tree hung with nests |
| Burrowback Sett | Beastkin Earth | spawner | 4: `## / ##` | 1 | a big earth mound with a timbered tunnel mouth |
| Duskpanther Thicket | Beastkin Shadow | spawner | 4: `##. / .##` | 2 | thorny scrub round a hollow with eyes in the dark |
| Sunmane Rock | Beastkin Light | aura | 2: `# / #` | 2 | a lion-headed crag with a mane of sun rays |
| Furnace Works | Automata Fire | spawner | 8: `#.# / ### / ###` | 4 | a foundry with a glowing maw between two smokestacks |
| Coldsteel Press | Automata Frost | spawner | 4: `### / .#.` | 4 | a stamping press over a frosted plate |
| Sparkwright Shop | Automata Storm | spawner | 6: `.#. / ### / #.#` | 4 | a riveted workshop with a ringed coil and a drone over the roof |
| Cobble Mill | Automata Earth | spawner | 3: `###` | 2 | a crusher drum turning over a chute of rubble |
| Mirrorworks | Automata Shadow | spawner | 6: `#### / .##.` | 4 | a dark hall behind a row of tall standing mirrors |
| Beacon Relay | Automata Light | aura | 1: `#` | 1 | a lattice mast with a shining lamp and a dish |

## The plinth and the shape

One unit is one tile at every size, and nothing is scaled up (the 3×3 buildings used to be 2×2 models at 1.5). A model's origin is the
middle of the box around its shape, unturned: column c, row r of the shape stands at x = c - (w - 1) / 2, z = r - (h - 1) / 2.

- **Turned:** the whole model, everything below included, turns with the building: `rot` quarter turns clockwise seen from above
  (`rotation.y = -rot × 90°`) about the origin, set at the middle of the turned box.
- **Plinth:** stone `#8f8372` 0.14 high with paving `#b3a48c` on top, 0.165 in all. It follows the shape: per tile, 0.05 in from the tile's
  edge (0.1 for the paving) on the open sides only, and right up to the next tile inside the shape, so it is one L, T, U or ring with
  the notches open to the grass.
- **Team colour edge:** the same outline, 0.025 wider, 0.05 high.
- **The gate tile** is the leftmost tile of the front row. The unit at the door (Warband) stands at its front left corner, the level
  studs run along its front edge and the upgrade path's standard stands at the middle of its left edge.
- **Shadow:** a soft round one per tile, so notches stay clear. Taps go through it.

### A model on a shape it wasn't made for

A Warband model whose meta has a `shape` equal to the building's rows joined with `/` stands as it is. Any other one, and every Classic
model, was made for an older 1×1, 1×2, 2×1 or 2×2 box (`OLD_BOX` in `src/buildings3d.js`) and is fitted by `fit()`:

- where a block of tiles as big as that box is part of the shape, it stands there whole, on the one nearest the middle;
- otherwise it goes on the run of tiles that needs the least shrinking, the one nearest the middle, and across rather than back. The side
  that has room, and the height, shrink up to a third less than the other side.

For a Warband model the other tiles stay plain paving. For a Classic one every tile, or part of one, that it leaves empty gets a small
**yard piece** in the faction's style; two kinds take turns where there are two:

| Faction | Yard |
|---|---|
| Humans | a fence with a sack of grain; crates |
| Dwarves | a rock and an anvil; barrels |
| Elves | a small tree and stones |
| Orcs | spiked stakes and a skull; a hide tent |
| Undead | two gravestones and bones |
| Demons | a pair of great horns; an ember pit between small horns |
| Beastkin | long grass round a stone; a drying rack with a hide |
| Automata | a gear on its axle; crates of scrap and a lamp |

## Faction colours

| Faction | Walls | Trim | Roof | Base stone | Accent | Window light |
|---|---|---|---|---|---|---|
| Humans | `#ece0c4` whitewash | `#6a4428` timber | `#3F6FB5` blue | `#bdb09a` | `#e3b24f` gold | `#ffd27a` |
| Dwarves | `#a79c8c` stone | `#7d7264` stone | `#A8742A` bronze | `#8f8372` | `#e3b24f` gold | `#ff9a3a` forge |
| Elves | `#d6c497` pale wood | `#8a6a3a` wood | `#2E8B57` leaf green | `#c9c0a8` | `#e8dca0` | `#e9ffd8` |
| Orcs | `#9a6b45` rough timber | `#5a3a22` wood | `#8A4B2A` hide | `#8f7a62` | `#e6dcc4` bone | `#ffb347` |
| Undead | `#77727e` dark stone | `#55505c` stone | `#6B5B95` purple | `#6e6874` | `#e6dcc4` bone | `#b9f0c8` |
| Demons | `#4a2a30` obsidian | `#2e161b` stone | `#A12F3B` blood red | `#3a2a2e` | `#e3b24f` gold | `#ff6a2a` lava |
| Beastkin | `#a98a5c` hide and timber | `#6a4f30` wood | `#8A9430` olive gold | `#a39678` | `#e6dcc4` horn | `#ffc56a` |
| Automata | `#8b979c` riveted steel | `#4a5458` dark iron | `#2F8A8F` steel teal | `#7d868a` | `#c99a48` brass | `#8fe0e4` teal lamp |

## Element effects

The glow colours: Fire `#ffa040`, Frost `#bdf0ff`, Storm `#e4d6ff`, Earth `#c8f07a`, Shadow `#c79cff`, Light `#fff3b0`.

- **Fire:** an iron brazier with a flickering flame at a front corner.
- **Frost:** icicles along the front eave, ice shards and a pale crystal at a front corner.
- **Storm:** a lightning rod with copper rings and a pulsing spark on top.
- **Earth:** a mossy boulder with a green crystal and sprouts.
- **Shadow:** a dark orb with a violet ring, floating at a front corner.
- **Light:** a pulsing halo over the building.

## Level-ups

- **Every level:** a gold stud on the front edge of the gate tile, up to six.
- **Level 2:** a pennant in the team colour at the back left corner of the back row's leftmost tile.
- **Level 3**: a thin gold bar along every open edge of the plinth and a gold finial on the top.
- **Level 4:** a second pennant at the back right corner of the back row's rightmost tile.
- **Upgrade path (picked in battle):** a small standard at the middle of the gate tile's left edge, a gold spearhead for path A and a round gold shield for path B.
- **Level 6:** the finial becomes a gold crown with the element's gem.
- **Level 9 and up:** a pulsing strip of the element's light along every open edge of the plinth.

## Drawing cost

Every painted part of every building shares one painted texture (a 2048 × 2048 atlas of 128-pixel cells, each painted
once by the game's own painter) and one material, so a building costs about five draw calls: its painted parts, its
glowing parts, its pennants, its shadow and one or two moving parts. Measured in 2026-12-18's 5 × 5 board, before the
shapes and the Warband models: 12 buildings took 60 draw calls and about 20,000 triangles.

## Exporting the Classic models

Open `tools/export-buildings.html` over http (for example `python3 -m http.server` in the repository, then
`http://localhost:8000/tools/export-buildings.html`). It writes:

- `buildings.glb`: one node per building, named by its id (`h_fire` and so on), at level 1 with no team colour, on its shaped plinth
  with its yard (`userData.shape` holds the rows).
  Painted parts carry the atlas texture; glowing parts are unlit with their colour as a vertex colour; moving parts are
  their own child nodes named after how they move (`flame`: flicker in height, `pulse`: grow and shrink, `bob`: float
  up and down and turn, `spin`: turn, `spinBob`: both). Import with vertex colours on for the glowing parts.
- a `.glb` per building, if you'd rather import them one at a time.
- `building-atlas.png`: the painted texture on its own.

`godot/battle_ui/tools/record_buildings.mjs` records something else: the Classic buildings alone, as they were made, on the plain plinth of
their old box (`classicModel()`); fitting them, the shaped plinth and the yards are the port's own code, by the rules above.

The port adds the team edge, the pennants, the gold trim, finial, crown and level glow itself from the lists above,
since those change during a battle. Turn off the moving parts' animation when Calm effects is on.
