# Warband art set: art direction

Since 2026-12-23 the game shows Ink Legend (`tools/blender/ink/INK.md`), whose units play these models' clips. This page is how the Warband set was made.

Warband is the second art set for the unit models (the first, Classic, stays in `tools/blender/units/` and
`assets/units/`, untouched). Evan asked for "Warcraft 3 vibes", to "go crazy" with the models and animations, and for
everything to make sense for each unit's name, race and ability. Everything here is **original art**: take the
*feel* of classic hand-painted RTS units (chunky heroic shapes, huge shoulder armour, painted light, readable
silhouettes, punchy animation), never a copy of any real game's character, armour design, logo or faction emblem.

Build with the kit in this folder (`kit.py`, `races.py`, `lod.py`), which writes to `assets/units/v2/`.
Read `../README.md` first for the conventions; everything there holds unless this file says otherwise.

## What changes from Classic

1. **Proportions, pushed hard.** Shoulders and pauldrons 1.3 to 1.6 times Classic, hands and feet 1.25x, weapons
   1.3 to 1.6x and thicker, heads slightly big, torsos deep. Orcs and dwarves: short thick legs, top-heavy.
   Elves: long legs, narrow waist, tall swept shapes. Undead: gaunt, hunched, stretched limbs. Demons: digitigrade,
   big horns and claws, forward lean.
2. **Huge layered shoulder armour** is the signature silhouette for armoured units: two or three overlapping plates,
   a trim band, rivets or spikes, team cloth hanging under it. Every armoured unit's outline should read as
   "big shoulders, small legs" from the battle camera.
3. **More pieces, more layers.** Belts with pouches, buckles, straps crossing the chest, layered skirts (mail +
   cloth + leather), wrapped grips with pommels, trophies (bones, teeth, feathers), rivets, trims, gems. But keep
   thin parts at least 2 to 3 cm thick so they survive the light copy and read on a phone.
4. **Richer palette, darker values.** Faction palettes below. Main colours a step darker and more saturated than
   Classic; light comes from the bake (the Warband bake already adds a dark-feet-to-bright-crown ramp, ink lines in
   seams, wood grain, brushed metal, mottled skin, folded cloth, cracked bone and stone). Avoid pure greys.
5. **An element glow on every unit** (the `glow` paint, tinted by the game with the element colour): eyes, rune
   lines, a gem, a weapon edge, a brazier, a crystal. Keep glow parts pale (`#ffe6a8`-ish) so the tint shows.
6. **Team cloth that reads from far away**: a big tabard, banner, cape, pauldron panel or saddle cloth, not slivers.
7. **Cloth and hair that move.** Add bones for capes, tabards, plumes, ponytails, beards, banners, tails and
   chains (children of the chest or hips or head) and key them with lag: they trail 2 to 4 frames behind the body
   and overshoot when it stops. This is the cheapest way to make animation feel alive.
8. **Animation with real weight, and a fifth action.** See Animation below.

## Faction palettes and language (original)

- **Humans**: blued steel and polished plate with gold trim, cream and crimson-brown linen, warm oak, heraldic
  tabards, plumed or crested helms, kite and heater shields, banners. Upright, proud, disciplined.
- **Dwarves**: bronze, brass and dark gunmetal, riveted plates, rune channels that glow, huge braided beards
  (copper, chestnut, ash), horned or crested helms, forge and mining gear (bellows, tanks, picks, gears).
  Stocky (1.35 m), very wide, heavy steps.
- **Elves**: moon-silver and pale gold on deep violet, teal and forest green, tall swept leaf and crescent shapes,
  long tapered blades and bows, flowing hair, glowing eyes, long swept ears, lacquered leather. Lithe and light.
- **Orcs**: dark olive to forest-green skin (not lime: around `#5f7a3a`, shadows `#3f5226`), crude dark iron with
  spikes and big rivets, bone and tooth trophies, red-brown war paint stripes, fur trims, wrapped leather, massive
  hunched shoulders, jutting jaws and tusks. Heavy swagger.
- **Undead**: yellowed bone ivory, rusted black iron, tattered black and plum grave cloth with ragged hems,
  sickly ghost glow in eye sockets and rib cages, chains, grave dirt. Gaunt, lurching, jerky.
- **Demons**: crimson, ember orange and obsidian black skin with glowing cracks, curled horns, spined backs,
  barbed tails, hooves, claws, molten and violet glows (no "fel green"). Prowling forward lean.

## Animation (all actions keyed from frame 0 at 24 fps)

- `idle` (loop, 2 to 3 s): breathing that heaves the chest and shoulders, a weight shift, a small weapon fidget or
  head turn somewhere in the loop, cloth and hair settling. Never a frozen statue.
- `walk` (loop, in place, one stride about 1 s; flyers fly in place): a racial gait. Orcs swagger with heavy
  shoulder roll; dwarves take short quick stomps; elves glide on long strides; humans march; undead limp and lurch
  (one leg drags); demons prowl, digitigrade. Hips counter-rotate the shoulders, arms swing, weapons bounce,
  cloth trails. Feet must not slide wildly (the game moves the unit; keep the stride under the body).
- `attack` (once, about 1 s): anticipation (a real wind-up, the body coils), a fast strike over 2 to 3 frames
  (use `linear_at` on the strike keys), overshoot, follow-through, recover to the ready pose. Pass the frame the blow
  lands (or the arrow, shot or spell leaves) as `hit=` to `finish()`; about 35 to 45% in.
- `ability` (once, about 1 to 1.4 s): **new**, the unit's signature move for its ability (list below). Big, clear,
  readable from the battle camera, different from the attack. Pass its key frame as `ability_hit=`.
  Add `('ability', act_ability, False)` to the actions list.
- `die` (once, about 2 s): a hit reaction that sells where the blow came from, a crumple or topple with a bounce,
  the weapon flying loose or dropping (weapons are on their own bone), cloth settling, ends lying still (or gone,
  scale parts to 0.01 for spirits). Racial: undead fall apart, demons burn out, spirits dissolve.

## The units (name, race, element, role, ability, and what the look must say)

The ability names here are the draft the clips were made to (Evan chose that each unit's current rule becomes its one
ability); `godot/data/game_data.json` has today's. Two are other abilities now: the Shade Imp lays a Trap and the
Fallen Lancer throws a Chain hook, with the clips below. The Beastkin, the Automata, the commanders' units and the Ashen Warlord came later: `docs/art-sets.md`
says what their clips show. Heights to the top of the head must stay within about 10% of Classic (the battle is laid out around them).
Where a line below and the Classic model disagree on the weapon or body type (a bow against a spear, a dwarf against
a golem), **keep Classic's** weapon and body type: the game's shots and effects are built around them. These lines
are direction, not a spec; push the look further, but keep the unit the same unit.

### Humans
- **Ember Archer** (Fire, archer; Mark): a longbow archer in a hooded gambeson with a quiver of fire arrows, a
  brazier pot at the hip. Ability: draws an arrow, lights it at the hip brazier, holds it high, looses.
- **Winterguard Knight** (Frost, tank; Challenge): heavy plate with frost-blue enamel and white fur mantle, a huge
  tower shield and a longsword. Ability: slams the shield edge down and bangs the sword on it, chest out (a taunt).
- **Thunder Rider** (Storm, cavalry; Thunder charge): a knight on a barded warhorse with a lance and lightning
  sigils. Ability: horse rears, lance swings down level, then a lunge forward.
- **Pikeman** (Earth, pike line; Set spears): a stocky soldier with a long pike, brigandine and a kettle helm.
  Ability: drops into a low brace, pike planted against the boot, then a hard jolt forward.
- **Paladin** (Light, holy warrior; Consecrate): gold-trimmed plate, a sun emblem (original design), a great
  hammer or sword, a cape. Ability: raises the weapon two-handed overhead and drives it into the ground.

### Dwarves
- **Firebrand** (Fire; Flame spray): a dwarf with a fuel tank on the back, hose and a flame nozzle, leather apron,
  goggles. Ability: braces and sweeps the nozzle side to side.
- **Frostbreaker** (Frost; Sunder): a dwarf with a giant two-handed rune hammer rimed with ice. Ability: big
  overhead hammer slam with a spin wind-up.
- **Earthshaker** (Earth, brute; Quake): a huge stone-armoured dwarf champion (or rock-golem bearer, keep its
  Classic identity) with gauntlets. Ability: stomps and pounds both fists into the ground.
- **Runecaster** (Shadow, caster; Rune of Weakness): a robed dwarf rune priest with a rune staff and floating rune
  stones. Ability: thrusts the staff forward and traces a rune in the air.
- **Dawn Cannon** (Light, siege; Breach shot): a brass cannon on a carriage with a dwarf gunner crew. Ability:
  the crew rams a glowing shell, the cannon fires with a huge recoil.

### Elves
- **Flame Adept** (Fire, caster; Burn): a robed elf sorceress with a crescent staff topped by a flame.
  Ability: spins the staff and casts a fire bolt two-handed.
- **Frostwing** (Frost, flyer; Dive): an elf rider on a great frost hawk. Ability: the hawk folds its wings and
  dives, then pulls up.
- **Stormbow** (Storm, archer; Piercing shot): a lithe elf ranger with a recurve longbow and a storm-glow arrow.
  Ability: a deep full draw, the bow tilted, a long hold, release.
- **Nightblade** (Shadow, assassin; Finisher): a hooded elf with twin curved blades, mask and cloak. Ability: a
  spinning double slash that ends in a cross cut.

### Orcs
- **Grunt** (Earth; Bloodlust): a massive hunched orc warrior, huge spiked pauldrons, a giant cleaver or axe, war
  paint. Ability: beats its chest and roars at the sky (bloodlust).
- **Headhunter** (Shadow, thrower; Snipe): a lean orc marksman (Classic's weapon), skull trophies, a bone mask,
  feathers. Ability: drops to one knee, a long careful aim, then the shot.
- **Ironhide** (Light, brute; Bristle): a huge armoured orc covered in spikes. Ability: hunches and flexes, the
  spikes on its back plates rise (scale them out), then settle.
- **Frost Wolf** (Frost, beast; Howl): a big shaggy white-blue wolf with an orc saddle cloth. Ability: sits back
  and howls at the sky.
- **Wyvern Rider** (Storm, flyer; Harpoon): an orc on a wyvern with javelins. Ability: rider hurls a heavy
  harpoon with a full-body throw while the wyvern beats its wings.
- **Doomflinger** (Fire, siege; flings goblins): a crude goblin catapult with an orc crew. Ability: crew winds the
  arm back and it flings with a violent shudder.
- **Flung Goblin** (summon): a scrawny goblin with a big head, goggles and a little blade. No ability needed.

### Undead
- **Skeleton** (summon): a skeleton warrior with a rusty sword and a broken shield. No ability needed.
- **Wight** (Storm; Life drain): an armoured barrow king with a crown, rusted plate and a long blade. Ability:
  reaches out with a clawed hand and pulls back (drawing life).
- **Cinder Ghoul** (Fire; Cinderburst): a hunched ghoul with burning cracks and embers. Ability: throws its head
  back and the burning cracks flare.
- **Bone Colossus** (summon brute; Bone feast): a giant made of many bones. Ability: takes in the bones of a unit that dies near it.
- **Wraith** (Shadow, spirit; Soul harvest): a floating hooded spirit with ragged trailing cloth and a scythe or
  claws. Ability: spreads its arms wide and pulls in (harvesting souls).
- **Pale Priest** (Light, healer; Mend): a skeletal priest in pale robes with a censer or bone staff. Ability:
  raises the staff and censer, a blessing gesture.
- **Bonehurler** (Earth, siege; Grave shot): a bone catapult crewed by skeletons. Ability: crew loads a skull
  and the arm hurls it.

### Demons
- **Rimefiend** (Frost, ranged; Ice spikes): a horned blue-skinned demon with frozen claws and Classic's weapon. Ability: rears back and hurls a cluster of ice spikes.
- **Storm Tyrant** (Storm, caster; Tempest): a tall robed demon lord with a staff and storm-crowned horns.
  Ability: raises the staff to the sky, wings or arms spread.
- **Gargoyle** (Earth, flyer; Tower dive): a stone-skinned winged demon. Ability: folds its wings and dives.
- **Shade Imp** (Shadow; Hex): a small sneaky imp with a dagger and a shadow glow. Ability: crouches and casts a
  hex from its claws, cackling (head bob).
- **Fallen Lancer** (Light, cavalry-like lancer; Lance charge): a fallen knight with black feathered wings and a
  broken halo, a lance and kite shield. Ability: wings flare wide, lance levels, a lunge.
- **Greater Demon** (summon brute; Brimstone stomp): a huge winged demon with a blade. Ability: stomps the ground.

## How to work

1. Read the Classic script for the unit (`units/<slug>.py`, already copied here) and its picture
   (`../../../assets/units/previews/<slug>_strips.jpg`). Keep the unit recognisably the same unit.
2. Rewrite `units/<slug>.py` in this folder for Warband. Put shared parts for your race in your own module
   `race_<race>.py` here (do not edit `kit.py`, `races.py`, `lod.py`, `sheet.py`; they are shared).
3. Build: `cd tools/blender/v2 && BL_THREADS=1 BLEND_WORK=/tmp/bw/<you> timeout 1500 /home/claude/bl/bin/python units/<slug>.py`
   then **look** at `/tmp/bw/<you>/<slug>/review.png` with the Read tool (turnaround, battle-camera view, then walk,
   attack, ability and die rows). Iterate until it passes the checklist; most units need 2 to 4 builds.
4. Light copy: `cd tools/blender/v2 && BL_THREADS=1 timeout 1500 /home/claude/bl/bin/python lod.py <slug> --sheet`
   and look at the sheet (it prints its path). `left` in its LOD line counts the parts it could not keep (`../lod_cut.py`).
5. Don't commit or push; the lead does.

## Checklist before a unit is done
- Silhouette reads from the battle camera view at thumbnail size; race obvious; team cloth obvious.
- Bigger shoulders, hands, weapon than Classic; layered parts; an element glow.
- Idle breathes, walk has a racial gait with cloth lag, attack has wind-up / fast hit / follow-through, ability is
  a distinct signature pose, die sells the fall.
- `foot_L`, `foot_R`, `head` bones present for humanoids; shot bone present for ranged and siege units
  (`arrow`, `load`, `flash`, `barrel` or `tip`); weapon on its own bone.
- Feet on z = 0, faces -Y, height within about 10% of Classic.
- Triangles: foot units 5,000 to 9,000; brutes, flyers, riders and siege up to 14,000.
- `finish(..., hit=..., ability_hit=...)` set; the build prints UNIT with five actions (four for the Skeleton and the Flung Goblin).
