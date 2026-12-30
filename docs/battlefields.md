# The battlefield

Evan, 2026-12-26: "I like the ink legend battle background the best. I want to use it over the other styles. I want you to cut up the ink legend battle background into sections so it can be procedurally generated differently each battle. Generate a bunch more sections in the same style so you can sow them together. Don't be afraid to make the lane edges look a little less straight."

Every battle is fought on a mountain path in Ink Legend's look, put together from 107 sections. It is another one each battle. Looks only: `godot/tests/lands_test.gd` fights the same battle on several and gets the same result, and units walk where they always did. This replaced the five battlefields of 2026-12-23 (Painted Heroes, Toy Box, Living Element and Grim Steel are in git, up to `0a8e6327`).

## How one is put together (`godot/battle/lands/ink/`)

`deal.gd` deals it, `field.gd` draws it. The files with the sections:

| File | Sections | What |
|---|---|---|
| `path.gd` | 24 | ink on the floor: paving, cracks, ruts, puddles, a dry stream, raked gravel, bones, tracks. A wide lane has two to four rows |
| `far.gd` | 31 | the far side's edge and what stands on it |
| `near.gd` | 27 | the near side's edge and what hangs below it, and the lone rocks out in the gorge |
| `marks.gd` | 12 | the landmarks: one on the far side of every battlefield |
| `back.gd` | 9 | the mountains behind |
| `camps.gd` | 4 | the enemy's camp |

- **Joints.** A side's section ends straight (`a`), 2.4 m out (`b`) or 4.6 m out (`c`), and only like ends meet. Between its ends its edge goes where it likes, but never in over the walking ground. The whole side also sways slowly by up to 4 m. The rock, the path's rim and its ink line are drawn as one from end to end, so no joint shows.
- **The Outpost.** Its battle deals a bare shelf of rock (`LOOKOUT` in `far.gd`) into the middle of the far side, for the lookout to stand on, and the landmark beside it. No other battle has it.
- **Fit.** Sections are mirrored now and then and stretched by a third at most, so any length and width of lane is filled: solo, 2 to 4 players, and split lanes.
- **Themes.** Pines, bamboo, ruins, water, shrine, bones, crags. A battlefield takes its landmark's theme and a second one, and most of its sections come from those two. What lies between the towers is dealt first. Nothing comes twice while others are left.
- **The same for everyone.** Everything comes from the enemy's seed and `enemy.ground` (`Run.groundOf`: the map's number and how many stops deep), both whole numbers. So a co-op team, a loaded run and a battle fought again have the same battlefield, and nothing is saved. A run goes through the landmarks in its own order, so two fights in a row never have the same one. A battle without `enemy.ground` picks its landmark from the seed.

The numbers, themes and sections are Claude's choices.

## Two lanes, or more

Split Lane's battle has two, and The Sundered Field's one for each player, with drops between them (`battle_lane.gd` `Way`). The same sections are dealt as for any lane; `field.gd` moves the outer sides out by `apart(x)`, moves each path section out with its lane (`_part`), and cuts the ground on both sides of each gap's middle (`seam()`) along `hole()` (the rock's edge at the gap) and `lip()` (where the path begins behind it). The walls are `_cliffs`, with lone spires below (`_depths`), and the mist stands 4 m higher there, more in a narrow gap, so that it reads as open air (`ink_inc.gdshaderinc` `mist_up`). `whose` holds the players' colours, drawn along the gaps. See it with `ground_shots.gd --split 1`.

## What it was modelled on

How other games build maps from pieces (read 2026-12-26):

- [The Riftbreaker](https://www.gamedeveloper.com/design/systematic-chaos-procedural-map-generation-in-the-riftbreaker): big hand-made tiles whose edges carry a value, only equal edges join; props are dealt apart from the ground. The closest model.
- [Warcraft III](https://wiki.hiveworkshop.com/index.php/War3map.w3e_-_Terrain) and [StarCraft](https://wiki.staredit.net/wiki/Terrain_Format): tiles fit by corners or edges, with several versions of each against repeats.
- [Bad North](https://www.gamedeveloper.com/game-platforms/how-townscaper-works-a-story-four-games-in-the-making): over 300 modules, the same one never beside itself, some two cells wide.
- [Diablo](https://boristhebrave.com/2019/07/14/dungeon-generation-in-diablo-1): a variant isn't used again near its last use, and a level has one set piece. [Age of Empires II](https://docs.racket-lang.org/aoe2-rms/sections.html): big shapes first, small things last.
- [Wang tiles](https://ics.uci.edu/~majumder/vispercep/wangtile_texsyn.pdf): at least two choices for every joint are enough never to repeat. [Wave Function Collapse](https://github.com/mxgmn/WaveFunctionCollapse) wasn't needed: a lane is one strip, so matching ends from left to right always works.

## A new section

A row in `SECTIONS` of its file (length, ends, themes, the edge between) and a builder. `kit.gd` `Site` says how: x along the lane, z away from it, dice only from the `Site`. The rules are in `NOTES.md` there, and `lands_test.gd` checks them. Then look at it:

```
godot --path . -s godot/battle/tools/ground_shots.gd -- --out <folder> --seeds 1,2,3 --view lane,mid,back,menu --force "far:doorway;mark:old_sword"
godot --path . -s godot/battle/tools/land_shots.gd -- --out <folder> --do lane,hud,coop4,split
```

The first shows the field alone, the second always the same fight on it. Units, buildings and towers are not part of the battlefield.
