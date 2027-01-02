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

## Round the picture
Evan, 2027-01-02: "Make the relic tiles/cards look better. They are too plain compared to the building tiles/cards", and "The art of the relic icons is fine, its the surrounding that needs work". So every relic stands in a gilt shrine,
drawn in ink by `godot/ui/core/relic_frame.gd` (SVG, at the size it shows at: no files).

- **The outline says relic.** An arched top with a crest, where a building's card is square. Nothing else has it.
- **The colour says what it goes with.** A relic of a faction or an element stands on that one's colour (`ELEMENTS` has the elements' deeper than their badges, so the picture stands out), with its badge on the crest. One with a rule
  of its own stands on plum, which no faction or element has, with a gem. A new faction's relic takes its colour from `palette.gd` by itself.
- **Where:** `shrine()` and `ribbon()` on cards (`tile.gd` `_enshrine`, for a tile given `relic`), `glow()` when chosen, `niche()` on the sheet beside them, `token()` for a small one in a row: the top bar, the end of a run,
  Run history, the map's pop-up.
- **Boons and the other wares have frames of their own** (`ware_frame.gd`, the same functions, for a tile given `ware`; Evan, 2027-01-02: "Yes, do those too"). A boon is a cut gem in its plate's colour under a gold star,
  its name on a gold plate. Land, Bigger deck and New element lie on a market stall: a striped awning (green, blue, violet), hills, a card's back or a night sky behind them, and a wooden sign. On the sheet they stand in the same, wide.
- A count, or three lozenges where there is none, and the price stand under the ribbon, light on dark.

Pictures: `godot/ui/tools/relic_shots.gd` (`--only sheet` has every relic's card, `--only wares` the others). Test: `godot/ui/tests/relic_cards_test.gd`.

## How they were tried
2026-12-25, when there were 31 relics: three readers who had never seen the game got them at 24, 36 and 130 pixels, unnamed. Given the names, one matched all 31. The eight that they found hardest were redrawn, and a fourth reader named 28 of the 31 objects unprompted: Ember Heart and Infernal Brand looked alike,
Thunder Horn was a swirl, Bloodtusk Totem too busy, Silverleaf Circlet a flower, Skyhook Charm an anchor, Old Smith's Hammer an axe or a brush, and nothing in Keystone said tower.
