# Ink Legend: how its units are made

Evan picked this style on 2026-12-23 from a page of samples (the Winterguard Knight and his keep) and asked for every unit and building in it, "the same quality as the sample".
A graphic novel's cover come alive: **flat colour in hard steps, solid ink shadows, pen lines of varying weight, few big sharp shapes.** No textures, no gradients, no noise.
The knight (`units/winterguard_knight.py`) is the sample, and the bar: read his script first, then look at your unit beside him at the same size.

Everything here is original art. Take nothing from another game's characters, armour, logos or emblems.

## What makes it good

1. **Silhouette first.** One idea you can say in five words ("a hunched wall of shoulders", "a scythe with a coat"), pushed hard. Fill the unit in black: is it still that unit, and no other?
   From the battle camera (42 degrees down, a figure about 80 pixels tall, side on, facing right or left) the outline and the two or three biggest colour shapes are all there is.
   Never the knight with other parts: its own proportions, stance, headgear, cloth, weapon.
2. **Big, medium, small.** Three or four big plain areas, some medium pieces, and small detail in only a few places (face, hands, belt, weapon). Leave plain areas plain: the light and the ink shadow draw them.
3. **Every form is a wedge with a keel**, every growth one pointed stroke. Rings for limbs come from `kr` (a sharp front edge), not round tubes. Taper everything; nothing ends blunt that could end in a point. Curves run in one long S through the figure.
4. **Dark accents.** Black (`ink`) between shapes: neck, joints, under plates, eye sockets, inside sleeves and mouths. Faces are a few cuts: a brow, a black eye with a hard light in it (`glow` or `mark`), a nose plane, a mouth line. No mannequin faces.
5. **The team's colour is the largest or second largest colour, seen from the front, the side and the back** (`team` cloth that sways, `field` for fixed team colour: shields, saddles, painted plates). Red against blue is how a player reads a battle. About a third of what you see from above.
6. **Element** reads from the kit: crest, shoulders, weapon, sign, then edges and the great growths. Its own element should also be in the unit's own idea (a fire breather's tank, a storm caster's rods) with parts in slot `el`, `glow` or `dark`
   in `base`: they take whatever element the game gives the unit, so use shapes that suit any (a flame shape stays right only in `E_Fire_*` groups).
7. **Rarity is metal** (slot `metal`: copper, silver, gold). A unit comes in one rarity: Bronze plain and sturdy with a little copper trim; Silver layered, pointed, a longer cloak; Gold crowned, three layers, broad gold edges. Build only its own (`R_<tier>` groups aren't needed: put everything in `base`).
8. **Finish**: `W_0` (only when worn): arrows stuck in it, cracks (black strokes), a bandage, a broken tip: two or three pieces. The shader fades, scratches, muddies and tears by itself. `W_2` (flawless) can stay empty: the shader draws the foil.
9. It **moves** with the old model's clips. Shapes must hold up at the extremes of the attack, ability and die clips: no gaps at joints (overlap limbs, put `ink` in the joint), nothing poking through cloth or shields.

## Heroes
A hero building sends out one person with a name (Evan, 2026-12-29: "a set of new gold rarity buildings called hero buildings"). Among fifty soldiers a player has to find him at once and know him by his outline.
1. **A person, not a soldier with more gold.** A face one remembers, bare or half masked: age, hair, a scar, a look. Hair, beard or horns are his own and part of the outline. No helmet that hides him.
2. **One great thing that is his alone**, as big as he is or nearly: Brunna's hammer, Drogath's stone jaw, Aurum's shield. It is the outline, the weapon and what the building shows.
3. **Gold in few, broad pieces** (slot `metal`), on the great thing and near the head, never as filigree all over: he should be the only one on the field with gold that large.
4. **The team's colour in one big moving piece** (a cloak, apron, coat, sash) that is longer than a soldier's, and once more in front. In co-op it is the player's own colour, so it has to carry him alone.
5. **Uneven**: one shoulder, one sleeve, one braid thrown back. Soldiers are symmetrical, people aren't.
6. His own element is in the great thing (`E_<Element>_0` is already rich at level 1); at level 10 it takes him over.
7. **Size**: the game draws every hero 1.25 times as big and puts a gold ring with four points under him, so leave the ground plain (no ring of your own; `feet` of the kit stays). Model heights: Corvin 2.15, Brunna 2.25, Linnea 2.2, Morthen 2.3, Ixara 2.15, Saela as Frostwing's elf and wings 2.2 wide,
   Drogath 2.95, Aurum 3.0. No taller: times 1.25 that is as high as anything on the field may be.
8. His building may send only him, so it is his home: his great thing stands on it at building size, and nothing on it could be another's.
Triangles as for a unit, light copy up to 5,500. Moves: `docs/unit-moves.md`, "Heroes". `InkUnit('brunna_thunderhand', ..., old='frostbreaker')` takes the skeleton and first clips of a unit built like him; rarity, element and tiles come from `heroes.json` until the game's data has them.

## Factions that are not in the game yet
`factions.json` lists the buildings of the Dragonkin and the Tidefolk with their element, rarity and unit (its numbers are guesses, for the walk and the blows). `ink.py`, `ink_build.py`, `moves.py`, `anim_film.tscn`, `battle_demo.tscn -- --hero <slug>`, the sheets and the two model tests read it,
so a unit or building can be made and tested before the rules are there; what `game_data.json` has by the same id or unit counts instead. A building without a `shape` there can't be built yet: its shape comes from the rules.

## Size and budget

- Same height as the old model within 10% (the build warns), feet on z = 0, facing -Y, metres. Hit areas and tile sizes are the game's: a figure must not become much wider or deeper than the old one either.
- Triangles at level 1 / 5 / 10 with its own element: about 8 to 11 thousand / +0.5 to 1 / +1.5 to 2 (`tris` in the build line; top at most 15,000; giants, riders and siege engines 20,000). Every triangle is drawn twice (the pen line). Few, big shapes.
- The light copy (battles) is cut from the same parts to about 3,000 (siege, riders, giants 4,000: `finish(light=4000)`). Mark small things with `detail(part)` so it leaves them out, and shapes that carry the outline with `keep(part, 2)`.

## A unit's script

```python
"""Grunt, Ink Legend: <the idea in a sentence>."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
U = InkUnit('grunt', {'chest': (0, -.05, 1.34), ...})   # new places for the old skeleton's bones; a bone you leave out moves with its parent
U.palette(skin=('#8a9c4c', '#53652f', '#26301f'))       # your own colours for the free slots: light, middle, dark (ink shadow)
U.use('base', 'chest'); torso = T(loft([kr(...), ...], smooth=50), 'skin', 1.2)
...
U.kit(crest={'at': ...}, shoulders=[...], weapon={...}, sign={...}, back={...}, feet={})
U.finish()                                              # clips from tools/blender/v2/units/grunt.py, played on the new skeleton
```

`InkUnit(slug, bones)` runs the old script's top (`tools/blender/v2/units/<slug>.py`) for its `BONES` (parent, place) and its `act_*` clips, and nothing else. Read that script: its header says what the unit is and what each clip does; `tools/blender/v2/ART.md` has a line on each unit.
Keep the skeleton's joints close to where they were unless you mean to change the proportions (longer legs, wider shoulders): the clips turn bones, and some also move them. Things held in two hands, riders and crews depend on lengths: change them little.
To change a clip, or to give one its own (a rigid old walk, a fixed pose): `finish(actions=[(name, fn(unit), loops), ...], hit=, ability_hit=)`, with `U.old['act_walk']` for the old one; the frames on which blows land must stay as they are.

- `U.use(group, bone)`: what follows goes in this group on this bone. `U.H['hand_R']`: where a bone is (its head).
- `U.chain(part, 'cape', 'cape2', 'cape3')`: soft weights along a chain of bones (cloaks, tails, manes, necks). `axis=(0, 1, 0)` shares by place along an axis.
- `U.soft(part, lambda c: {'hips': a, 'chest': 1 - a})`: any other blend (a belly, a skirt following the thighs). Everything else is rigid.
- Parts the game looks for on bones must stay there: head, chest (or `body`), arms, hands, feet, wheels, the weapon's bone, and the bone shots leave from (`arrow`, `load`, `flash`, `barrel`, `tip`). The build prints a WARN when one is empty.

### Strokes (`strokes.py`, `forge.py`)
`T(part, slot, ink)` tags a part: palette slot, and pen line weight (1 normal, 1.3 to 1.7 big outer shapes, .4 to .7 small ones, 0 none). Every part must be tagged; the helpers below do it themselves.
- `leaf(points, half widths, thickness, normal, spline points, slot, ink)`: the brush stroke: spikes, straps, horns, brows, blades, hair, feathers, fingers. Width 0 = a point.
- `loft(rings, smooth=)` with rings from `kr(centre, rx, front, back, keel, n)`: bodies, limbs. `limb(a, b, [(t, radius), ...], slot)`: a limb or armour round a bone. `tube`, `ball`, `plate`, `shell`, `ring` are forge.py's.
- `sheet(fn(u, v), nu, nv, thickness, slot, inner slot)`: cloth and curved plates with another colour inside; v runs from where it hangs to the hem (that end sways and tears).
- `cut(outline, y, slot, on=on_parts([...]))`: a flat sign laid on a surface. `star(...)`.
- Body pieces: `fist`, `grip_frame`, `greave`, `thigh`, `poleyn`, `shoe`, `pauldron`, `cape`, `tuft_ring`. They are the knight's: use hands and joints freely, but give your unit its own armour.
- `warp(part, fn(v) -> v)`, `move(part, d)`; matrices: `frame(origin, z, y)`.
Read the docstrings; read `forge.py` for the primitives' arguments.

### Palette slots
`ink` black; `plate` cream armour; `metal` rarity's metal; `steel` blades; `iron`, `brass` other metals; `team` swaying team cloth, `lining` its inside; `field` fixed team colour; `mark` cream signs; `cloth`, `clothD` (sways; plum by default), `leather`, `fur` slate fur, `hair`, `skin`, `skinD`, `hide`, `flesh`, `bone`, `wood`, `stone`, `leaf`, `dirt`, `own`, `ownD` free;
`el` element stroke, `fly` loose element piece that bobs, `dark` the element's dark matter (charred, copper, stone), `glow` light in its colour.
Keep to about five colours a unit: the team's, one light, one dark, the metal, the element. **No blue, red or orange large areas other than the team's** (red demons go to wine and bone, or violet; the element parts are the exception). Faction moods: humans cream plate; dwarves brass and dark iron, big beards; elves pale moon silver, violet and leaf shapes;
orcs olive skin, bone, dark iron, hide; undead bone, grave black and plum rags; demons charcoal and wine skin, horns, ember cracks in slot `glow`; beastkin their own fur; automata brass, enamel plates, dark joints.

## The element kits (`kits.py`)
Every unit needs all seven (an event can change a building's element), and `U.kit(...)` builds them on your anchors: see `build_kits`' docstring. Each is drawn at the knight's size; `k` scales it, `rot` turns it.
- `crest`: over the skull (origin mid skull, arc radius .125 by .135). Every unit with a head has one: at level 1 it is what tells the element. For a hood, a beast or a machine put it along the spine, the neck or the roof. It must stand clear of hair, hats and horns.
- `shoulders`: two (haunches, wheels, or knuckles of a spine do as well). `weapon`: along the striking part; `'blade': False` keeps your own weapon at level 10 (hammers, bows, claws, guns). Only for swords, sabres and spear heads let the element's own blade replace what you put in group `blade_good` (and its notched copy, `blade_worn`).
- `sign` on something flat (a shield, a chest, a saddle cloth, a banner), `rim` on edges, `back` behind the shoulders (level 10; for flyers and beasts smaller, or along the spine), `feet` the ring on the ground (flyers: `None`).
- The unit's own element deserves more: add parts of your own in `E_<Element>_0/_1/_2`: shown from levels 1, 4 and 9. ("Level 5" and "level 10" on this page and in `BUILDINGS.md` mean the second and the third step.)
Level 10 must look mighty, level 1 clean. The kit may not hide the team's colour or the face.

## Build and look
`sheet.sh` is not in the repository: it stands for `godot --path . res://godot/ink/tools/ink_sheet.tscn -- --glb <file> --sheet <name> --out <png> [k=v ...]` (needs a display).
```bash
cd tools/blender/ink
INK_QUICK=1 INK_OUT=/tmp/<you> /home/claude/bl/bin/python units/<slug>.py 2>&1 | grep "INK\|WARN\|Error\|line"     # a few seconds: own element only, no shading
/home/claude/sheet.sh /tmp/<you>/units/<slug>.glb review /tmp/<you>/r.png        # three sides and level 10 beside the knight; battle size below
/home/claude/sheet.sh /tmp/<you>/units/<slug>.glb moves  /tmp/<you>/m.png size=230x260     # idle, walk, attack, ability, die
/home/claude/sheet.sh /tmp/<you>/units/<slug>.glb close  /tmp/<you>/c.png size=700x900 zoom=3 y=1.8 yaw=20      # the face; k=v: yaw pitch zoom y el lev roll team pose at
/home/claude/bl/bin/python units/<slug>.py 2>&1 | grep "INK\|WARN\|Error"     # the real one, into assets/ink (half a minute)
/home/claude/sheet.sh assets/ink/units/<slug>.glb elements /tmp/<you>/e.png size=230x300       # all seven elements at levels 1, 5 and 10
```
Look at every picture with the Read tool. Expect three to six rounds. **Then judge it as Evan would: is it as good as the knight beside it? Same confidence of shape, same clean ink, same richness? If it looks like a toy, a lump or a mannequin, go back.** Common faults: blunt cylinders for limbs; too many small parts of the same size; no black between shapes;
a face without a brow or eyes; cream or grey everywhere and too little team colour; thin sticks that shimmer (nothing under .012 thick at battle size); a pose of the old skeleton that is stiff (bend it: move bones); parts poking through in the attack or die clip; the crest buried in a hat.
