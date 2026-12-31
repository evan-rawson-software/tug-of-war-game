# Ink Legend: how its buildings are made

Read `INK.md` first: the style, the strokes, the palette and the bar are the same. The sample is Winterguard Keep (`buildings/h_frost.py`, Gold); `ink_build.py` holds everything a building script uses.
A building is seen from above (about 45 degrees, from the front) at 60 to 150 pixels a tile, among a dozen others. Its outline, its roofs and its one big idea are what a player sees.

## What makes it good
1. **One idea, pushed hard**, that says which building it is and what comes out of it: a stable that is a horse's head, a forge that is a dragon's mouth, the keep's gatehouse that is its knight's helm. The unit it makes should be readable from the building (its weapon, its helm, its beast, its colours).
2. **It is its tiles.** From above it fills its own shape: walls, wings, yards and towers run over every tile, and gaps stay open to the ground. Tall parts at the back, low ones in front, so nothing hides.
3. **Crooked and pointed, never boxy**: walls lean in and flare at the foot, roofs are steep hollow blades with prows, towers bend a little, ridges sag. Everything has a keel or an arris. No plain cubes, no straight cylinders. All cloth blows one way (`WIND`).
4. **Big plain areas**: a wall gets three or four broken joint lines (`stones`), not a grid; a roof a few pen strokes (`tiles`, `tw_tiles`). Black under eaves, in doors, between masses.
5. **The faction's colour is on the roofs** (slot `field`; hides, awnings and sails too) or, where a building has no roof, on big cloths and painted parts: the largest or second largest colour from above. No other large blue, red or orange. The team's colour is on the plinth's edge (`field` below 0.03 m) and on one banner: a building's cloth (`team`, `lining`) if it is about one banner's worth, else the game stands one beside it and the cloth is the faction's too (`Ink.has_banner()`). When the faction's own colour is gold (Dragonkin), a base full of gold roofs runs into one heap: give the big roof its element's hue as a fixed `skin` and keep `field` for hoods, hems and lower rows.
6. **Faction** (material and roof line): humans cream stone, steep blade roofs, shields; dwarves massive cut `stone` and `iron`, brass, squat, chimneys; elves pale living wood, leaf-shaped roofs, long curves, moon silver; orcs sharpened `wood`, `hide`, tusks and `bone`, crude iron; undead leaning grave stone, `bone`, black and plum rags, thorny iron;
   demons black rock (`own` in charcoal), horns, ember cracks in slot `glow`; beastkin the animal itself in rock, wood and fur; automata brass, enamel plates, gears, lamps. What lies on the roofs and ground may go in slot `snow`: it turns into whatever its element makes of it (ice, soot, moss, gold ...): use a little on every building.
7. **Element** through the kits, from level 1 in at least one big open **beacon** (a bowl, altar, hearth, pool, lantern) that the camera sees, a **sign** on a shield, banner or gable, and small **embers**; level 5 on ridges, lesser tops and the door; level 10 the highest part is taken over and the ground breaks open round the edge. Windows, runes, cracks: slot `glow`; loose or raw element matter in `base`: `el`, `dark`, `fly`. Joints (`joint`) light up from level 5 by themselves.
8. **Rarity is metal**, as on units: Bronze rough and sturdy with a little copper; Silver layered and pointed; Gold crowned, with gilded edges, more spires and flags, taller. A building has one rarity: put its parts in `base`.
9. **Finish**: `U.use('worn')` cracks, arrows, boards, holes; `U.use('whole')` what a worn one has lost (merlons, a finial). A few of each.
A building never changes its shape as it levels.

## Rules of the board
- 1 m = 1 tile, z = 0 the ground on top of the plinth (which `InkBuilding` draws: slate, or `ground='stone'`, `'dirt'`, `'wood'`, `'leaf'`, `'own'` ...). Front is -Y.
- Below .42 nothing leaves the tiles; higher up at most .16 (the build warns). Growths of the kits are pulled in by themselves.
- A spawner's own unit stands at `U.door` (front left of the front row's leftmost tile, .2 wide, .85 tall): keep that spot free, or move it (`U.door = V((x, y, z))` before building, on a step, a wall, a stair: somewhere it stands well and is seen).
- Keep a spot of .12 free on the front right corner of the front row's rightmost tile, up to 1.1 high: the game plants a small standard there.
- Height about as the old model's (`top` in `assets/buildings/v2/meta/<id>.json`), within 25%: 1 to 4 tiles about 1.0 to 1.7, more tiles 1.3 to 2.2, Gold 1.8 to 3.3.
- Players turn buildings by quarters, so every side needs its windows, doors, joints and cloth; the light is worked out for each turn.
- Triangles at level 1 about 6 to 10 thousand, at the top at most 16,000 (a one-tile building 4 to 7 thousand). The light copy is cut to about 2,800: `detail(part)` for small things, `keep(part, 2)` for what carries the outline (thin posts, spikes, cloth: cutting chews up folded cloth). A cut set too low (`finish(light=...)`) can make the light copy bigger, since small parts are kept whole: read the count the build prints.

## A building's script
```python
"""Grunt Warrens, Ink Legend: <the idea in a sentence>."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
U = InkBuilding('o_earth', ground='dirt'); U.use('base')
...
U.kit(beacons={'at': (x, y, z)}, embers=[...], spires={'at': ..., 'r': .2, 'k': .8}, crowns=[...], ridges=[{'line': (a, b, 4), 'k': .7}], horns=[...], sign=shield(place((x, y, z), (.5, .45, .36)), 0), no_feet=[(x, y)])
U.finish()
```
- `Tw` (a crooked six-sided tower: `skin`, `p`, `v`, `M` for windows and cloth), `roof` (a needle roof), `hallwalls` + `hroof` (a hall and its blade of a roof), `needle`, `crown_gallery`, `hoard`, `palisade`, `merlon`, `window`, `bowl`, `shield`, `hang` (banner down a wall), `pennant`, `flagpole`, `finial`, `ridge`, `crest`, `edges`, `spikes`, `capsnow`, `eave_snow`, `gable_snow`, `drift`,
  `stones`, `wallstones`, `rib` (a pen stroke), `dec` (a flat drawn shape), `crack`, `arrow`, `hole`, `box`, `beam`, and all strokes of `strokes.py` and `kits.py` (`slab`, `leaf`, `sheet` ...). They are the keep's: give your faction its own roofs and walls (a module of your own), don't build seven keeps.
- `place(at, k, rot)` makes a matrix; `frame(origin, up, facing)` another. The kits' anchors are in `InkBuilding.kit`'s docstring. Kits are drawn at the size of the Gold keep: `k` .5 to .8 on smaller buildings.
- For a face, a skull, a beast's head: loft it with `kr` rings and cut it with `leaf`, as the units do. You may take shapes from the unit scripts in `units/` and `race_*_ink.py`.

## Build and look
```bash
cd tools/blender/ink
INK_QUICK=1 INK_OUT=/tmp/<you> /home/claude/bl/bin/python buildings/<id>.py 2>&1 | grep "INK\|WARN\|Error\|line"       # own element only, no shading, no cast shadows
/home/claude/sheet.sh /tmp/<you>/buildings/<id>.glb review /tmp/<you>/b.png size=450x450        # as it stands, turned twice, level 10; worn red, from above, and the keep twice for comparison
/home/claude/sheet.sh /tmp/<you>/buildings/<id>.glb single /tmp/<you>/s.png size=1000x800       # big; k=v: yaw pitch zoom y el lev roll team
/home/claude/bl/bin/python buildings/<id>.py 2>&1 | grep "INK\|WARN\|Error"                     # the real one, into assets/ink (about a minute)
/home/claude/sheet.sh assets/ink/buildings/<id>.glb elements /tmp/<you>/e.png size=260x260      # all seven elements at levels 1, 5 and 10
/home/claude/sheet.sh assets/ink/buildings/lod/<id>.glb review /tmp/<you>/l.png size=300x300    # the light copy
```
Look at every picture. Three to six rounds each. **Is it as good as the keep beside it, and could a player tell it from every other building at a glance?** Common faults: boxes; a toy house with a sign on it; too many small parts; nothing in the team's colour from above; a beacon hidden behind a roof; walls without black between them; thin sticks.
