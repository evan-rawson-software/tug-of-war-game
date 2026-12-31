# Unit looks by rarity, level and roll

Evan, 2026-12-22: "The rarer and more upgraded a unit is should be indicated somehow in its visual 3d model. Higher level
and rarity units should get fancier animations. Lets do some particle effects or something cool like that". He saw the
first pictures and a clip, and said "Looks good" to that strength.

Evan, 2026-12-22 (evening): "I want how cool a unit looks to be a function of its rarity, level and roll. Units that roll in
the top 10% should look special."

**With Ink Legend, today's art, the same three things show, but the model itself brings them** (`docs/ink-legend.md`): rarity is its metal, the element's
growths come at levels 1, 4 and 9, a bad roll is worn and scratched, and a top roll has a foil border in place of the edge, gems and light. The
rune ring, motes, trails, flourishes, size, arrivals and deaths below stay, drawn flat. An Aether unit wears its element's kit, not the night sky.
What this page says of added pieces, paint and cost is about Warband and Classic.

There the game makes all of this itself, on each model's own skeleton, for every unit. A new unit gets it
with no extra model. It only changes how a unit looks: the rules, the attack timing and the target sizes stay the same.

## What shows what

- **Rarity is metal.** Bronze is the plain model. Silver adds steel shoulder guards, a crest and a crescent behind the
  head. Gold adds gold ones, a sunburst and a slow glint.
- **Level is power, in the colour of the unit's element.** It grows at the same levels as the pieces on its building:

| Level | Added |
|---|---|
| 1 | nothing |
| 2 | a glow on the weapon |
| 4 | a rune ring at its feet (spear points for path A, round bosses for path B) with a disc in the team's colour, motes, a trail behind the blow, and one blow in 4 is a flourish |
| 6 | shards on the shoulders, one blow in 3 |
| 9 | a mantle of shards behind the back, one blow in 2 |

- **Roll is the finish.** It works at any rarity and level, and only on units whose building rolled: enemies and summons are
  the plain, average look.

| Roll | Look |
|---|---|
| Bad, Poor | worn, greyer paint with grime on it |
| Average | the plain model |
| Good, Great | cleaner, richer paint, with a gleam passing over it now and then |
| Top: 90% of the way to the best and up (Superb) | an amber edge round the whole shape, a warm sheen, 3 cut gems circling its head (the lit pips of its card's frame) and a thin shaft of light over it |
| Perfect | the same in every colour: pearl paint, a rainbow edge, 7 gems, a taller light, and a rainbow behind every blow |

- What counts as a top roll is one number, `TOP` in `unit_looks.gd`. 0.9 is about 1 building in 30; the best 1 in 10 would be 0.81.
- The building in your base wears the edge, gems and light too, and so do the unit on the card and the battle portraits.
- A unit's info in battle shows its building's roll with the same pips as the card (Evan, 2026-12-23: "Units roll indicator
  should display in its info when you click on a unit in battle"). Summoned units, bosses and enemies whose buildings don't
  roll show none.
- The body grows by 3, 7 and 12% at the last three steps.
- **Flourish:** soldiers leap and spin, brutes and beasts leap, flyers roll; shooters, casters and siege engines use their model's
  `ability` clip, with its shot on the same moment as the normal one.
- A powerful unit arrives with sparks and burns away into its element when it falls.
- Summons come from no building, so their look is set in `SUMMONS` in `unit_looks.gd`: Bone Colossus and Greater Demon are
  Gold at the look of level 4, The Headsman (a Grunt's model, much bigger) is Gold at the highest, the rest plain.
- **How big the called up ones are** (Evan, 2026-12-29: "Check the size of other spawned units like skeletons and goblins"). Measured by the pixels each covers in the normal
  framing at 1600 x 900, where the units buildings send cover 600 (Shade Imp) to 6,500 (Stone Titan): the Flung Goblin covered 365 and is drawn 40% bigger (694), the Skeleton 669 and is
  drawn 15% bigger (890), both in `SIZE` in `battle_units.gd`. The Greater Demon, Bone Colossus, Headsman and Ashen Warlord cover 7,300 and more and stay. The small copies of
  Splitting covered 222 to 2,300 and cover 446 to 3,100 now.
- **The Ashen Warlord** (the last boss himself) wears none of these pieces: his model carries his own fire, crown and
  shoulders. He keeps the rune ring, the trail behind the blow, the size and the burning away of the highest step, and
  `godot/battle/warlord.gd` adds what only he has: he comes out of the burst gate once, his sweep and his slam take turns,
  he staggers at each quarter of his life lost instead of tipping at every scratch, embers rise from his crown and his
  dragged blade throws sparks.
- The unit on a building's card and sheet, and the portrait in battle, wear the look for that level and path.

## Traits

A building can be found with a trait (`RUN.TRAITS` in `godot/data/game_data.json`). Each of its units wears one part that says which, the same on every
unit and in every art set, and a thin ring at its feet in the trait's colour (`godot/ui/core/trait_mark.gd`):

| Trait | On the unit |
|---|---|
| Thorns | a band of eight spikes round the chest |
| Shielded | a clear bubble, only while it has any shield left; the plain shield ring is not drawn under it |
| Volatile | three bombs with lit fuses, gone as it falls and the explosion shows |
| Freezing | a cluster of ice on each shoulder |
| Vampiric | four drops of blood that circle it |
| Splitting | a jagged crack over its shoulders and under its chest, where it will break in two |

- A unit with several traits (a Chimera, shared traits) wears only the first of them in the table's order (`of()` in `unit_traits.gd`).
- One badge stands over each squad, pointing at one of its units; a unit that gets away from its squad has its own. One that would cover
  another's goes up above it. With more than 7 on the screen each building keeps one; from far off, or with more than 10, there are none, and
  the parts and rings tell.
- The parts take their size from the model's chest and shoulders (`fit()` in `unit_traits.gd`) and ride on its chest bone, so a new unit needs
  nothing. A model wants a `chest`, `rchest`, `torso` or `body` bone, which it needs for the rest too.
- They change neither the paint nor the finish, so a trait and any roll show side by side. A cloaked unit's parts are see-through as it is.
- Calm effects: the fuses and the drops hold still.
- The building sheet's little stage and the battle's portrait show them too.
- Cost: one mesh and one MultiMesh for each trait, 112 to 952 triangles a unit, at most 11 draw calls in all. About 4 microseconds of script a unit
  each frame: 0.1 ms with 20 such units among 60, 0.8 ms with 200.

### When a unit with Splitting falls

Evan, 2026-12-26: "Build Splitting". The critic on its first version: "bombs read superbly; the split itself doesn't ... One change: a loud pop and
tiny halves." So it doesn't lie down and sink like others:

1. It swells for 0.1 s (`SWELL`), its crack still on it.
2. It bursts: drops in the trait's colour with a pen line fly out all round (`Small.pop()`, drawn on the camera's side of the crowd, or neighbours hide
   them), a ring on the ground, a flash, a few puffs, and a pop of its own (`pop` in `tools/sound`).
3. The two small copies hop out of it over the heads of the others and come down with a squash 0.4 s later (`HOP`), one ahead and one behind (`APART`):
   the rules set them side by side across the lane, where one would hide the other. They close up as they walk on.

- A small copy (`Unit.piece`) is drawn at 70 to 85% of the size of the unit it was (`part_of()`: 80% of a Grunt, 85% of a Shade Imp, 70% of a Stone Titan), so that a short unit's
  copy doesn't get lost and a big one's is still clearly the smaller. It was 60% for all until Evan, 2026-12-29: "When units split they are too small and hard to see". Its shadow, rings and life bar fit: a champion leaves small
  champions, a Titan small Titans. It keeps its building's look and roll, but wears no crack, since it won't split again.
- Only drawn: in the rules the copies stand and fight from the moment it falls. A small flyer flies as high as its kind.
- With Volatile too, the explosion brings the flash and the smoke, and the split adds only its drops and its ring.
- **Calm effects:** no flash, fewer puffs, and it swells less. **A crowd:** with more than 6 bursting at once each throws fewer sparks and puffs and none
  flashes; every one keeps its drops, one draw call and its pen line for all of them. The sound plays twice at once at most.
- Pictures: `looks_demo.tscn -- --art=ink --mode split --units grunt,earthshaker` (`--with volatile`, `--calm`, `--champion`), a fight `--mode burst`.

## Elemental attacks

Evan, 2026-12-29: "What about adding some like, particle effects to some attacks, maybe elemental?", then "Build the elemental effects". From level 1 every blow and every shot
shows the element of the unit that strikes (`godot/battle/element_fx.gd`). Until then only units from level 4 threw sparks, the same dots for each element.

| Element | Where a blow or a shot lands | A caster's or a flyer's shot |
|---|---|---|
| Fire | a splash, tongues of flame, embers | a ball of fire |
| Frost | ice splinters, a frost flower, cold mist on the ground | an ice splinter |
| Storm | a spark and forks of lightning that jump | a crackling spark |
| Earth | rocks thrown up, dust, from level 6 slabs that break out of the ground | a tumbling rock |
| Shadow | dark smoke and wisps that curl into a hole | a dark, pulsing hole |
| Light | a flash and rays that rise from it, glints | a star |
| Aether | stars and prisms that swing out | a star |

- **Level:** it grows at the steps of the look (levels 1, 2, 4, 6, 9): `SIZE`, `COUNT` and `TAIL`. A flourish is a fifth bigger, and a hit by a bigger body up to a third.
- **Shots:** arrows and stones keep their shape and leave a tail of the element; what a caster or a flyer shoots is the element itself. The colored streak behind a shot from level 4 stays.
- **Towers:** one with an element strikes with it too, as a unit of level 6 does.
- **Drawn like the rest of Ink Legend:** flat colors in hard steps and a pen line, in the models' own colors for the elements. The pieces are painted by `godot/battle/tools/paint_elements.py` as
  distances, not colors, so they stay crisp from near and far and burn away from their rim.
- **A crowd:** hits are smaller with fewer pieces where many stand together (`PACKED`), and at most `MOST` show at once: beyond that small ones are left out.
- **Calm effects:** fewer pieces, smaller, and the lightning stands still.
- **Without:** a missed shot, a unit with no element (it keeps the sparks), the Firebrand's breath (its own fire is drawn by `battle_abilities.gd`).
- **Fast:** all hits and shots together are one draw call, moved in the shader. Measured with a computer that has no graphics card, units at level 10 that strike all the time, against the sparks before:
  scripts 14.7 to 14.1 ms a frame with 120 units and 24.4 to 23.1 with 200, the drawing of the effects alone 79 to 80 and 91 to 94, the whole frame the same. At level 1, where there was nothing before, the same too.
- Pictures, clips and that measuring: `godot/battle/tools/element_demo.tscn` (its header says how). Test: `godot/tests/element_fx_test.gd`.

## How a unit arrives
Evan, 2026-12-29: "It's often not clear when new units are being spawned". `godot/battle/entrances.gd` gives every way a unit can appear an entrance of its own. How they
look is Claude's. They share three signs of being new: the unit is a flat cutout in its side's color (in co-op its player's) that is drawn in from the feet up, a jagged burst in that color
opens at its feet, and in the middle of a fight a shaft of light in that color stands over the crowd for half a second.

| What appears | How |
|---|---|
| A round's wave, and every building again with Last Horn | Leaps out of its own building, over your tower and onto the lane, one building after the other with a streak behind it. The enemy's come from behind their tower. The view sees the leap before it reaches the lane |
| More than a building sends by itself (Moonwell, Overclock, Homecoming Bell, Broodmother's Egg, War Drums and the like) | The same leap a beat later, with a gold streak (white for the yellow player) and a gold rim on the burst. `Unit.extra` says so, and only the drawing reads it |
| A champion | The same leap with a bigger burst, and the ground shakes a little |
| A unit Fenja tamed | The same leap, and its cage flies apart as it lands |
| A Skeleton | Climbs out of the ground. The skull over it is on its side's color |
| Back by the Widow's Lantern | Its fall, played backwards |
| The small copies of one that splits | Hop out of it (see Splitting above) |
| A Cobblekin put together again | Its stones fly together |
| A Flung Goblin | Rides the Doomflinger's stone, then tumbles off it onto its feet |
| Bone Colossus, Titan | Slowly up out of the ground, with bones and earth or dust thrown up |
| Greater Demon | Up out of a burning ring |
| The Headsman | Drops from high up |

- Only drawn: in the rules a unit stands, fights and can be hit from its first moment, wherever its picture still is. So a leap takes about 0.6 s, a Skeleton 0.5 and a giant about 1.
- Times go by the battle's clock, but never faster than 1.7 times (`PACE`), or nobody would see them at x4 speed.
- In a crowd at most 14 shafts stand at once, and a side's wave makes one sound. Calm effects: lower leaps, paler bursts and shafts, no squash and no somersault.
- Whoever is on the lane when the battle is first looked at (a battle joined in the middle) has no entrance, and neither have units on the little stages of the cards.
- Cost: with 91 units arriving at the same moment in co-op for four, drawing takes 1.2 ms longer a frame while they arrive (2.5 to 3.7), and nothing afterwards.
- Test: `godot/tests/entrances_test.gd`.

## Tamed units

A unit that Fenja Wildwhistle has tamed fights on her side with its own model in her side's colours, and wears a collar, the same on every unit
and in every art set (`godot/battle/unit_collar.gd`): a broad band in the team's colour with gold rims, pale paw prints and one big round gold
bell in front. It sits on the neck, so it shows together with a trait's part on the chest.

- **The hook:** the battle draws it on every unit with `Unit.tamed`, and on no other: `Collar.of(u)`.
- **Where it goes** is measured once for each model from slices through it (`fit()`, about 10 ms), so a new unit needs nothing:

| `how` | For | Where |
|---|---|---|
| `neck` | a beast with a `neck` bone, its rider left out | round the thick of its neck, farther back where a broad head would hide it, wider where the chest swells |
| `throat` | a `chest` (or `torso`) and a `head` | on the shoulders, under the chin |
| `barrel` | an engine (`wheel_FL`) with a `barrel` | round the barrel, behind its mouth |
| `prow` | any other engine | on the front of its frame, behind the skull there |
| `body` | anything else (the Spark Drone) | round the middle of its body |

- It moves with its bone, grows with a champion, is see-through on a cloaked unit and goes as the unit falls. A small unit's is big for it, so it reads.
- It takes both pairs of team colours (`set_safe`). With Calm effects the bell doesn't swing.
- **On a picture:** `Collar.wear(skeleton, units.neck(kind), side)` after the model is made, as `portrait.gd` does with `Traits.wear`.
- The first tamed unit of a kind measures its model in the middle of the fight. `units.neck(units.kind(units.slug_of(u)))` beforehand avoids that.
- Cost: one mesh and one MultiMesh, 376 triangles a unit and 2 draw calls (the parts and their pen line) however many wear it; 2 to 3 microseconds of script each, 0.15 ms a frame with 60 of them (computer without a graphics card).
- Pictures: `looks_demo.tscn -- --art=ink --mode tamed --units all --out <dir>`. Test: `godot/tests/unit_collar_test.gd`.

## Champions

One unit that stands for a whole group (the Champion's Dais, `Unit.champion`) is its own model drawn 1.55 times as big; one that is big already grows
less, down to 1.25 times, so it stays under 4.6 world units (`CHAMPION`, `TALL` in `battle_units.gd`). It stands in a pool of light inside a double gold
ring, its life bar is half again as wide, and its steps slow down to its size. Its blow lands on the same frame.

## Titans

Each Stone Titan the Cradle wakes is stronger than the last, and is drawn 5% bigger, up to 20% (`Unit.nth`; `TITAN_STEP`, `TITAN_MOST` in
`battle_units.gd`).

## Aether units

Evan, 2026-12-22: "Have aether units look different". Any unit of the rare seventh element shows it with its whole body, at every
level and rarity: its paint turns to night sky, from inky violet to deep sea green, with a few soft stars and a pale sea-green rim. The team's
cloth keeps its colour, a little brighter, and rarity's metal stays as it is. Its motes are small stars that circle slowly.

- The body has no plain blue, because that is a team's colour: an earlier, bluer sky made red's Aether units look like blue's.
- Dark body and bright rim also tell it apart in grey and with red-green colour blindness.
- The stars hold still in the view, so the body looks like a window. With Calm effects they don't twinkle and the motes don't move.
- The shards keep the cut of the building's first element, as when an event changes a building's element; only their colour is Aether's.

Starlight, Aether's bonus, shows on every unit that has it, whatever its element (Claude's choice, 2026-12-30): small sea-green stars circle it, one more
with each third of the most it can give, and as a round begins more of them climb round it (`battle_abilities.gd` `_shines` and `"starlight"`). At 3 the
icon in the list of bonuses says how much it is now, like the other big bonuses.

## Keeping a fight readable

- The team colour stays the strongest colour on a unit. Rings carry a team-coloured disc.
- In a crowd, shards, rings, trails and motes fade by how many powerful units stand close together, and motes and
  sparks thin out further above 22 powerful units on the field.
- A top roll's edge, gems and light don't fade in a crowd: they are how you find it there. With more than 7 top rolls on the
  lane, each one's light gets fainter.
- **Calm effects:** no leaps, spins, glints, turning rings or shock rings, fainter trails, and fewer, slower motes. Gems,
  gleams and rainbows stand still, and the lights are fainter. Nothing here flashes on and off at any setting.
- **Colourblind-safe team colours** now reach the units, towers and camps in the Godot battle (they had been left out). Where the enemy is orange,
  a top roll's amber turns to a pale gold.

## Code

| File | What it does |
|---|---|
| `godot/battle/unit_looks.gd` | reads a model, makes its pieces, the shared materials, which look a unit has |
| `godot/battle/unit_traits.gd` | what a trait hangs on a unit, `battle_overlay.gd` its badge |
| `godot/battle/unit_collar.gd`, `godot/battle/shaders/collar*` | the collar of a tamed unit |
| `godot/battle/shaders/trait*.gdshader` | those parts and their pen line, and the bubble |
| `godot/battle/element_fx.gd`, `godot/battle/shaders/element.gdshader` | what a blow and a shot look like by their element |
| `godot/battle/unit_power.gd` | rings, motes, trails, arrivals and deaths |
| `godot/battle/battle_units.gd` | flourishes, size, crowd fading |
| `godot/battle/warlord.gd` | what only the last boss does |
| `godot/battle/shaders/unit.gdshader` | the finish on the paint |
| `godot/battle/shaders/look_*.gdshader` | metal, light, trail, ring, motes, edge, gems and the shaft of light |
| `godot/battle/shaders/night.gdshaderinc` | the night sky of Aether units and buildings. `aether` = 1 (`unit_looks.gd` `show()`) turns it on for a unit |
| `godot/battle/shaders/colour.gdshaderinc` | turns a plain colour number into what the renderer needs. Any shader that takes a colour without `source_color`, or from a MultiMesh or a vertex, must use it, or the colour comes out pale in Forward+, the renderer the game ships with |

## Cost

The pieces are two more surfaces on the model, with materials shared by all units that look the same. Rings and motes are one draw
call each. Measured 2026-12-22 on a computer without a graphics card: with every unit at level 10 instead of level 1,
scripts take about 1.2 ms more a frame with 60 units and 2.5 ms with 120, and draw calls go up by about a tenth.
Making the pieces takes about 12 ms for each kind of unit, once, before the first battle that has it. A top roll's edge draws its model once more,
and takes about 5 ms to make for each kind of unit, once. It hasn't been
measured on a real graphics card.

## What a model needs

The model itself should look like the Bronze version: no big gold or silver halos, crowns or shoulder trims of its own.

| For | First of these that exists and carries vertices | If none |
|---|---|---|
| Crest | `rhead` (a rider), `head` | no crest |
| Sunburst, crescent, mantle | `rchest`, `chest`, `torso`, `body` | no pieces at all, so keep one |
| Shoulder guards and shards | `rarm_L` / `arm_L` / `pad_L` (the highest) and the same with `_R` | the top of the chest, left and right (fine for beasts) |
| Weapon glow and trail | `weapon`, `weapon_L`, `weapon_R`, then the current names (`sword`, `axe`, `hammer`, `staff`, `spear`, `gun`, `barrel` ...) | `hand_L`, `hand_R`, `jaw` (claws and bites) |
| Two-legged (its flourish may spin; the others leap) | `thigh_L` | leaps |
| Siege engines | `wheel_FL`, `wheel_FR`, `wheel_BL`, `wheel_BR`, `body` | treated as a creature |

## For the new units
- Name the part that strikes `weapon` when it isn't a hand, a jaw or one of the names above: horns (`rimehorn`), a beak
  (`stormcrow`), a tail. A beast that claws can use `hand_L` / `hand_R` for its front paws.
- Put the weapon's vertices on that bone only (as now: one bone per vertex). The trail follows its farthest point.
- Keep `attack` (and `hit` in the meta json) and, where there is one, `ability` (and `abilityHit`): shooters, casters and
  engines use `ability` as their flourish, so its shot should leave on the `abilityHit` frame from the same launch bone.
- Leave about 0.3 m free behind the head and upper back for the sunburst and mantle, or expect them to pass through
  wings and banners a little.

## Looking at it

The last boss: `godot --path . res://godot/battle/tools/warlord_demo.tscn -- --art=warband --mode blows --cam close --out <dir>` (modes `emerge`,
`walk`, `blows`, `stagger`, `die`, `crowd` and `poses`; `--clip <seconds>` for every frame, `--players 3` for a co-op lane), and on the whole
battle screen with the HUD and the report `res://godot/battle_ui/tools/lord_shots.tscn -- --art=warband --out <dir>`.

`godot --path . res://godot/battle/tools/looks_demo.tscn -- --art=warband --mode sheet --units paladin,nightblade --out <dir>` draws
units at levels 1, 3, 5, 7 and 10. Other modes: `rolls` (one level, worst roll to best), `duel`, `fight`, `crowd`, `cards` and `bench`, with `--calm`, `--safe`, `--rolls`, `--full` (the full models) and `--clip <seconds>`.
`champion` shows each unit beside itself as a champion, `traits` each unit plain and with each trait, `brawl` a fight with traits on five squads; `--with <n>` gives every n-th unit one (`crowd`, `bench`). On the battle
screen with its HUD: `res://godot/battle_ui/battle_screen.tscn -- --shots <dir> --trait-fight`.
`--aether <n>` makes every n-th unit an Aether one. `pair` shows each unit as it is and as Aether side by side; `buildings` and `cardpics`
do the same for `--buildings h_light,o_fire`.
