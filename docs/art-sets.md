# Unit art sets: Warband and Classic

The battle units are Blender models, and there are two sets of them. Evan asked for new art with "Warcraft 3 vibes"
and to keep the old art too, with a debug option to switch between them while testing. Both sets draw the same units
in the same battles; nothing about the rules changes with the art.

| Set | Made by | Files | Default |
| --- | --- | --- | --- |
| **Warband** (new) | `tools/blender/v2/` (see its `ART.md`) | `assets/units/v2/<slug>.glb` (full), `assets/units/v2/lod/<slug>.glb` (light), `assets/units/v2/meta/<slug>.json`, `assets/units/v2/previews/` | yes |
| **Classic** (first set) | `tools/blender/units/` | `assets/units/<slug>.glb` (full), `assets/units/lod/<slug>.glb` (light), `assets/units/previews/` | |

`<slug>` is the unit's name in lower case with spaces as underscores (`Winterguard Knight` is `winterguard_knight`).
`assets/units/index.json` lists the units (both sets use it). The battles draw the light copies (about 2,400 to 3,000
triangles, a 512 texture) and the full models on wide screens with small crowds.

## Falling back, unit by unit

Warband is being made a few units at a time, so any Warband unit can be missing. A Warband unit falls back to its
Classic model, quietly, when:

- its meta json is missing or does not read, or
- neither its light copy nor its full model loads (missing, or fails to read).

It tries the light copy first, then the full model (light copies are made last, so a unit can have only its full model
for a while). If its Classic model fails too, the drawn-in-code body (`src/units3d.js`) draws it, as before; and with no
WebGL 2, or a shader that does not build, every unit is drawn in code. `stats().looks` (in the console:
`Lane3D`'s stats, or `window.UnitModels.stats()`) shows each unit's set and, for one that fell back, why.

## The switch

- **Settings > Debug > Unit art: Warband | Classic** (`src/art-switch.js`, added to the Settings menu the way
  `src/access.js` adds its Accessibility section). It takes effect at once: the loaded models are thrown away (GPU
  buffers and textures freed) and each unit loads from the other set the next time it is drawn; until then it shows
  its drawn-in-code body.
- **Saved** in `localStorage` under `tow.art`: `warband` or `classic`. Anything else means Warband.
- **URL**: `?art=classic` or `?art=warband` overrides the saved choice and saves it.
- In code: `window.GameArt.set` (the set in use), `window.GameArt.choose('classic')` (switch, save and announce);
  the announcement is a window event `art-change` with `detail.set`, which `src/unit-models.js` listens for
  (`setArt(set)` on the battle's models does the reload).
- The tools: `tools/model-viewer.html?unit=<slug>&art=warband|classic` (a picker beside the unit picker; by default the
  saved choice; a unit with no Warband model shows its Classic one and says so; an Ability button when the model has
  that action) and `tools/unit-gallery.html?art=classic|warband` (the preview pictures of either set, each opening the
  viewer; without `?art` the gallery shows the drawn-in-code units as before).

## The meta json (Warband only)

Written by `tools/blender/v2/kit.py` (`finish(..., hit=, ability_hit=)`) next to each Warband model:

```json
{ "slug": "grunt", "hit": 10, "abilityHit": 14, "actions": { "idle": 48, "walk": 24, "attack": 24, "ability": 30, "die": 48 }, "tris": 6300 }
```

- `hit`: the attack frame (24 a second, from frame 0) on which the blow lands, the arrow is loosed or the shot leaves.
  The game lines it up with the moment the battle deals the damage. Classic keeps these in the `HIT` table in
  `src/unit-models-core.js`; Warband never uses that table. Missing: 40% of the way through the attack.
- `abilityHit`: the same for the `ability` action (the moment the spell leaves, the ground is struck, the roar peaks):
  it sets when the unit's glow pulses. Missing or `null`: 40% of the way through the ability.
- `actions`: each action's last frame (checked against the model by `tests/unit-models.js`); `tris`: the full model's
  triangles.

## The models

Both sets follow the same rules (`tools/blender/README.md`): one mesh, every vertex bound to exactly one bone (rigid),
materials named `Team...` (team colour), `Glow...` (element colour) and the painted rest, sharing one texture; facing
+Z, standing on the ground. Required actions: `idle` and `walk` (loops), `attack` and `die` (once). Warband models
add more bones (capes, plumes, banners, tails: still one bone per vertex) and an optional fifth action, `ability`.
Archers and siege engines need a bone for their shots to leave from (`arrow`, `load`, `flash`, `barrel` or `tip`).
Sizes: Warband models stand within about 10% of their Classic heights; the game's scale (`METRE` and `SIZE` in
`src/unit-models.js`) is the same for both.

## The ability contract

A unit's ability plays its `ability` clip once, from its first frame, eased in over 0.06 s and back out over its last
0.12 s to whatever the unit was doing (walking, standing, attacking), the way the attack and death blend in. A model
without an `ability` action carries on as it was. A frozen or stunned unit holds the clip where it is; a unit that
dies drops it (the death blends from the pose it had).

It starts when any of these happens (src/unit-models.js):

1. **The unit's own ability event** in `st.fx` (`{ k: 'ab', a: name, id: the acting unit }`, docs/unit-abilities.md),
   for the events that are a moment of their own: `spears`, `challenge`, `consecrate`, `howl`, `bristle`, `harpoon`,
   `breach`, `charge`, `lance`, `dive`, `gdive`, `snipe`, `execute`, `mend`, `harvest`, `grave` (AB_EVENTS). Events
   that come with every blow (`spray`, `pierce`, `quake`, `fling`, `drain`, `cinder`) keep the plain attack.
2. **Bloodlust**: the Grunt's `u.growth` goes up (a kill): it roars.
3. **Every fourth attack**, for a Warband unit whose ability has no event of its own (Mark, Burn, Sunder, Hex, Rune of
   Weakness, Tempest, Ice spikes, and the ones in the list above that come with every blow): that swing uses the
   ability clip instead of the attack, laid out so its key frame (`abilityHit`) lands on the blow.
4. **A direct call**: `models.ability(u)` (also `window.UnitModels.ability(u)` while a lane is up), with `u` the
   battle's unit. It plays on that unit's next drawn frame (if that comes within half a second).

`models.abilityTiming(unitName)` gives `{ clip, hit, dur }` in seconds once the unit's model has loaded (`hit` is the
key frame from the clip's start), for rules that want the effect to land on the key frame rather than when the clip
starts. The rules never wait on it: the battle plays out the same with either set, or with no models at all.

## For the Godot port

`battle_units.gd` (on the Godot branch) should do the same:

- Read the saved setting (`tow.art` there too: `warband` or `classic`, default Warband) and pick
  `res://assets/units/v2/` or `res://assets/units/` (light copies under `lod/`). A debug row in Settings switches it;
  switching frees the loaded unit scenes and loads the other set's.
- Fall back per unit: a Warband unit with no `v2/meta/<slug>.json`, or whose glb is missing or fails to import, uses
  its Classic model; then the placeholder body.
- Hit frames: Classic from the `HIT` table (port it as a dictionary), Warband from the meta json's `hit`.
- Play `ability` once (blend in 0.06 s, out over the last 0.12 s, then back to walk, idle or attack) on the same
  triggers as the demo (the 'ab' events listed above, Bloodlust growth, and every fourth attack for the Warband units
  without an event); a model without `ability` carries on. Frozen units hold the clip; death cancels it.
- The extra Warband bones (capes and the like) need nothing special: they are ordinary bones of the same skeleton.

## Buildings with Warband art
With Warband art, every spawner building shows one of its own units standing at the front left of its plinth's gate tile, the leftmost of the front row (the
unit's Warband light copy, in its standing pose, about 0.85 world units tall; src/buildings3d.js `guard`), so a
building reads as the unit it makes. Classic art shows the buildings as before. The placement ghost and
tools/export-buildings.html leave the guard out; the Godot port can place the same figure from assets/units/v2/lod/.

## Warband buildings and tower
- Models: `assets/buildings/v2/<id>.glb` (full), `lod/<id>.glb` (light, about 1,800 triangles; the tower about 6,000),
  `meta/<id>.json` (`top`: height above the plinth top; `crest`: [x, up, toward the camera] of the highest point, where
  the level crown goes), `index.json`, previews. Built by `tools/blender/v2/buildings/` (brief: `tools/blender/v2/BUILDINGS.md`).
- A building model's origin is the middle of the plinth's top; 1 unit = 1 tile; front toward +z, with the origin in the
  middle of the box around the building's shape. Nothing is scaled: a model whose meta has a `shape` (the shape's rows joined with `/`)
  equal to the building's stands as it is, and an older one is fitted onto the shape until it is rebuilt (docs/building-models.md, "A
  model on a shape it wasn't made for"). The game still draws the plinth, team edge, level studs, pennants, crown and path standard.
- src/buildings3d.js loads the light copies (the tower at once, the 36 buildings one by one from 2.5 s after start) and
  draws them still (no skeleton: every vertex follows one bone). A building whose model hasn't arrived shows its plinth and
  the model drops in; one whose file fails is drawn the Classic way. Team cloth takes the team colour, glow the element's.
- The tower (`tower.glb`): a 10.1-tall keep, crystal cradle at 9.75, torch points at the nodes `torch_L` and `torch_R`;
  src/lane3d.js and the 3D screens use it when it has loaded (`warbandTower(team)`), else the Classic keep.
- Godot: load the same files; place a building's model at the plinth top, turn it -90 degrees per quarter turn (0-3)
  and fit it as above; tint the Team material with the team colour and Glow with the element's.
- Godot port (done): `godot/battle_ui/building_models.gd` draws a building from its Warband light copy (the full model
  in the selection portrait) on the Classic plinth, team edge and level pieces, with the meta's top and crest, and the
  unit at the door from `assets/units/v2/lod/` (left out of the placing ghost and the card pictures, as in the demo);
  each glb is loaded once, its meshes copied without the skin and merged into the look's one mesh
  (`shaders/warband_paint.gdshader` colours Team and Glow). `tower_mesh()` gives the Warband tower to the lane
  (`godot/battle/battle_field.gd`, torches at `torch_L` / `torch_R`, the crystal at 9.75, the level studs on its
  parapet) and to the menu stage (title and market). A missing or broken file falls back to the Classic drawing. The
  art set is `battle_units.gd`'s `wanted_art()` (`--art=warband`, else Settings > Debug), and switching it remakes the
  board, towers, stage scene and pictures at once.
