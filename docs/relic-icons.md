# The relics' icons

Evan, 2026-12-25: "Give all of the relics better icons. Maybe in the same art style as the 3d models". So each relic is a small Ink Legend model (`docs/ink-legend.md`, `tools/blender/ink/INK.md`), drawn by the
game's own ink shaders and kept as a picture. A script makes each one: `tools/blender/ink/relics/<relic id>.py`.

    RELIC_OUT=/tmp/relics /home/claude/bl/bin/python tools/blender/ink/relics/r_bell.py                      # the model
    xvfb-run -a godot --path . --rendering-driver opengl3 res://godot/ink/tools/relic_icons.tscn -- --in /tmp/relics --ids r_bell      # drawn on black and on white
    /home/claude/bl/bin/python tools/blender/ink/relics/compose.py /tmp/relics godot/ui/relics r_bell                                 # cut out, with a pale edge

`godot/ui/relics/<id>.png` is 256 a side; `godot/ui/relics/small/<id>.png` is 128 a side with a heavier pen, for the relic row (40 px, 27 on a Steam Deck). `Icons.relic()` picks. A new
relic needs its script and its two pictures (with `mipmaps/generate=true` in their .import files), and nothing else; `godot/tests/relic_icons_test.gd` checks them.

## What makes a good one
1. **It must read at 24 pixels.** One object, said by its outline, filling the picture. Two or three big colour areas that stand apart in lightness; big shapes, few of them. Whatever is thinner than .05 is gone at that size.
2. **It shows its name first, then what it does.** Add the effect only as one bold thing (the hammer's sparks, the hook's wings).
3. **Nothing looks like its neighbour**: not its outline, and not its main colour with a similar outline.
4. **Families.** The relics that count as one more of a faction or an element hang on `plaque()`: a gold ring round the faction's colour, or round the element's darkest shade. The object stands in front, in colours that stand out from
   that disc, about .8 across, with one or two points past the ring; some of the disc must show on both sides. No other relic has a round plate behind it.
5. **It is as good as the units**: wedges and keels, tapered strokes, black between shapes, a turn of 15 to 30 degrees that shows its depth, gold (`metal`) as the trim that ties the set together.

6. **Boons** (an Endless run's, `boon_<id>`, `Icons.boon()`) are made the same way and stand on `crest()`: a six-sided plate in a gold frame, a colour of its own for each, so that none is taken for a relic.

Light comes from the upper left. `field` is the `col` colour (cloth that doesn't sway), `el` / `dark` / `glow` the element's. The vertex value `free` (paint_free, 1 heart to 0 edge) cuts `el` into its bands of colour.

## How they were tried
2026-12-25, when there were 31 relics: three readers who had never seen the game got them at 24, 36 and 130 pixels, unnamed. Given the names, one matched all 31. The eight that they found hardest were redrawn, and a fourth reader named 28 of the 31 objects unprompted: Ember Heart and Infernal Brand looked alike,
Thunder Horn was a swirl, Bloodtusk Totem too busy, Silverleaf Circlet a flower, Skyhook Charm an anchor, Old Smith's Hammer an axe or a brush, and nothing in Keystone said tower.
