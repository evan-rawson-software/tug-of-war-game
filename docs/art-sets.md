# Art sets: Ink Legend, Warband and Classic

The game is drawn in **Ink Legend** since 2026-12-23: `docs/ink-legend.md` has all about it. This page is about the two older sets, which can still be switched on.
Warband also stands in for any unit, building or tower whose ink model is missing, and its clips and hit frames are what the ink units are made to.

The units are Blender models, and there are two older sets of them. Evan asked for new art with "Warcraft 3 vibes"
and to keep the old art too, with a debug option to switch between them while testing. Both sets draw the same units
in the same battles; nothing about the rules changes with the art.

| Set | Made by | Files | Default |
| --- | --- | --- | --- |
| **Warband** (second set) | `tools/blender/v2/` (see its `ART.md`) | `assets/units/v2/<slug>.glb` (full), `assets/units/v2/lod/<slug>.glb` (light), `assets/units/v2/meta/<slug>.json`, `assets/units/v2/previews/` | until 2026-12-23 |
| **Classic** (first set) | `tools/blender/units/` | `assets/units/<slug>.glb` (full), `assets/units/lod/<slug>.glb` (light), `assets/units/previews/` | |

`<slug>` is the unit's name in lower case with spaces as underscores (`Winterguard Knight` is `winterguard_knight`).
`assets/units/index.json` lists the units (both sets use it). The battles draw the light copies (about 2,300 to 3,600
triangles, up to 4,400 for the siege engines and giants, a 512 texture); a unit's little stage on its building's sheet draws the
full model. `tools/blender/lod_cut.py` cuts the light copies and keeps their thin parts (hammer shafts, bowstrings, spears, arms),
which used to shrink to slivers; `godot/tests/unit_models_test.gd` fails when something a unit holds is lost again.

## Falling back, unit by unit

An ink unit without a model falls back to Warband, a Warband one to Classic, quietly. The fallback goes by the model file alone; it doesn't read the meta json.

The 10 units of the Beastkin and the Automata were never made in Classic, so Classic art draws their Warband models (`assets/units/v2/index.json` lists
them); their 12 buildings have simple Classic models. Without a Classic model of his own is also the Ashen Warlord, the last boss's second phase; before 2026-12-23 he borrowed the Wight's.
So are the units and buildings of the first four commanders: the Clansman, the
Champion's Dais and the Mustering Field; the Spiresinger, the Stone Titan, the Singing Spire and the Titan's Cradle.

The later commanders' (Ysolt, Pell, Ozrith) and the unique buildings have models only in Ink Legend. In the two older sets they borrow the model of the
building and the unit named under `look` in `godot/data/game_data.json` (`godot/battle/lent.gd`).

## The switch

- **Settings > Debug > Art set: Ink Legend | Warband | Classic** (`debug.art_set`). It takes effect at once, and remakes the board, towers,
  stage scene and pictures too.
- **Command line**: `--art=ink`, `--art=warband` or `--art=classic` overrides it.
- The Windows and Linux builds leave both older sets out (`export_presets.cfg`: their models, the painted lane and base; 130 MB of a zipped build on 2026-12-31). There the game is
  always Ink Legend, whatever the setting or `--art` says (`battle_units.gd` `older_art()`), and Settings has no Debug page. In the project, both sets are still there to switch to.
- In code: `battle_units.gd` `wanted_art()`.
- The viewer pages: `tools/model-viewer.html?unit=<slug>&art=warband|classic` (a picker beside the unit picker; a unit with no
  Warband model shows its Classic one and says so; an Ability button when the model has that action) and
  `tools/art-compare.html` (every unit's pictures in both sets side by side, each opening the viewer). Serve the folder over http.

## The meta json (Warband only)

Written by `tools/blender/v2/kit.py` (`finish(..., hit=, ability_hit=)`) next to each Warband model:

```json
{ "slug": "grunt", "hit": 10, "abilityHit": 21, "actions": { "idle": 60, "walk": 24, "attack": 26, "ability": 36, "die": 50 }, "tris": 9698 }
```

- `hit`: the attack frame (24 a second, from frame 0) on which the blow lands, the arrow is loosed or the shot leaves.
  The game lines up the attack's hit frame with the moment the battle deals the damage. It reads the frames from this
  file; the Classic set's are the `HIT` table in `godot/battle/battle_units.gd`.
- `abilityHit`: the same for the `ability` action (the moment the spell leaves, the ground is struck, the roar peaks).
- `actions`: each action's last frame (checked against the model by `godot/tests/unit_models_test.gd`); `tris`: the full model's
  triangles.

## The models

Both sets follow the same rules (`tools/blender/README.md`): one mesh, every vertex bound to exactly one bone (rigid),
materials named `Team...` (team colour), `Glow...` (element colour) and the painted rest, sharing one texture; facing
+Z, standing on the ground. Required actions: `idle` and `walk` (loops), `attack` and `die` (once). Warband models
add more bones (capes, plumes, banners, tails: still one bone per vertex) and an optional fifth action, `ability`.
Archers and siege engines need a bone for their shots to leave from (`arrow`, `load`, `flash`, `barrel` or `tip`).
Sizes: Warband models stand within about 10% of their Classic heights; the game's scale (`METRE` and `SIZE` in
`godot/battle/battle_units.gd`) is the same for both.

## The ability clip

`battle_units.gd` `play_ability(unit id)` plays a unit's `ability` clip once, then blends back to walk or idle. A model
without the clip plays its attack. The rules never wait on it: a battle plays out the same with either set, or with no models at all.

`battle_abilities.gd` starts it on twenty of the ability events in `st.fx` (`docs/unit-abilities.md`): `spears`, `challenge`,
`consecrate`, `howl`, `bristle`, `harpoon`, `breach`, `feast`, `stomp`, `dig`, `surface`, `pounce`, `trample`, `reassemble`, `mirror`, `lure`, `meltdown`,
`song`, `snare`, `wake` and `hook`. Every other unit keeps its plain attack.
High-level shooters, casters and siege engines also use it as their flourish: see `docs/unit-looks.md`.

`play_ability(unit id, clip)` plays another one-off clip instead. The Burrowback has one, `dig` (0.5 s: it dives under), beside
its `ability` (it bursts out of the ground): the `dig` event plays it where the unit dug in, and `surface` plays `ability`. What the ten Beastkin and Automata units' `ability` clips show, with the key frame
at 24 a second: Cinderfox spins and sweeps its burning tail (14), Burrowback surfaces (5), Duskpanther pounces (14), Stormcrow
caws and flares its wings (13), Rimehorn rears and stamps (13), Coldsteel Sentry kneels for a heavy shot (17), Cobblekin
puts itself back together from a pile (10), Spark Drone throws a bigger spark (14), Decoy raises and flashes its mirrors (9),
Furnace Golem opens its grate and boils over (18). The Clansman beats his axe on his shield twice and howls (20); no ability event starts it.

The Spiresinger lifts her staff in one long note while three
rings of light climb off her (12), as she calls the tower; the Stone Titan heaves itself up from its knees and throws its arms wide (12), as it wakes.

## Commander portraits

Since 2026-12-27 the game's pictures are drawn in ink from these scripts: `tools/blender/ink/portrait_ink.py` (docs/ink-legend.md). Below is how the people themselves are made.

`godot/ui/commanders/<id>.webp`, 512 x 640 with a clear background, made in Blender by `tools/blender/v2/commanders/<id>.py` with `portrait_kit.py`
(sculpted from soft shapes, rendered in Cycles, then painted over). `--quick` is a rough draft in half a minute, `--mid` a fine one in about a minute;
the real thing takes 5 to 10 minutes. Ilvane and Hadrum have a kit of their own, `portrait_kit_b.py` (faces from distance fields,
hair as strands; only `--quick`). The key light comes from the top left, and everyone faces a little to the right. Veyra and Oren (2026-12-31) are made with `portrait_kit.py`.

The Ashen Warlord (`the_ashen_warlord`) has a sixth clip, `emerge`: he strides out of the burst gate, starting about 1.9 m behind his place
(the root moves inside the clip), brings his blade down and roars. The battle plays it once, on real time, as the gate bursts
(`godot/battle/warlord.gd`). His meta json gives two more frames of it, `slam` and `roar`. His `ability` clip is his second blow, an
overhead slam that takes turns with the sweep of his `attack`, so its `abilityHit` is where that blow lands. His light copy may have
12,000 triangles and a texture of 1024: there is one of him, and he is drawn big.

## Buildings with Warband art
With Warband art, every spawner building shows one of its own units standing at the front left of its plinth's gate tile, the leftmost of the front row (the
unit's Warband light copy, in its standing pose, about 0.85 world units tall), so a
building reads as the unit it makes. Classic art shows the buildings as before. The placement ghost
and the card pictures leave it out.

## Warband buildings and tower
- Models: `assets/buildings/v2/<id>.glb` (full), `lod/<id>.glb` (light, about 2,500 to 6,300 triangles; `godot/tests/building_models_test.gd` checks that their posts, poles and spikes are whole),
  `meta/<id>.json` (`top`: height above the plinth top; `crest`: [x, up, toward the camera] of the highest point, where
  the level crown goes), `index.json`, previews. Built by `tools/blender/v2/buildings/` (brief: `tools/blender/v2/BUILDINGS.md`).
- A building model's origin is the middle of the plinth's top; 1 unit = 1 tile; front toward +z, with the origin in the
  middle of the box around the building's shape. Nothing is scaled: a model whose meta has a `shape` (the shape's rows joined with `/`)
  equal to the building's stands as it is, and an older one is fitted onto the shape until it is rebuilt (docs/building-models.md, "A
  model on a shape it wasn't made for"). The game still draws the plinth, team edge and level trim.
- The tower: seven looks, `tower_0.glb` (as it starts) to `tower_6.glb` (every upgrade), built by `tools/blender/v2/buildings/tower.py`, and
  in each file the keep in six states: meshes `d0` (whole), `d1` to `d4` (life down to 80, 60, 40 and 20%) and `d5` (fallen).
  There are no light copies (3,800 to 12,700 triangles a state, one 2048 painting a level, `tower_N.jpg`, compressed on import). `meta/tower_N.json` holds `gem` (how high the whole
  tower's crystal floats), `wall` (the wall's top) and `states`: for each, `torches`, `fires` ([x, up, toward the front, size]), `smokes`, `gem` (where the
  crystal floats now) and `tris`, in the model's metres (the lane draws it at 0.8).
- `godot/battle_ui/building_models.gd` draws a building from its Warband light copy (the full model
  in the selection portrait) on the Classic plinth, team edge and level pieces, with the meta's top and crest, and the
  unit at the door from `assets/units/v2/lod/` (left out of the placing ghost and the card pictures);
  each glb is loaded once, its meshes copied without the skin and merged into the look's one mesh
  (`shaders/warband_paint.gdshader` colours Team and Glow). `godot/battle/battle_tower.gd` draws the towers on the lane (`docs/tower.md`) and gives look 3, fallen, to the
  scene at a run's end. A missing or broken file falls back to the Classic drawing. The
  art set is `battle_units.gd`'s `wanted_art()` (`--art=warband`, else Settings > Debug), and switching it remakes the
  board, towers, stage scene and pictures at once.
