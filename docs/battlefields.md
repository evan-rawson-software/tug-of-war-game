# Battlefields

Evan, 2026-12-23: "I want you to implement all 5 of those and have it use different ones in various encounters so the battles feel a bit different". Looks only: `godot/tests/lands_test.gd` fights the same battle on each and gets the same result.

| Folder in `godot/battle/lands/` | What it is | Whose ground |
|---|---|---|
| `painted` | Painted Heroes: a raised stone road through a painted valley, with a waterfall | Humans, Beastkin |
| `ink` | Ink Legend: a mountain path with black outlines, above the mist | Elves, Undead |
| `toybox` | Toy Box: a jigsaw road on a desk, with a toy train | Dwarves, Automata |
| `element` | Living Element: a stone bridge over a glowing drop | Demons, and always the mid-run boss |
| `steel` | Grim Steel: a wet cobbled road past a burnt farm | Orcs, and always the last boss |

## Which one a stop gets

`godot/run/lands.gd` (the choices are Claude's):

- An enemy is met on its own faction's ground, unless the fight before it on that road was there. Then it is met on the faction's second ground, or the best one left.
- No road has the same battlefield twice in a row, the bosses' included. The stops of one floor differ where they can.
- On 400 random ways through 400 maps: none had the same one twice in a row, 84% met all five, and nearly all the rest met four. About two in three fights before a boss stand on the enemy's own ground.
- Nothing is saved. It is worked out from the map, so a run, its save, a save from before the battlefields and every player of a co-op team have the same one. `Run.battleSetup` puts it on `enemy.land`. The players of a team also get the same scenery, from the enemy's seed.
- The battle behind the title screen has one too, a random one each time the game starts. A battle without `enemy.land` (the unit pictures, many tests) is on the first field, the meadow of `battle_field.gd`.

## How one is made

`godot/battle/lands/land.gd` says what a battlefield can fill in: its light, fog, scenery, minimap light, the tone of your base's floor and Calm effects. Each folder's `NOTES.md` says how that one is built, its cost and its weak spots. A new one needs a folder with a `field.gd`, its name in `ALL` and a place in `HOME` in `lands.gd`, and its row above.

Units, buildings and towers are the same on all five, and are not part of a battlefield.

Pictures, always of the same fight (`--land`, and `--do` lane, close, build, coop, coop4, fog, scorch, map, menu and more; the file's header has them all):

```
godot --path . -s godot/battle/tools/land_shots.gd -- --land ink --out <folder> --do lane,coop4
```

On a computer without a graphics card the paintings are read uncompressed, because the software renderer needs seconds a frame for the compressed ones. Set `LAND_RAW=1` while changing a battlefield: its files are then loaded afresh, without an import.
