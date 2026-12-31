# Building models

The 3D models of the buildings (48, a commander's own for each of the seven, and four unique ones), as they show on the build board, the war table, rewards, the market, events, the forge
and the battle report. `godot/battle_ui/building_models.gd` draws them.

## With Ink Legend, today's art

`docs/ink-legend.md` says how these models are made and put together. What differs from the rest of this page:

- **The model shows its element, level and roll itself**: beacons, embers and a sign from level 1, more at levels 4 and 9. It keeps its shape at every level.
- **It brings its own plinth** with the team's edge. Shapes, origin, turning and the unit at the door are as below.
- **Its roofs have its faction's colour**, and the team's is on the edge and one banner. A model without a banner of its own gets a small one at the front right, where the path's standard stands from level 4 on.
- **On the board a badge says its level**, a gold number on a dark disc near its top (`base_board.gd` `_level_badge()`).
- **It wears less trim** (`building_trim.gd` `ink()`):

| Level | New |
|---|---|
| 2 | a gold kerb round the base |
| 3 | a broader one, gold points on its corners |
| 4 | the path's standard (a spear head for A, a round shield for B) |
| 5 | a crystal of the element on every corner |
| 6 | they grow |
| 7 | one on the middle of every side too |
| 8 | three on every corner |
| 9 and up | gold blades all round |

The table of buildings (tiles, ways) holds for every art set; its last column, the colours, effects, level-ups and cost further down are Classic's and Warband's
(`docs/art-sets.md` has the Warband part).

## What each model shows

- **Which building:** every building covers its own shape of tiles (`docs/building-shapes.png`) and has its own form, so it can be told
  apart by its outline alone (table below).
- **Faction:** the walls, roof and trim colours and materials (table below). An event that changes a building's faction
  repaints it in the new faction's colours but keeps its form.
- **Element:** one small effect beside the building and a glowing gem on it (list below).
- **Level:** banners, gold, a crown and light on and round the model (list below).
- **Team:** the plinth's edge and the banners are in the team colour from Settings > Accessibility, so the
  colourblind-safe colours (blue against orange) apply here too.
- **Calm effects** (Settings) stills the moving parts (flames, pulsing glows, floating orbs), the same as the system's
  reduced-motion setting.

## The buildings

Tiles are the board tiles a building covers, drawn row by row from the back row to the front (`#` a tile, `.` open ground), as in
`godot/data/game_data.json`. Ways is how many ways round it can be placed (1, 2 or 4). The front of every model faces the camera (+z). The last
column is what the Classic model shows; the Warband models follow `tools/blender/v2/BUILDINGS.md`. For the Beastkin, the Automata and the
commanders' own it is the Warband model (Classic has simple ones for the first two and shows the commanders' Warband ones). The last seven rows have
only an Ink Legend model, described here; the older sets borrow another building's (`docs/art-sets.md`).

| Building | Faction, element | Kind | Tiles | Ways | What stands on them |
|---|---|---|---|---|---|
| Ember Range | Humans Fire | spawner | 5: `#. / #. / #. / ##` | 4 | an archery range, an open shed at the back and two round targets in front |
| Winterguard Keep | Humans Frost | spawner | 6: `.##. / ####` | 4 | a wide wall with a gatehouse between two corner towers, the tall donjon behind it |
| Thunderhoof Stables | Humans Storm | spawner | 5: `#.# / ###` | 4 | a timber stable with two half-doors, a horse looking out, hay and a horseshoe over the door |
| Pikeyard | Humans Earth | spawner | 3: `###` | 2 | a palisade yard with a barracks and racks of tall crossed pikes |
| Spymaster's Lodge | Humans Shadow | aura | 2: `# / #` | 2 | a tall, narrow house with a jutting upper floor and a raven on the ridge |
| Chapter of Dawn | Humans Light | spawner | 5: `.# / ## / .# / .#` | 4 | a long nave with one side chapel and a tall bell tower with a spire |
| Flamecaster Foundry | Dwarves Fire | spawner | 5: `#... / ####` | 4 | a long foundry with two great chimneys, a glowing mouth and an anvil out front |
| Frostbreaker Hall | Dwarves Frost | spawner | 5: `### / .#. / .#.` | 4 | a squat hall dug into a rock, with a giant warhammer standing on its roof |
| Lightning Rod | Dwarves Storm | aura | 1: `#` | 1 | an iron mast with copper coils on an eight-sided stone base |
| Stonebreaker Gate | Dwarves Earth | spawner | 6: `..## / ####` | 4 | a stone king kneeling over a rune-cut gate, one arm laid along the front |
| Runecaster's Vault | Dwarves Shadow | spawner | 4: `.# / .# / ##` | 4 | a heavy vault with a round door, behind a row of glowing runestones |
| Dawnfire Battery | Dwarves Light | spawner | 5: `##. / ###` | 4 | a round stone bastion with a great bronze cannon on a carriage |
| Sunfire Circle | Elves Fire | spawner | 4: `.## / ##.` | 2 | a ring of slender leaf-tipped pillars round a fire bowl, a small pavilion behind |
| Frostwing Aerie | Elves Frost | spawner | 5: `#.. / ##. / .##` | 4 | a tall tree with a nest high up and a white bird on it, a lodge at its foot |
| Stormbow Lodge | Elves Storm | spawner | 5: `.#.. / ####` | 4 | a long lodge with a giant bow standing over its door and a target |
| Heartwood Grove | Elves Earth | aura | 5: `.#. / ### / .#.` | 1 | one huge old tree with wide roots and a broad canopy, ringed by mossy stones |
| Nightblade Den | Elves Shadow | spawner | 3: `#. / ##` | 4 | a low hollow log under a leafy bush, crossed blades and a crescent moon |
| Moonwell | Elves Light | aura | 7: `.#. / ### / ###` | 4 | a wide glowing pool under slender arches and a crescent moon, a spring behind it |
| Doomflinger Pit | Orcs Fire | spawner | 6: `### / ###` | 2 | a war catapult in a spiked pit, with a goblin in its sling |
| Frostfang Kennels | Orcs Frost | spawner | 4: `..# / ###` | 4 | a low log kennel under a hide roof, two den holes, tusk posts and a frost wolf on watch |
| Wyvern Roost | Orcs Storm | spawner | 5: `#... / ####` | 4 | a tall crag of stacked rock with a perch beam, a nest and a wyvern skull |
| Grunt Warrens | Orcs Earth | spawner | 5: `.### / ##..` | 4 | earthen mounds with a tusk-framed tunnel, a war drum and stakes |
| Headhunter Camp | Orcs Shadow | spawner | 5: `..#. / ####` | 4 | a lookout hut on tall stilts beside a hooded giant, skull poles and a small tent |
| Ironhide Stockade | Orcs Light | spawner | 5: `##. / ###` | 4 | a square fort of iron-plated walls with spikes all along the top |
| Cinder Crypt | Undead Fire | spawner | 4: `##. / .##` | 2 | a columned mausoleum with burning urns on pillars either side |
| Bone Chill Obelisk | Undead Frost | aura | 1: `#` | 1 | a tall obelisk on stepped stone, ringed with bones and frost |
| Barrow of Wights | Undead Storm | spawner | 4: `####` | 2 | a long grassy burial mound with a stone doorway and standing stones on top |
| Boneyard | Undead Earth | spawner | 5: `.# / ## / ##` | 4 | a catapult built from bones, a ribcage frame and a long bone arm, by a pile of skulls |
| Wraithspire | Undead Shadow | spawner | 5: `#.. / #.. / ###` | 4 | the tallest building, a twisted spire of dark stone, its train running round the corner to a well |
| Pale Sanctum | Undead Light | spawner | 5: `.## / ##. / .#.` | 4 | a ruined chapel of broken pointed arches round a glowing altar |
| Brimstone Altar | Demons Fire | aura | 4: `.#. / ###` | 4 | a stepped altar with two great horns and a basin of lava |
| Rimefiend Gallery | Demons Frost | spawner | 5: `#####` | 2 | a colonnade of jagged black-ice pillars with lintel slabs |
| Tempest Throne | Demons Storm | spawner | 6: `##.. / ####` | 4 | a great horned throne with a stair in front and one long arm to the right, under a storm orb |
| Gargoyle Perch | Demons Earth | spawner | 1: `#` | 1 | a tall square pillar with a winged gargoyle crouched on top |
| Imp Warren | Demons Shadow | spawner | 5: `##. / .#. / .##` | 2 | a scorched mound riddled with glowing burrows, ringed by horns, with an imp perched on top |
| Fallen Bastion | Demons Light | spawner | 5: `#.. / #.. / ###` | 4 | a black wall with gold trim and a gate, two great stone wings and a broken halo behind |
| Cinderfox Burrow | Beastkin Fire | spawner | 3: `#. / ##` | 4 | a hill shaped as a fox's head with giant ears and a den for a mouth, a burning stump of a tail, a sleeping kit |
| Burrowback Sett | Beastkin Earth | spawner | 4: `## / ##` | 1 | one broad hill with a badger's painted face, two giant clawed paws and amber crystals on top |
| Duskpanther Thicket | Beastkin Shadow | spawner | 4: `##. / .##` | 2 | a prowling panther of dark wood under a mane of violet leaves, its tail a curled vine |
| Stormcrow Rookery | Beastkin Storm | spawner | 5: `### / .#. / .#.` | 4 | a crow of rock and feather boards with its wings spread along the back, a lightning-struck tree with a nest in front |
| Rimehorn Pasture | Beastkin Frost | spawner | 7: `###. / ####` | 4 | a great bull asleep under snow with two horns of ice, a den in its flank, a pond, hay and a calf |
| Sunmane Rock | Beastkin Light | aura | 2: `# / #` | 2 | a crag carved as a lion with a mane like the sun, a glowing sun stone at its paws |
| Coldsteel Press | Automata Frost | spawner | 4: `### / .#.` | 4 | a clockwork soldier as big as a house, frost pouring from its hat, a press in front and sentries in toy boxes |
| Cobble Mill | Automata Earth | spawner | 3: `###` | 2 | a stone face chewing rock between toothed rollers, a hopper of boulders, a belt with a Cobblekin half built |
| Beacon Relay | Automata Light | aura | 1: `#` | 1 | a lamp tower with one huge lens in a collar of petals and two signal arms |
| Sparkwright Shop | Automata Storm | spawner | 5: `### / .#. / .#.` | 4 | a workshop shaped as a giant drone with a turning rotor, a coil tower, two sheds behind and a landing pad in front |
| Mirrorworks | Automata Shadow | spawner | 5: `### / ##.` | 4 | a little theatre with a winking mask, a standing mirror and a stage where a Decoy turns |
| Champion's Dais (Ser Odrane's) | Humans Light | aura | 4: `.#. / ###` | 4 | a great stone knight, lance raised, in a ring of light on three round steps; a slate-capped arch with long banners behind him, a rack of lances and a row of shields on the landings either side |
| Mustering Field (Magra's) | Orcs Storm | spawner | 5: `#### / #...` | 4 | four war tents, no two alike (a painted tipi, a ridge tent on tusks, a yurt under a lightning totem, a small tipi), clan banners, a war drum, the muster fire in front |
| Singing Spire (Ilvane's) | Elves, the tower's element | spawner | 4: `.#. / ###` | 4 | a slender moonstone spire with a tall crystal floating between silver horns (glow paint all through, so it takes any element), two harp boughs hung with chimes over sounding pools, a round stage |
| Titan's Cradle (Hadrum's) | Dwarves Earth | spawner | 7: `### / ### / #..` | 4 | a colossus asleep with its back in the mountain, half carved, its arms along a rune-cut rim, one foot out front and the other drawn up, with a scaffold, a ladder, a crane and a lamp |
| Furnace Works | Automata Fire | spawner | 7: `#.. / ### / ###` | 4 | the Furnace Golem's face as a factory, two burning stacks, a casting bed and a press |
| Paupers' Grave (Ysolt's) | Undead Shadow | spawner | 4: `## / ##` | 1 | a gravedigger's cart tipped at the edge of a black pit, shrouds sliding in, Paupers climbing out in front |
| Casting Floor (Pell's) | Automata Storm | spawner | 3: `## / #.` | 4 | a great mould standing open like a book, a glowing Blank in one half, a crucible pouring between them |
| Chimera Pit (Ozrith's) | Demons Fire | spawner | 4: `##. / .##` | 2 | a hood of stolen horns over a pit, a half-sewn Chimera breaking out of its cage |
| Whistler's Pen (Fenja's) | Beastkin Frost | spawner | 5: `#.# / ###` | 4 | a stockade of sharpened logs and tusks with three collared monsters behind its bars, and a great bone whistle on a crooked post |
| The White Stag | Beastkin Frost, unique | spawner | 4: `## / ##` | 1 | a white stag curled round a still pool, its antlers a grove hung with ribbons |
| Widow's Lantern | Undead Light, unique | aura | 2: `# / #` | 2 | a tall, bent widow holding out a gilded lantern, her gown the roof of a small crypt |
| The Parley Stone | Humans Earth, unique | aura | 2: `##` | 2 | a standing stone split in two, a human king and an orc warlord carved in the halves, clasping hands |
| The Beggar King's Hall | Orcs Storm, unique | aura | 5: `.## / ###` | 4 | a fat orc king with a crown of forks and a begging bowl, his patched cloak the roof of the hall |

## The plinth and the shape

One unit is one tile at every size, and nothing is scaled up (the 3×3 buildings used to be 2×2 models at 1.5). A model's origin is the
middle of the box around its shape, unturned: column c, row r of the shape stands at x = c - (w - 1) / 2, z = r - (h - 1) / 2.

- **Turned:** the whole model, everything below included, turns with the building: `rot` quarter turns clockwise seen from above
  (`rotation.y = -rot × 90°`) about the origin, set at the middle of the turned box.
- **Plinth:** stone `#8f8372` 0.14 high with paving `#b3a48c` on top, 0.165 in all. It follows the shape: per tile, 0.05 in from the tile's
  edge (0.1 for the paving) on the open sides only, and right up to the next tile inside the shape, so it is one L, T or U with
  the notches open to the grass.
- **Team colour edge:** the same outline, 0.025 wider, 0.05 high.
- **The gate tile** is the leftmost tile of the front row. The unit at the door (Warband) stands at its front left corner.
- **Shadow:** a soft round one per tile, so notches stay clear. Taps go through it.

### A model on a shape it wasn't made for

The Warband models of the 18 buildings whose shapes changed on 2026-12-26 were not made again: `tools/blender/v2/squash.py` pressed what stood on
a lost tile flat against the tiles that stay.

A Warband model whose meta has a `shape` equal to the building's rows joined with `/`, or with only some of its tiles in the same box, stands as it is. Any other one, and every Classic
model, was made for an older 1×1, 1×2, 2×1 or 2×2 box and is fitted by `building_shape.gd` `fit()`:

- where a block of tiles as big as that box is part of the shape, it stands there whole, on the one nearest the middle;
- otherwise it goes on the run of tiles that needs the least shrinking, the one nearest the middle, and across rather than back. The side
  that has room, and the height, shrink up to a third less than the other side.

In Ink Legend nothing is fitted: a model stands as it was made. One that another building borrows (`look`, `godot/battle/lent.gd`) is turned by quarters
until it covers that building's tiles, so borrow one with the same tiles, turned or not; a tile it leaves bare looks free.

For a Warband model the other tiles stay plain paving. For a Classic one every tile, or part of one, that it leaves empty gets a small
**yard piece** in the faction's style; two kinds take turns where there are two:

| Faction | Yard |
|---|---|
| Humans | a fence with a roll of hay; crates |
| Dwarves | a rock and an anvil; barrels |
| Elves | a small tree and stones |
| Orcs | spiked stakes and a skull; a hide tent |
| Undead | two gravestones and bones |
| Demons | a pair of great horns; an ember pit between small horns |
| Beastkin | long grass round a stone; a drying rack with a hide |
| Automata | a gear on its axle; crates of scrap and a lamp |
| Dragonkin | a clutch of eggs in a ring of stones; a small heap of gold |
| Tidefolk | a tide pool with a shell at its edge; coral |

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

The glow colours: Fire `#ffa040`, Frost `#bdf0ff`, Storm `#e4d6ff`, Earth `#c8f07a`, Shadow `#c79cff`, Light `#fff3b0`, Aether `#8df5d0`.

- **Fire:** an iron brazier with a flickering flame at a front corner.
- **Frost:** icicles along the front eave, ice shards and a pale crystal at a front corner.
- **Storm:** a lightning rod with copper rings and a pulsing spark on top.
- **Earth:** a mossy boulder with a green crystal and sprouts.
- **Shadow:** a dark orb with a violet ring, floating at a front corner.
- **Light:** a pulsing halo over the building.
- **Aether** (the rare seventh, docs/unit-looks.md): four small stars slowly circle the top at any level. With a Warband model its paint also turns
  most of the way to night sky with a sea-green rim (`NIGHT` in `building_models.gd`), and the unit at its door wholly. The plinth and
  the team's cloth stay as they are.

## Level-ups

Evan, 2026-12-22: "trim is enough", then "Make the trim more noticeable. Much more." So a building's own model never changes, and its
trim (`godot/battle_ui/building_trim.gd`) is big enough to read from the battle camera. Each step puts something new in a new place:

| Level | New |
|---|---|
| 1 | nothing: plain stone |
| 2 | a small team banner at the back left |
| 3 | a broad gold kerb round the whole base |
| 4 | a second banner at the back right |
| 5 | the element's gems on the kerb's corners |
| 6 | a gold crown floating over the roof, with the element's gem in it |
| 7 | the kerb's gems become lamps |
| 8 | the crown grows, with a gem on every point |
| 9 and up | a curtain of the element's light round the base, and a sunburst behind the crown |

- **Upgrade path (picked in battle):** a standard at the front right corner, a big gold spearhead for path A and a round shield for path B. Both
  banners carry the same sign. Turned three quarters it stands at the front left, since the unit at the door is on the right then.
- **Turned buildings:** banners stay at the back, the standard at the front, and both face the front of the board.
- **Room:** everything stays over the building's own tiles. Banners are small (Evan, 2026-12-23: "Shrink banners first") and each pole is only as high as its
  banner needs to show over what stands in front of it from the battle camera, so they hide little of what is behind.
- **A crowded base:** from the third level 9 building on, the light gets fainter with each, down to half.
- **Calm effects:** banners, crown, gleam and light stand still.
- **Colourblind-safe colours:** the signs on the enemy's orange cloth are pale instead of gold.
- **Who uses what:** level trim has the base's rim, the back corners, a front corner and the crown. A top roll's edge, circling gems and shaft of
  light (`docs/unit-looks.md`) go round and over that; the trim is a node of its own ("Trim"), so an outline of the building leaves it out.

## Drawing cost

Every painted part of every building shares one painted texture (a 2048 × 2048 atlas of 128-pixel cells, each painted
once by the game's own painter) and one material, so a building costs about five draw calls: its painted parts, its
glowing parts, its shadow and one or two moving parts. Measured in 2026-12-18's 5 × 5 board, before the
shapes and the Warband models: 12 buildings took 60 draw calls and about 20,000 triangles.

The level trim is one mesh of two surfaces at most, one for everything solid and one for the light. Measured 2026-12-23 with 13 buildings and
shadows: 408 draw calls at level 1, 460 at levels 4 and 6 and 473 at level 9 (460, 512, 564 and 577 with the smaller trim before it), and about 2 ms
to make a building's look the first time it shows. Without a graphics card, a frame of nothing but those 13 at level 9 took 80 ms instead of 65, for the see-through
light and gold. It hasn't been measured on a real graphics card.

## The Classic models

Their shapes are in `godot/battle_ui/data/building_parts.json`, recorded from the browser demo before it was removed on 2026-12-22. Edit that
file by hand from now on. Each building's entry holds it as it was made, on the plain plinth of its old box; fitting it, the shaped plinth and the yards
are the game's own code, by the rules above.

- `parts`: `[shape, sizes, paint, 12-number transform (columns x, y, z, then the origin), group]`. The paint is `["p", colour, kind]` painted,
  `["g", colour]` glowing or `["h", colour]` a soft additive glow. The group is -1 for the still model, else the moving group's index in `moving`.
- `moving`: `[how it moves, the group's transform]`: `flame` flickers in height, `pulse` grows and shrinks, `bob` floats up and down and
  turns, `spin` turns, `spinBob` does both.
- `S`: how much bigger than recorded the old box was. `s`: what the model reports for its element and level pieces (top, crest, halo and so on).

The game adds the team edge and the level trim itself from the lists above,
since those change during a battle. Turn off the moving parts' animation when Calm effects is on.

## The ground and the gold mine

- `godot/battle_ui/base_ground.gd` draws the build area (Mason's Court): one plane whose shader picks between two painted sheets, tile by tile
  (`textures/base/court_open.png`, `court_wild.png`, painted by `godot/battle/tools/paint_base.py`), plus the wall, the things on closed tiles
  and the ropes on the tiles that open next (`base_court.glb`, `base_wild.glb`).
- `godot/battle_ui/gold_mine.gd` draws the mine (`gold_mine.glb`). Every piece is on a bone named after the level it appears at (`lv3` shows from
  level 3 on; `to0` only at level 0), and `bone_parts.gd` keeps the ones that show.
- The models are baked by `tools/blender/v2/buildings/{base_court,base_wild,gold_mine}.py`, like the buildings.
- With Ink Legend all of it is ink, in the same places: `assets/ink/base/base.glb` (`tools/blender/ink/base_ink.py`), a floor drawn by `base_ground_ink.gdshader`, and
  `assets/ink/buildings/gold_mine.glb`.
- Pictures: run `battle_screen.tscn` with `-- --shots DIR --base` (tile states, placing, safe colours, combat, Surveyor's Stakes) or
  `--base --mine` (the mine at every level).
