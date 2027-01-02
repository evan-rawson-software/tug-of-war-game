# Ink Legend, the game's look

Evan picked this style on 2026-12-23 from a page of samples: "Let's use ink legend for the art style. Go ahead and change all of the units and
buildings over. Give them the same quality as the sample". The samples were the Winterguard Knight and Winterguard Keep, and both are still the bar.

A graphic novel's cover come alive: **flat colour in hard steps, solid ink shadows, pen lines of varying weight, few big sharp shapes.** No textures, no
gradients, no noise. From the battle camera a player reads the outline, the team's colour and the element, in that order.

It is the default art set. Warband and Classic are still there (`docs/art-sets.md`). It changes looks only: battles, tiles, hit areas, prices and
saves are the same with every set.

## The files

| File | What it is |
|---|---|
| `assets/ink/units/<slug>.glb` | the 48 units, the White Stag, the Pauper, the Blank, the Chimera and the Trapper, full, for close-ups; `lod/` the light copies battles draw; `meta/` hit frames, rarity, element, height, own colours |
| `assets/ink/buildings/<id>.glb` | the 60 buildings, the commanders' own (`c_…`), the unique ones (`q_…`) and the gold mine, full; `lod/` what the board draws; `meta/`; `sun/` a picture of each one's cast shadow |
| `assets/ink/towers/` | `tower_0` to `tower_6`, six states each (`d0` to `d5`), `bits.glb` (crystal, ring, studs, flame, stones, what each element grows), `meta/`, `sun/`. The same for each commander's tower (`magra_0`…) and the co-op keep (`keep2_0`…): `docs/tower.md` |
| `assets/ink/base/` | the border round the build area and what lies on closed tiles |
| `godot/ink/ink.gd` | reads the models, puts a look's mesh together, makes its materials, keeps its colours right |
| `godot/ink/shaders/` | fill (colour), line (the pen), foil (a top roll's border), rings, motes, trails; `ink_tone` undoes the picture's tone curve |
| `tools/blender/ink/` | the scripts that make the models: `INK.md` (style and units), `BUILDINGS.md`, a script for each in `units/` and `buildings/`, `tower_ink.py` (the usual tower), `tower_kinds.py` with `towers/` (the commanders' and the keep) |

`battle_units.gd`, `building_models.gd`, `building_trim.gd` (`ink()`), `battle_tower.gd`, `gold_mine.gd` and `base_ground.gd` use them. The builds hold
only the json files named in `export_presets.cfg`; a new `meta/` folder has to be added there (`building_models_test.gd` checks).

## How the files are kept small

A model is packed as Godot imports it (`godot/ink/tools/pack_import.gd`, named in every model's `.import` file; `ink.py` writes that for a new one), and `godot/ink/pack.gd` opens it again in the
game. Without it Godot squeezes a file in pieces of 4 KB, which finds little to save. Packed:

- all parts of a model are squeezed together, one kind of number after another, in the order Blender wrote them;
- places are rounded to 1/2048 of a tile or a metre. Colours, directions and bones are exactly those of the file;
- a unit's full model has no skeleton or clips: it borrows its light copy's, which are the same;
- a tower's file holds its six `sun/` pictures, already in the graphics card's format. Godot doesn't import those of `towers/sun/` (`.gdignore`). `pack(f, suns=…)` marks the model with them, so that
  a new picture has it imported again.

Towers, units and buildings with their shadows take 146 MB this way, not 300 (2026-12-31), and open about as fast. The first import of a fresh copy takes about two minutes longer.
`godot/tests/ink_pack_test.gd` holds the packed models against their files. The commanders' portraits and the title picture are imported with `compress/mode=1` (lossy, 0.98).

To see what a build would take without making one, add up the files the presets ship, each squeezed: `python3 tools/build_size.py`.

## How a look is put together

A model's file holds a mesh for each group of parts. `Ink.mesh()` joins those a look shows into one, and everything with that look shares it.

| Group | Shown |
|---|---|
| `base` | always |
| `R_0` to `R_2` | at one rarity (Bronze, Silver, Gold) |
| `W_0` / `W_1` / `W_2` | on a worn, a good, a top or flawless one |
| `blade_good`, `blade_worn` | the plain weapon; gone from level 9 where the element has its own |
| `E_<element>_0`, `_1`, `_2`, `_blade` | what an element grows: from level 1, from level 4, from level 9 |

- **Element:** the crest, shoulders, weapon and sign on a unit; beacons, embers and signs on a building. Every model has all seven, since an event can
  change an element.
- **Level:** three steps, at levels 1, 4 and 9 (`Ink.lev_of()`). A building also gets a gold kerb, corner points, crystals and its path's standard (`docs/building-models.md`).
- **Rarity:** the metal: copper, silver, gold.
- **Roll:** the shader wears a bad one down and cleans a good one; a top roll has a foil border, a flawless one a rainbow foil.
- **Team:** blue, red, or orange for the enemy with colourblind-safe colours (`TEAMS`). On a building only the plinth's edge, one banner and the unit at the door. In co-op each player's own colour (`cloth()`, from `godot/run/player_colors.gd`), on a building's roofs too.
- **Faction:** in a run of your own, and on the enemy's, a building's roofs, and its cloth when that is more than a banner (`FACTIONS`).

A corner's `UV.x` names its palette slot (`strokes.py` `PAL`), `UV.y` the weight of its pen line; the vertex colour holds its shading. The pen line is the
mesh drawn again, a little bigger and inside out. A building's shadows on itself come from its `sun/` picture:
turns 0 and 1 in red and green on its left half, 2 and 3 on its right. These are the only textures the ink models have, and they are compressed as two single
channels (BC5; Evan, 2026-12-23: "make sure the textures of the new 3d models are compressed"): 512 KB each instead of 1 MB. Other kinds of compression put
specks of shadow on the models.

## Colours and tone

Colours are picked as they should look on the screen. A picture's tone curve and grading would change them, so the shaders undo both first:

- the battle and the menu scenes call `Ink.tone(env)` when their light changes;
- a picture made on the side (card, portrait, report, a unit's stage) calls `Ink.grade(env, camera)`: one fixed curve, whatever the battlefield;
- the minimap's photograph calls `Ink.tone(env, true)`.

Only the linear and the filmic curve can be undone. Another one gives a warning, and washed-out or dark models. A new viewport that shows a unit or a
building needs `Ink.grade()`.

## A new unit or building

1. Read `tools/blender/ink/INK.md`, and `BUILDINGS.md` for a building. Write `units/<slug>.py` or `buildings/<id>.py`.
2. Build it quickly, look at it beside the sample (below), and go round until it is as good.
3. Build it for real; that writes the full model, the light copy, the meta and the shadow picture into `assets/ink`.
4. Run `godot --headless --path . --import`, then `unit_models_test.gd` or `building_models_test.gd`.

Nothing has to be listed anywhere: the game finds a model by its name. One without an ink model is drawn with its Warband one, so a new unit still
needs that (its clips and the frames its blows land on come from there).

**Unique buildings** (`GD.UNIQUE_BUILDINGS`: `q_stag`, `q_lantern`, `q_parley`, `q_beggar`) wear Gold metal and have models of their own only here. In Warband and Classic they borrow the
building and the unit named under `look` in the data (`godot/battle/lent.gd`), or a smaller one where none has just their tiles. So the White Stag has no Warband model: its script `units/white_stag.py` makes its own
bones and clips, and the test compares its full copy with its light one instead. They can't be upgraded at the Forge, but still level up in a battle, so all three level
steps are used.

**Ysolt's and Pell's own** (`c_grave` Paupers' Grave with the `pauper`, `c_casting` Casting Floor with the `blank`) have models only here, too. The Pauper moves on the Skeleton's rig and the Blank on
the Cobblekin's, each with clips of its own (both hit on frame 10). Warband and Classic borrow for them too, by the `look` in their data.

**Ozrith's own** (`c_chimera` Chimera Pit with the `chimera`) are only here in the same way. The Chimera moves on the Rimehorn's rig with clips of its own (both blows land on frame 13). The Pit takes its
heads from `units/chimera.py`: after a change there, build both.
**Fenja's own** (`c_pen` Whistler's Pen with the `trapper`) are only here in the same way. The Trapper moves on the Cobblekin's rig with clips of its own (it hits on frame 10, its ability lands on frame 14).
The Pen takes its collar, bell, whistle and trap from `units/trapper.py`: after a change there, build both. What a tamed unit wears is not a model file: see "Tamed units" in [unit-looks.md](unit-looks.md).

**Hero buildings** (`n_…`, `tools/blender/ink/heroes.json`) are only here in the same way, each with its hero: `INK.md`, "Heroes", says what makes one, and [unit-moves.md](unit-moves.md) how their several ability moves are named and called. Their buildings are hung with the hero's own things, taken from the unit's script: after a change to the staff, flame, ring blade or spear there, build both.

**The Golden Egg and The Whirlpool** (`q_egg`, `q_whirlpool`, the uniques of the Dragonkin and the Tidefolk, `tools/blender/ink/factions.json`) are only here in the same way. The egg has a second
model on the same tiles, `q_egg_open`, for when it has hatched. It is drawn from round 4 on, on every board and in the HUD (`building_models.gd` `hatched()`). Both share `buildings/q_egg_parts.py`; the Dragon in the open one is drawn after `units/dragon.py`.
Nobody stands at its door: `U.guard = 0`.

## The stops of a run

The scenes behind the menus and at a run's stops (Evan, 2026-12-26: "do a pass on the 3d models for the forge and any other similar events etc. Anything that was generated prior to us selecting our 3d art style") are in this look too: the Forge, the market and the Quartermaster, events, rewards, the camp and Run history, the war table, and the run's end.

- `godot/ui/stage/place.gd`: the ground, a piece of the battlefield's mountain path. `PLACES` lists its sections (docs/battlefields.md) from left to right, `LIGHTS` the light on it: day, dusk, night, ash. Fires light what is near them in two flat steps (`lamp()` in `ink_inc.gdshaderinc`), in these scenes only.
- `godot/ui/stage/stops.gd`: what stands there. The screens' panels cover the right third and the lower half, so what matters stands left of the middle, high up.
- `godot/ui/stage/props.gd` puts a prop in a scene. The props are `assets/ink/stage/<set>.glb`, a group each, made by `tools/blender/ink/stage_ink.py` from `stage_common.py`, `stage_forge.py`, `stage_market.py` and `stage_stops.py`. Relics and boons stand on their pedestals as their own pictures.
- The set `elite` (`stage_elite.py`) is for the battlefield, not the stops: `lookout` and `flag` for the Outpost, `cart`, `ram`, `wheel` and `wreck` for the Siege Cart. All neutral but the cloth: `{team: 0 or 1}`, or `{cloth: Color}` for one of its own (`#efe3c8` nobody's flag, `#9a96a4` a cart nobody pushes). The lookout's open side looks at the camera, its floor is 2.6 up; the flag hangs from (0, 8.32, -0.62) of the lookout and flies toward +x. The cart runs along x, the same at both ends; its wheels have their origin in the hub (radius 0.6, at x ±1.12, z ±0.98) and turn about z; the ram may swing 0.3 along x. `cartroll` is its sound under way (2.6 s, three takes).
- `stage.gd` shows them. A place stays while scenes of the same stop follow each other. The older art sets keep their painted scenes. `godot/ui/tests/stops_test.gd` checks all of it.
- Without a graphics card, 2000x1200: about 0.8 s a frame, against 1.06 for the menu's battle and 0.5 for the old scenes. The first takes 0.2 s to put up, the next about 0.1.

## The run map, and the small things in a fight

- The run map (`godot/ui/map/`) is made of the battlefield's own pines and rock, and of places built with its kit (`godot/ui/tools/map_sites.gd`: villages, camps, ruins,
  ships, a volcano). `godot/ui/tools/map_sprites.gd` renders them all into a folder, then `godot/ui/tools/paint_map.py` paints the land, the sea and the mountains and scales the
  pieces; run them one after the other. `where.png` tells `war_map.gd` where something may stand. Leaves are lighter than in battle, and a pale track lies under the
  dashes of a road, so that stops and roads stand out. Painted anew on 2027-01-02 (Evan: "The background is too plain"). `godot/ui/tools/map_shots.gd` takes pictures of it.
- The bosses' marks on it are drawn by `Icons.boss_seal()`: the same inked badge as every other stop's, bigger, in a ring of iron teeth (mid-run boss) or flames (last boss).
- `godot/battle/small_shots.gd` has the shapes of the archers' arrow, a siege engine's stone, the Chain hook's links and hook and the parts of a snare, in the towers'
  arrow's flat colours and pen line. Smoke and dust are `puff_ink.png` (`godot/battle/tools/paint_ink_fx.py`). The marks big attacks leave are the painted sheets
  drawn in three flat tones by `scar_ink.gdshader`. Warband and Classic keep the older ones (`battle_fx.gd`, `drawn`).
- The training dummy (`stage_dummy.gd`) and the ground of a unit's stage (`unit_stage_ground.gd`) are drawn in ink too.

## The commanders' portraits

`tools/blender/ink/portrait_ink.py <id>` draws a commander in ink from the same Blender script that made the painted one (`tools/blender/v2/commanders/<id>.py`, docs/art-sets.md), and
writes `godot/ui/commanders/<id>.webp`. It takes flat pictures of the person (bare colours, how clay takes the light, which way each surface looks, what belongs together) and draws from them: three
steps of light with dry-brushed borders, a coloured rim, pen lines, and in hair the gaps between the locks. Eyes and flames keep their colour in any shade. `--try` writes only to `--out`, and `--redraw`
draws again from the pictures already taken there (15 seconds instead of 6 minutes). A new commander needs a row in `RIM` and `FACE`. A run of the old script by itself writes the painted look.

## Tools

- `godot/ink/tools/ink_sheet.tscn`: pictures of one model straight from its file; its header lists the sheets (`review`, `elements`, `moves`, `battle`, `safe` ...).
- `godot/battle/tools/tower_shots.tscn -- --art=ink`: the towers. `godot/ui/tools/shots.gd`: every screen. `battle_screen.tscn -- --shots <dir>`: the battle.
- `--art=ink|warband|classic` on the command line, or Settings > Debug > Art set (not in the builds: docs/art-sets.md).

## Cost

Measured 2026-12-24 on a computer without a graphics card (the software driver, 960 x 540; other work ran at times, so frame times are rough).

| | Warband | Ink Legend |
|---|---|---|
| Building, 8 buildings on a full board: draw calls, triangles, frame | 1,106, 398,000, 1,040 ms | 1,022, 516,000, 1,340 ms |
| That board in a fight with 24 units | 1,043, 352,000, 900 ms | 938, 548,000, 1,020 ms |
| 60 units at level 10, no board | 508, 407,000, 446 ms | 361, 817,000, 795 ms |
| Textures in memory in that fight | 493 MB | 460 MB |
| Opening the battle screen (`start()`) | 20 to 22 s | 2 s |
| A building's first showing, on average | 1,600 ms | 52 ms |
| A unit kind's first showing, on average | 27 ms | 12 ms |

So it has fewer draw calls and opens faster, but about twice the triangles in a crowd. Scripts take about the same time. **It hasn't been measured on a real
graphics card or a Steam Deck.**

## Limits

- Light copies: a unit up to 5,600 triangles at level 1 and 7,200 at level 10 in its own element (the Ashen Warlord 12,000), a building 6,000 and 8,000. Each is drawn twice.
- Near the ground a building's body stays on its tiles (5 cm at most); what an element grows may stand out 16 cm, and so may eaves.

- The simple (OpenGL) renderer, which Godot falls back to on a machine without Vulkan, Metal or Direct3D 12, has 256 places (64 on some) for instances with
  `instance uniform`s and leaves out the bodies past that; an instance once handed one keeps its place until it is freed (Godot issue 110141). A co-op fight with four
  full bases went past it (2026-12-31: units showed only their rings). So there no ink model has any: a unit wears its own copy of its look's material while
  it flashes, is frozen or cloaked, or burns away (`ink.gd` `feel()`, `ink_*_plain.gdshader`). The usual renderer has room for 4,096 and its units use instance uniforms.
  Never call `set_instance_shader_parameter` on an ink model outside `ink.gd`. `places_test` checks it.

## Pictures kept as files
The title picture (`godot/ui/theme/textures/splash_art.jpg`) is taken of
the ink models by `godot/ink/tools/ink_art.tscn`; `tools/blender/ink/splash.py` draws the title's sky and land behind them.
