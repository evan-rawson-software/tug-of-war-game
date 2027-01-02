# How units move

Evan, 2026-12-29: "Have an agent go over each unit and improve their animations". Until then the Ink Legend units played the old Warband clips: careful,
but small. Seen from the battle's camera a body moved 2% of its height in a walk and less than 1% standing still, and on about twenty units the feet slid,
because the steps were made for half the speed the unit has.

## What a good move is here

A figure is about 80 pixels tall, seen from its side and from 42 degrees above. Only big changes of its outline are seen.

1. **The feet stand still while they stand.** One loop of the walk carries the unit exactly as far as it goes in that time (`step(ph, stride, ...)`, `plant()`); the check says how far that is.
   Most units are fast: they run, with both feet off the ground for a moment. Only the heavy ones walk.
   Since 2027-01-01 everybody on foot goes at one speed (6, `CFG.walk`): 2.5 of the model's metres a second, 2.0 for a hero, less for who is drawn bigger (`SIZE`). So a fast unit's look is in quick, light,
   short steps, a heavy one's in few long ones. `moves.py --check` counts with that speed; a clip made for another one plays too slow or too fast.
2. **It moves in its own way.** Weight first (a brute drops into each step and the ground takes it; an imp never seems to touch it), then character: a limp, a stalk, a drill step, a scuttle.
   No two units share a walk with other numbers in it.
3. **A blow has four beats:** a wind-up that changes the outline (weapon up over the head, body turned away, 6 to 8 frames), the strike in 2 or 3 frames that starts from the hips and carries the body
   forward by a sixth to a third of its height with a real step, two or three frames where it *sticks*, and a recovery that is slower than the strike. Things on the camera's side, or behind the body, look lower
   than they are: a weapon that should tower goes over the head, not beside it, and points up rather than back.
4. **Two blows** (`attack`, `attack2`), struck in turn, that come from different sides or are different ideas (a chop and a rip upward; a bite and a claw). Shooters and casters: a second shot with another gesture, only where it suits them.
5. **It is never still.** Standing, the body breathes and shifts its weight by 2 to 4% of its height or more, the weapon more, and once a loop it does something of its own (sniffs, spits, tests an edge, looks round). The loop still closes.
6. **It falls because it was hit:** thrown or crumpled within the first 4 frames, down by about frame 28, one bounce, then still: from then on the battle sinks or burns it. No slow kneeling.
7. **Soft parts follow late:** capes, tails, hair, chains, straps on `secondary()` springs. They must not hide the legs in the walk or pass through the body when it lies.
8. **Fast and clean:** curves that flow through the poses (`play()` does), no pops at the loop's seam, no limb snapping, nothing through the ground by more than a few centimetres, hands on their shafts.

## The files

- `tools/blender/ink/moves/<slug>.py`: a unit's own `act_idle`, `act_walk`, `act_attack`, `act_attack2`, `act_ability`, `act_die` and any other clip it has (`act_dig`, `act_emerge`). What it leaves out stays the Warband clip.
  It runs with all names of the unit's old script (`tools/blender/v2/units/<slug>.py`) and of `moves_kit.py`, plus `U`, `H` (where the bones are) and `was` (its clips until now, with the Ink Legend script's fixes: build on them where they are good).
  `moves/grunt.py` is the example. Optional: `HIT`, `HIT2`, `ABILITY_HIT` (the frames blows land on), `STRIDE` (metres a loop, for wheels, hops and flyers' feet).
- `tools/blender/ink/moves_kit.py`: `plant` (both feet solved, whatever the hips do), `step` (one foot of a walk or run), `grab`/`hold` (a hand on a point), `loop`, `play` (poses in, every frame solved), `cyc`, `line`, `bump`, `ring`.
- `tools/blender/ink/moves.py <slug>`: builds the clips and puts them into the finished models, meshes untouched; then says what is wrong with them. A full build of the unit gives the same clips.
- The game: `battle_units.gd`. The hit frame falls on the tick the damage is dealt, whatever the clip; a clip longer than 0.8 of the unit's interval plays faster. `attack2` alternates with `attack`. The walk's rate follows the unit's speed and `stride` in its meta.
  `unit_flinch.gd` bends a struck unit's trunk, head and arms on top of any clip, so clips need no flinch of their own. Champions, high levels and split pieces are the same clips on another scale.
- `moves/_*.py`: helpers by kind of body: `_human`, `_elf`, `_dwarf`, `_demon`, `_undead`, `_clock`, `_four` (four legs), `_ik` (leg solving), `_small` (a whole figure turned about its middle), `_fly` (hoverers and birds), `_wings` (big flyers with riders), `_siege` (engines on wheels with crews).
- `battle_abilities.gd` `SOON`: an ability clip whose throw or stamp must be seen with its effect starts that many seconds before its key frame.
- Not animated beyond their old clip: the Cinderfox's and Grunt's `ability` (the game never plays them).
- Warband and Classic keep their clips.

## Heroes

A hero (the one unit of a hero building) has several abilities, so in place of `ability` it has **a clip for each, named like the battle event that calls for it**: Brunna's `clap4` and `hammer`.

- In `moves/<slug>.py`: `act_clap4`, `act_hammer`, and `MOVES = {'clap4': (12, .06), 'hammer': (10, .04)}`: the clip's key frame, and how many seconds after its event that moment comes. An effect that is seen at once
  wants a small number (the clip then starts late, past most of its wind-up, so put its strongest picture on the key frame and spend the time after it); a storm that lasts wants a bigger one. A plain `12` means .08.
- `moves.py` writes them into the meta (`moves`). In the game `battle_units.gd` `play_move(rec, event)` plays the clip and `battle_abilities.gd` calls it for every event that names the unit (`id`), so a new ability needs no
  list: give its event the clip's name, or the clip the event's. An event without a clip of its name does what it does for any unit.
- `retime(fn, (0, 0), (15, 11), (40, 28), (56, 38))` in `moves_kit.py` plays a clip at another pace: made at leisure, then cut to a fight's length, the great moment last.
- A hero who casts and has one of the bones shots leave from (`load`, `tip`, `loop` ...) sends them from there: Linnea's and Morthen's `load` has no parts and moves to the free hand for the second blow. Ixara's right ring (`loop`) is gone from her hand from the hit frame until frame 15. What flies is her own ring, and Brunna's own hammer (`godot/battle/thrown_weapon.gd` draws the unit's model with that bone alone).
- A move starts and ends near the idle stance and runs .5 to 1.2 s (1.6 at most). It takes the place of the walk or blow under it, and a second one cuts the first short.
- What the two threads that make them agreed on; the rules' own events win, and renaming a clip is renaming its function:

| Hero | Clips beside idle, walk, attack, attack2 and die |
|---|---|
| Brunna Thunderhand | `clap4` ground slam, `hammer` throw and catch (the bone `hammer`, which the game empties while it flies) |
| Drogath Stonejaw | `cleave` wide cut, `roar` |
| Corvin Vale | `blink` steps out of smoke, `parry`, `execute` finishing thrust |
| Aurum | `challenge` shield slam (Taunt), `field` its chest opens, `rebuild` gets up out of the heap that `die` leaves |
| Linnea Greenbough | `bark` staff up (Living armor; not `mend`: that event comes with every blow of a healer and would replace her blows), `roots` staff into the ground |
| Morthen Coldgrave | `cast`, `blizzard` both arms up |
| Ixara Flamedancer | `throw` with a spin, `inferno` long spin with the blades in a ring |
| Saela Sunfeather | `dive`, `sunburst` wings spread wide |
| Kaelith Embermaw | `breath` neck shot out low, fire (his own, bone `flame`) from his right to his left; `wings` crouch, off the ground at frame 9, down on one knee behind the fang at 19 (.50 s after its event: the game carries him between the two); `dragonform` ends on its open pose at 1.15 times his size, for the game to put the Dragon there on its last frame (28, 1.17 s after its event) |
| Kaelith's Dragon form (`kaelith_dragon`; not in the game's data, a row in `factions.json`) | `breath` as his own: the neck coiled back, then out low, fire dragged from his right to his left (bone `breath`, key frame 9). Every clip starts and ends reared up with wings and claws open, the pose `dragonform` ends in. `attack` is the fang on his tail, over his own back; `attack2` claw and jaws. Drawn as a hero, 1.25 times as big, he stands a fifth taller than the Dragon |
| Nereza Deepcaller | `dragunder` the crook turned over and hooked into the ground as her tallest arm slams down, then hauled in; `grasp` she and all three arms reach out like one hand, then she leans away and pulls (the key frame is where the pull starts); `kraken` she rises, the arms tower up at two to three times their size and crash down, two ahead, one behind (.45 s after its event, or it would start past the rise) |

- Aurum's `rebuild` begins in the heap that `die` ends in, so the rules have to leave that heap lying (a dead unit is sunk or burnt otherwise), and send the event when it starts to rise: it stands 1.25 s later.
- `anim_film.tscn --units brunna_thunderhand --strip` has a row for each move; `--move clap4` films one alone. It, the checks and the build know the heroes from `tools/blender/ink/heroes.json` until the game's data has them.

## The Sleeping Giant
He is of no faction, element or building, and has three clips no other unit has (`moves/sleeping_giant.py`, played by `godot/battle/sleeper.gd`):

- `sleep` loops, on his back; `flinch` is played over it as he is struck, once a second at most. Both begin and end in one pose, which `wake` begins in and `idle` follows, so a change of one is a change of all three (`unit_models_test.gd`, `_giant`).
- In these clips he lies behind the spot he will stand on: his feet stay near it and his middle is `AWAY` metres of the model behind. `sleeper.gd` has the same number, and moves him back to the middle of the lane, and turns him to the other side, while he takes the last steps of `wake`.
- `wake` runs as long as the rules give him to get up (`rise` in the twist's numbers); another time there stretches or squeezes it.
- His cloth is grey while he sleeps (`Ink.NEUTRAL`), and his side's colour runs into it as he gets up. In a team it is the whole team's blue: he is nobody's in particular.
- He is 11.5 world units long and drawn at `SIZE` 2.75; on a team's lane he sleeps longer (`TEAM_WIDER`) and stands a little taller. His light copy has 9,500 triangles, since there is one of him and he is seen big.
- To see him: `battle_demo.tscn -- --giant 0/26 --shots <dir> --shot a:t=27,gx=1,zoom=0.5` wakes him 26 seconds in, on your side (1: on the enemy's).

## Looking at it

```bash
cd tools/blender/ink && /home/claude/bl/bin/python moves.py grunt            # 5 seconds; the check follows
godot --headless --path . --import                                           # after every build, before the game shows it
godot --path . --rendering-driver opengl3 res://godot/battle/tools/anim_film.tscn -- --art=ink --units grunt --strip --size 240x220 --out /tmp/x      # rows: walk, blow, other blow, struck and dodging, ability, standing, falling
... -- --units grunt --size 480x440 --out /tmp/x                             # every frame, 24 a second (ffmpeg -r 24 -i f%04d.png)
```
