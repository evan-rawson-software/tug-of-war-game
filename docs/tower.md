# The towers' looks

Looks only: nothing here changes a tower's life, damage, range or footprint. `godot/battle/battle_tower.gd` draws both towers.

## Whose tower it is

Evan, 2026-12-25: "Make the tower look unique per commander. Each commander has their own 3d tower model. In coop, there is a special tower model that looks like
several smaller towers, connected to each other, perhaps resembling a keep."

- Magra: tent upon tent between mammoth tusks. Ser Odrane: a knight with a plumed helm, a cloak and a planted sword. Ilvane: a lily on a singing stem between two harps.
  Hadrum: a stone king with a beard to the ground, whose crown holds the crystal. Ysolt: great coffins on end, back to back, and a hand of bone that reaches up between them for the crystal. Pell: a clockwork pattern-doll in a hoop skirt,
  the same mask all round it, two arms overhead whose callipers hold the crystal. Ozrith: a totem of stolen faces (lion, goat, serpent, night bird) cloaked in their sewn hides, with a maw open to the sky
  between two great horns. Fenja: a great timber wolf that howls at the
  crystal, with hunters' blinds hung from its shoulders and her tamed young at its feet. (Claude's designs, 2026-12-25 and 26.)
- Veyra: a pile of great coins with a dragon wound round it, who lifts the crystal over her horns. Oren: a ship left standing on end in the surf, whose figurehead, an old sea king, holds the crystal in his trident.
- The keep: a small round tower for each player, joined by walls round a yard, each with its own crystal, hat and shot point. It breaks as one tower, and each small tower takes its own player's element (Evan, 2026-12-28: every player picks their own).
- Solo: your commander's tower. Co-op: the keep, a small tower for each player. The enemy's is always the usual one, and so is yours without a commander.
- `Tower.kind_of(st, side)` picks it: `""`, a commander's id (`RUN.COMMANDERS`), or `keep2` to `keep4`. The files are found by name in `assets/ink/towers/`:
  `<kind>_0.glb` to `<kind>_6.glb`, `meta/<kind>_N.json`, `sun/<kind>_N_d0.png` to `_d5.png`. If any of the seven models is missing, the usual `tower_N` stands in,
  so **a new commander's tower needs only its files** and nothing listed anywhere.
- To make one: copy a script in `tools/blender/ink/towers/` to `<id>.py` (the commander's id) and change its parts; `tower_kinds.py` gives it the footing, torches, damage, ruin and
  what each element grows. `python tower_kinds.py <id> 0 1 2 3 4 5 6` writes all its files; `INK_QUICK=1 INK_OUT=/tmp/x python tower_kinds.py <id> 3.2` a quick picture of level 3 at 60%.
  Then add it to `KINDS` in `godot/tests/tower_looks_test.gd`.
- Only Ink Legend has them. Warband and Classic show the usual tower.

### Where shots start

Every tower has a node for each place its shots leave from, moved with its look (levels, damage, a leaning spire):

- **`ShotPoint1`**: the crystal of a commander's tower, the usual one and the enemy's.
- **`ShotPoint1` to `ShotPoint4`**: the small towers of a keep, in player order: `ShotPoint1` is the first player's, the one whose side is `st.sides[0]`, then `st.sides[2]`, `[4]` and `[6]`.
  They count from the left as the battle camera sees them: left, right; left, back, right; left, back, front, right.

`view.field.towers[0].shot_from(player)` gives the place on the field for a player (0 for the first); `shot_points` holds the nodes. It is safe to ask for any
player: a tower with fewer points gives one it has. `top` is still the first one. The shots themselves ask `muzzle(player, players)`: the same places, or points round
the crystal for a team whose tower has fewer than it needs.

### What they cost to draw

The same battles with everything at the top look, measured 2026-12-26 without a graphics card (`tower_shots.tscn -- --mode cost`, `--usual` for the usual tower):

| Tower | Draw calls | Triangles in the picture | Time |
| --- | --- | --- | --- |
| A commander's | the same as the usual one, within 4 | 1 to 11% fewer | the same within the noise |
| The keep | 11 more (about 5%) | from 4% fewer to 2% more | 2 to 8% longer |

A keep's crystals, halos and rings are drawn in one batch for each part, and the shaders tell the players' colours apart by a number each carries (`INSTANCE_CUSTOM`). What an element grows is a mesh for each player, from look 5 on. Keep it so: each part on its own is another draw. (Until 2026-12-31 each ink part also took one of the 256 places the simple (OpenGL)
renderer has for parts with settings of their own; now none does: docs/ink-legend.md.)

## Upgrades

Evan, 2026-12-22: "I want the tower to look better as it's upgraded". Seven looks:

| Look | What it adds |
| --- | --- |
| Start | a rough brown watchtower with a cloth roof on posts and a wooden door |
| 1 | dressed stone, a gatehouse, buttresses, a full roof, bronze |
| 2 | taller, four corner turrets, a lantern and a spire, gold trim |
| 3 | four round towers up the corners |
| 4 | a second storey with its own battlement, more banners; a gold ring turns round the crystal |
| 5 | gold caps and flags |
| 6 | white stone, a crown of gold blades, long banners; shards circle the crystal |

- The look is the tower's level in this battle (a keep's: everyone's levels shared out over the players, rounded up, so one player's first upgrade shows) plus one for every 400 life it began with above the plain 4000 (`CFG.towerHp`, times the players in co-op, for both sides' towers; `STEP_LIFE`
  in `battle_tower.gd`). So a tougher tower shows from the first round: Hadrum's, one from an old saved run that bought life at markets, and enemy towers, which never
  buy upgrades but begin with more life at each stop (`advTowerHp`), grow grander through the run: the last boss's is look 3.
- The crystal, its halo and its shots take the colour of the element the tower took with its first upgrade: in a keep each player's own. The keep's windows and trim take one only when everybody picked the same.
- Its shots: "How it shoots" below.
- A gold stud on the footing still counts the upgrades bought in this battle.

## How it shoots

Evan, 2026-12-26: "Some towers should shoot arrows, others can shoot a gun or a spell, it should be based on the tower/class. If you change a tower from shooting an
arrow, it should also have a different attack sound. We can probably use one of the old sounds from before". Looks and sound only: every kind has the same damage, pace,
flight time and targets. Which tower shoots what is Claude's choice:

| Kind | Whose | Looks like | Sounds like |
| --- | --- | --- | --- |
| arrow | Magra (war bows), Ser Odrane (castle archers), Fenja (hunters in the blinds), nobody's tower, the enemy's | a big arrow with a steel head (Evan, 2026-12-25: "Yes, a big arrow") | `bolt`, the giant bow he picked |
| gun | Hadrum (dwarven powder), Pell (clockwork), Oren (his harbor's harpoon guns) | a steel-nosed shell that flies straight, a bang and smoke at the tower | `gun`, the Dawn Cannon made smaller and shorter |
| spell | Ilvane (the song of her harps), Ysolt (a hand of bone casts it), Ozrith (out of the maw between his horns), Veyra (a dragon's fire) | a spinning star with two threads of light winding behind it, a ring round the crystal | `zap`, the towers' sound until 2026-12-25 |

- **A new commander needs one line** in `KINDS` in `godot/battle/tower_shot.gd`: `"<id>": "arrow"`, `"gun"` or `"spell"`. `tower_shot_test.gd` fails until it is there.
- The element's colour (or the side's, or in co-op the player's, before there is one) is on the arrow's feathers, the shell's casing and the bang, the star and its ring, and every streak.
- In co-op each player's shots are their own commander's kind. A shot that a Spiresinger calls for is a spell there, and in solo whatever the tower shoots.
- Drawn by `battle_fx.gd` (`_launch`, `_step_shots`, `_land`, `_leave`); the arrow's shape is in `tower_arrow.gd`. The sounds' names are in `sound_map.gd` `EFFECT`: `tshot`, `tgun`, `tspell`.
- In busy late rounds the three stand out about as often as each other, and four towers together stay 9 to 17 dB under the battle (worked out from two logged four-player battles, not heard).

## Damage

Evan, 2026-12-22: "I want the tower to look more visible damaged at 20% breakpoints in its health". Every look has them all:

| Life | What shows |
| --- | --- |
| 80% | holes in the roof, a bent corner roof, cracks, lost battlements, first stones at the foot |
| 60% | the corners broken off, the wall breached, light smoke |
| 40% | the spire leans, a corner tower is down, the gate is smashed, first fires, dark smoke |
| 20% | the roof burnt to its rafters, the walls torn open, fire, the crystal flickers |
| 0 | the walls go down in dust; a stump in its own rubble |

- Each step throws off a short burst of stone and dust.
- An upgrade adds as much to the life a tower has left as to the most it can have, so it never breaks anything. The look gets worse only
  when the tower loses life; when its life goes up, as with an upgrade, the look follows quietly.
- The Ashen Warlord: when his gate bursts his tower shows at least the 40% look, stands empty while he fights, and falls with him.
- Calm effects: no shake, no pop, fewer stones and embers.

## The files

- Ink Legend (today's art): `assets/ink/towers/`, the same seven levels and six states, built by `tools/blender/ink/tower_ink.py` (`docs/ink-legend.md`). An element the tower
  takes also grows round its spire from level 5.
- Warband: `assets/buildings/v2/tower_0.glb` to `tower_6.glb`, a mesh for each state (`d0` to `d5`), their painting beside them (`tower_N.jpg`, compressed on import),
  and `meta/tower_N.json` with where the torches, fires, smoke and crystal go. Built by `tools/blender/v2/buildings/tower.py` (about 4 minutes a level; `--quick N` for a flat
  picture in under a minute). The big breaks are made on the two corners the lane's camera sees.
- Classic: `godot/battle/classic_tower.gd` draws the same looks from simple shapes.
- Pictures and clips: `godot/battle/tools/tower_shots.tscn` (its header has the commands). In the battle demo, `--tower you=3/0.55,foe=4/0.3` sets levels and life.
- Tests: `godot/tests/tower_looks_test.gd`, `shots_test.gd` for its arrow and `tower_shot_test.gd` for every kind of shot. `tower_shots.tscn -- --mode arrow --leader hadrum --strip 6` takes pictures of one on its way.
