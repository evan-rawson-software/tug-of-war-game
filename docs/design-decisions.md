# Tug of War Game: design decisions

Decisions confirmed by the project owner, Evan, starting 2026-12-15. Anything not listed here is undecided and must be asked, not assumed. Questions go to him one at a time.

How to read this page: a line describes the game as it is on `main`, unless it stands under "Decided, not built yet". When a later decision replaced an earlier one, the line says so. The browser demo was removed on 2026-12-22, so the game means the Godot version; "the demo" in older lines means the game as it was then, in both versions. Numbers called placeholders can change without a new decision.

Standing rule from the owner (2026-12-17): names for buildings, units and anything else are made up by Claude without asking, and Evan is told the name chosen.

## Decided, not built yet
Evan's picks of 2026-12-21 and 22 (Toronto time) for features that are being built on their own branches. None of this is in the game on `main`. Each branch merges only on his yes, and then moves its lines into the sections below.

**Two more factions**: Beastkin and Automata, 12 buildings in all (Evan, 2026-12-22: "Both now"; names by Claude). This replaces the 2026-12-18 study's advice to hold off on new factions.

## Concept
Roguelite deckbuilder, base builder, tug of war, autobattler. Place buildings in a grid; most buildings trigger at the start of each round (for example spawning units). Units spawn at your tower, march to the enemy tower and stop to fight enemies on the way. Destroy the enemy tower to win; lose if yours dies.

## Battle
- Rounds: one fixed length for the whole game; 20 seconds is the starting value to tune.
- No stalemate breaker: growing income, grid and armies are expected to end battles naturally.
- Build timing: paused build phase between rounds, no time pressure.
- Unit carryover: units freeze in place during the build phase and resume; one continuous fight.
- Battlefield: single lane.
- During combat: the player just watches (no spells, no early end). The speed can be raised outside co-op, and every new run starts at 1x (Evan, 2026-12-21, see Platform and presentation).
- Readability: at the end of a battle (only then) you get a report of damage dealt and taken by type and your top buildings, and the enemy's base grid is revealed.
- Reviewed and deliberately left alone after the second critic review: the repeated opening of each battle (no bigger starting kit, no pre-placed building) and spamming copies of one building (no global rule; counters, the damage table and per-building costs handle it).
- Tower: attacks enemies and is upgradable with gold.
- Tower range is longer than any unit's, so nothing can hit a tower from outside its fire (decided after the critic agent's playtest, where out-ranging siege won battles alone); whatever raises a range (Longbow) stops 1 short of it, so Longbow's range grows until level 5.
- Tower upgrades bought during a battle have diminishing returns: each level gives less than the one before. This applies to both sides.
- A tower upgrade raises the tower's maximum life and its damage, but does not heal it: current life stays the same (decided after the sixth playtest, where upgrading the tower worked as a heal and was the best buy during overtime). This applies to both sides.
- At level 5 the tower takes an element (Evan, 2026-12-22: "After upgrading to level 5 for the tower, you can choose and element and the tower counts as that element"): it counts as one more building of that element for the bonus, and its shots carry the element's effect (his "Yes, shots too"). Like every tower upgrade it lasts one battle.
  - Fire, Frost and Storm shots do what their bonus does to an attack at 2 buildings: splash, slow, arc. Claude's versions for the three whose bonuses protect units: Earth shots shield your unit nearest the target, Shadow shots make the target miss half its attacks for a moment, Light shots heal your most hurt unit near the tower. The shots also follow the ring of elements.
  - Claude's choices, not decisions: the pick comes free with level 5 and is final for the battle; a round can start without one, with a reminder; in co-op any player may pick for the shared tower, as any player can buy its levels, and it counts for everyone's bonuses; the numbers of the Earth, Shadow and Light shots.
- While placing a building, a Turn button turns it a quarter clockwise before you tap a tile (decided after the sixth playtest, where 1×2 buildings could only go one way). With building shapes (see Base and buildings) there are up to four ways round.
- While the biggest building in your loadout isn't placed yet, the build hint reminds you to leave room for it, and says so when no room is left (Evan, 2026-12-18, after the ninth playtest, where Bonehurler never found room: "The warning"; it named a 2×2 space then). Placing it stays a puzzle; the board keeps no spot free.
- Bigger bases (Evan, 2026-12-18: "Make the bases bigger and some of the buildings bigger"): the build board grew to 7×7; its size is still a placeholder (see Grid below). The six Gold buildings grew to 3×3 with it; since 2026-12-21 every building has its own shape instead (see Base and buildings), and the Gold ones are still the biggest.
- Base income rises by a fixed amount every round, from a lean start (decided after the playtest found build phases with nothing affordable). After the second playtest the growth was slowed, because gold piled up.
- Structure armor numbers (decided after the second playtest, where armies without siege stalled): non-Siege damage deals 100% to towers and Siege deals 150%.
- In-battle building levels have no cap; each level costs a fixed step more than the last (a steady climb), so late gold always has a use.
- Upgrading adds stats, never units. Every third level used to add a unit (a "milestone level", at full price); Evan removed both rules on 2026-12-18 and 19 (see Balance).
- Units take up space: units cannot overlap on the lane; they form ranks across it and queue behind each other, so splash and area effects only hit what is actually near the impact (decided after the third playtest, where one splash building carried every battle).
- Splash cap (decided after the fourth playtest, where one splash building still carried every win): a splash hits at most three enemies, the main target included, for both sides.
- The splash cap also covers Cinderburst (Cinder Crypt's death explosion): it hits at most three enemies (decided after the sixth playtest).
- Overtime pushes the armies: from round 8, every unit on both sides deals 10% more damage each overtime round, to units and to the tower, so the stronger army still decides the battle but a stall cannot last. Added after the fifth playtest, where battles stalled with neither tower moving. After the eighth it replaced both towers losing life by themselves (Evan: "Push the armies"), because 93% of losses happened in overtime and that drain, not the armies, often settled them. After the ninth it moved from round 10 to 8 and from +25% to +10% (Evan, 2026-12-18: "Earlier and smaller", chosen over a catch-up push for the side that is behind).
- Supports multiply the carry (decided after the fifth playtest, where one building did 92% of a win's damage because pouring gold into one building always paid best): support buildings boost the main damage building by a percentage instead of dealing their own damage, so a carry still wins but needs a team around it. The supports are the aura buildings (decided the same day): each aura multiplies the damage of every spawner it touches, and upgrading the aura raises that boost, so gold spent on auras competes with gold spent on the main building. Support bonuses on one spawner add up and are capped (decided after the sixth playtest, where four multiplying auras more than doubled one building's damage), so spreading supports across buildings pays more than piling them on one. The amounts and the cap are undecided (the demo uses 15% at level 1, 10% more per level, and a cap of +50% per spawner as placeholders).
- Melee's job is to hold the line, not to deal the damage (decided after the fourth playtest, where all-melee armies dealt a quarter of an all-ranged army's damage). No rule change: only the front rank of melee fights, and playtests judge melee buildings by how long they hold.
- Reviewed and deliberately left alone after the third playtest: no on-screen indicator of who is winning (no army-strength bar, front-line marker or round summary).
- No live line showing what is hurting your tower (like "Your tower took 340 from Headhunter Camp this round"). Offered after the ninth playtest and skipped (Evan, 2026-12-18: "Skip it").
- Copy cost: every building costs 25% more for each copy of it already in your base. This replaces "copy cost varies per building".
- Siege has no bonus against Heavy armor (decided after the sixth playtest, where enemy siege did 91% of the damage an all-melee Humans army took): Siege still deals extra damage to towers and less to Light armor. Heavy armor still resists Slashing.
- Counters are learned from hints in words on every unit and card (what its damage type is strong and weak against, what its armor is weak to and resists). The damage-versus-armor table itself is deliberately not shown.
- The player can tap or click any unit on the lane to see its stats. Building cards show unit stats, and upgrade buttons state exactly what they give.
- Tower between battles: life resets to full and in-battle upgrades reset; permanent improvements to its starting stats are bought in shops.
- Army size: no limit on units per side.
- Gold: gained as rounds progress; each player has an upgradable gold mine that raises round income.
- Gold sources: round income only: base income and the gold mine (no kill bounties, no interest).
- The gold mine and the tower are both off the grid; all grid tiles are for buildings.

## Base and buildings
- Runs should vary more (Evan, 2026-12-21: "I want runs to have more randomness ... making it harder to force a specific build by rerolling"). The next four lines, the grid inventory and the two new factions come from this. The price of a reroll keeps resetting with each new offer ("Keep resetting", chosen over a price that climbs all run).
- Your whole deck comes to every battle: there is no loadout step and no limit (Evan, 2026-12-21: "No limit"; this replaces choosing up to 6 before each battle).
- Every building you own is one copy and can be placed once per battle; to place a second one you need another copy (Evan, 2026-12-21). Selling it in battle hands the copy back, and each copy placed makes the next one dearer. Enemies follow the same rule (Evan, 2026-12-22: "Yes, only once").
- A building's health and damage roll up to 40% either way, each on its own, every time it is offered in rewards, markets and the starting shop (Evan, 2026-12-21 and 22: "Up to 40%"). An aura rolls two numbers too, and the damage it adds changes by their average. The price stays the same and each copy keeps its roll. Enemy buildings don't roll.
- Colours show how good a copy's roll is, worst to best red, grey, white (average), green, blue, orange and holographic (Evan, 2026-12-22, who set holographic at 99% and up). See `docs/cards.md`, "The roll mark".
- Grid: opens partly and grows each round of a battle in a fixed pattern. The demo's board is 7×7, opens as the centre 5×5 and adds 3 tiles a round (Evan, 2026-12-18: "Make the bases bigger"; 2026-12-19: "Have more of the grid open from the start", which overrules the 2026-12-18 "Smaller start" of the centre 3×3); the numbers are placeholders. The shape and growth pattern are set by your commander, and some battlefield modifiers change them.
- Rule-changing effects (retrigger a neighbour, copy a spawn, convert a damage type and so on) live in aura effects and in upgrade paths, not only in stats.
- Building kinds: unit spawners and aura buildings (no spell buildings, no tower support buildings). Economy buildings were removed on 2026-12-18 (see Balance).
- Rarity: 3 tiers named Bronze, Silver, Gold. The 48 buildings split 24 / 16 / 8: per faction 3 Bronze, 2 Silver, 1 Gold. Earlier notes that say "common" mean Bronze.
- Building mix per faction (spawner / aura): Humans 5/1, Dwarves 5/1, Elves 4/2, Orcs 6/0, Undead 5/1, Demons 5/1, Beastkin 5/1, Automata 5/1. Totals: 40 spawners, 8 aura.
- Building details: all 48 buildings (names, units, abilities, upgrade paths) are in `docs/building-roster.md`, written from the game's data. They began as Claude's first drafts and Evan has not reviewed them one by one; the ones he has changed are under Balance. All numbers are placeholders.
- First playable version: 8 factions, 6 elements, 48 buildings (one per faction and element pairing); it was 6 and 36 until 2026-12-22.
- Placement matters: buildings have different shapes, and auras work on what they touch.
- Every building has its own shape, made of whole tiles (Evan, 2026-12-21: "most buildings are 1x2 or 2x2 and so they end up looking really generic and boxy. I want the buildings to have more interesting shapes and fitting them on the board should be part of the challenge"). He saw all 36 drawn and said "Build them" (2026-12-21). The shapes are the `shape` rows in `godot/data/game_data.json` (picture: `docs/building-shapes.png`), 1 to 8 tiles, each hinting at its building: a horseshoe for Thunderhoof Stables, a warhammer for Frostbreaker Hall, a ring with a hole in the middle for the Moonwell. This replaces every earlier footprint (1×1 to 3×3). A building can be turned to face four ways; it is never mirrored. In 1,500 random sets of six, 98% all fit by round 4 when placed well, and 22% never all fit when placed carelessly. The enemy turns its buildings too and packs them snugly (a demo choice). Bots win 47.0% of 500 runs with the shapes, the War Map, the starting shop and no partners together (2026-12-22; the aim is 45 to 50%). Each building's own numbers haven't been measured again yet.
- The partner mechanic is gone (Evan, 2026-12-21: "get rid of the partner mechanic, i don't like it"). Touching now matters only for aura buildings: an aura works on the spawners it touches, and no other pair of buildings gains anything from standing side by side. Kinship Rune, the relic that only widened partners, is replaced by Surveyor's Stakes (see the rule relics).
- Counts use different buildings only (copies of the same building count once). Bonus levels switch on at 2, 4 and 6 different buildings of a tag.
- Factions are told apart by their count bonus: units are built on similar templates, and each faction's bonus defines its playstyle.
- Every building has two tags: a faction and an element, like origins and classes in autobattlers.
- Factions (8): Humans, Elves, Dwarves, Orcs, Undead, Demons, and since 2026-12-22 Beastkin and Automata (Evan: "Both now", to building the rules for both drafts at once). Names, colours, abilities and paths are Claude's; every number is a placeholder.
- Beastkin want open space. Open Range: each empty tile next to a spawner gives its units more damage; at 6, Stampede: every third round the army starts fast.
- Automata want copies. Assembly Line: each copy of a building strengthens all its copies; at 6, Overclock: the first copy placed arrives at the level of the one in the base. Enemies place each building once, Automata enemies included (balance pass 4 took out the second copy Claude had given them: it made no difference to how often they lost).
- Elements (6): Fire, Frost, Storm, Earth, Shadow, Light. The second tag is deliberately arbitrary: it must not follow unit type (no "ranged" or "infantry" tags), so bonuses never push the player into one unit type. Each element mixes melee, ranged, flyers and so on. Earlier notes that say "role" or "tribe" mean these tags.
- In-battle levels raise a building's stats, and its 4th level adds one of two upgrade paths (see Balance).
- Permanent run upgrades are head starts: the building arrives one level higher in every battle, 2 levels at most (see Balance). They replaced the earlier rule, where each building had two run versions, A and B, locked for the run.
- Placed buildings can be sold and upgraded in battle; they cannot be moved.
- Diving flyers wait for the army (decided after the fourth playtest, where both were dead picks): Frostwing Aerie's Frostwings hold back and dive over the front line only once the two front lines meet; Gargoyle Perch's Gargoyles fly for the enemy tower only once your front line reaches it, so the tower has other targets.
- Diving flyers with no ground army (decided after the sixth playtest): when their side has no ground units, there is no front line to wait behind, so Frostwings and Gargoyles fly ahead instead of waiting. (Fix, 2026-12-22, after "my units teleport backwards": a dive or a flight ahead that has begun is never undone, and a waiting flyer whose front line falls back flies back at its own speed.)
- Sell refund: full in the build phase the building was placed, partial once it has been through a round (percentage undecided).
- Base resets every battle; only your deck carries over.
- Placement ghost (Evan, 2026-12-19: "When placing a building have a ghost of the building like in an rts"): while a building card is picked in the build phase, a see-through copy of its model follows the pointer over your base, snapped to the tiles at the chosen turn, footprint outlined and price shown; green where a tap places it, red where it can't go or you can't pay. Mouse: hover shows it, click places. Touch: a tap places as before; a finger dragged from a free tile carries the ghost and places it on release over a good spot (nothing on a bad spot or off the base). The flat grid outlines the footprint cells instead. Local visuals only. Its look (tints, outline, price plaque) is a demo choice.

## High-level faction design
Goal: factions differ a little but work together, because a randomized run mixes them. Endgame armies should not always be a single faction's units. Three levers push mixing: coverage gaps, front-loaded bonuses and complementary bonuses.

Coverage gaps: Humans and Dwarves cover 2 damage and 2 armor types; the others cover 3 of each, and Demons all 4 damage types. No faction covers everything. The tables below are the first six factions' 36 buildings as they are in the game's data, with the six spawners that replaced the economy buildings on 2026-12-19.

| Faction | Damage types | Armor types | Spawner unit kinds |
|---|---|---|---|
| Humans | Slashing, Piercing | Medium, Heavy | melee, melee, melee, melee, ranged |
| Dwarves | Magic, Siege | Medium, Heavy | melee, melee, caster, caster, siege |
| Elves | Slashing, Piercing, Magic | Unarmored, Light, Medium | melee, ranged, caster, flying |
| Orcs | Slashing, Piercing, Siege | Unarmored, Light, Heavy | melee, melee, melee, ranged, siege, flying |
| Undead | Slashing, Magic, Siege | Unarmored, Light, Medium | melee, melee, caster, siege, flying |
| Demons | Slashing, Piercing, Magic, Siege | Unarmored, Light, Heavy | melee, melee, ranged, caster, flying |

Every faction has a melee line. Overall: 14 melee, 5 caster, 4 ranged, 4 flying, 3 siege spawners.

Roster grid (adopted skeleton). Every element has exactly 1 aura building and 5 spawners of mixed unit kinds, melee included.

| Element | Humans | Dwarves | Elves | Orcs | Undead | Demons |
|---|---|---|---|---|---|---|
| Fire | ranged | caster | caster | siege | melee | AURA |
| Frost | melee | melee | flying | melee | AURA | ranged |
| Storm | melee | AURA | ranged | flying | melee | caster |
| Earth | melee | melee | AURA | melee | siege | flying |
| Shadow | AURA | caster | melee | ranged | flying | melee |
| Light | melee | siege | AURA | melee | caster | melee |

Damage and armor per spawner. Totals: Slashing 10, Piercing 8, Magic 6, Siege 6; Unarmored 7, Light 7, Medium 5, Heavy 11.

| Faction | Element and unit kind | Damage | Armor |
|---|---|---|---|
| Humans | Fire ranged | Piercing | Medium |
| Humans | Frost melee | Slashing | Heavy |
| Humans | Storm melee | Piercing | Heavy |
| Humans | Earth melee | Piercing | Heavy |
| Humans | Light melee | Slashing | Heavy |
| Dwarves | Fire caster | Magic | Heavy |
| Dwarves | Frost melee | Siege | Heavy |
| Dwarves | Earth melee | Siege | Heavy |
| Dwarves | Shadow caster | Magic | Medium |
| Dwarves | Light siege | Siege | Heavy |
| Elves | Fire caster | Magic | Unarmored |
| Elves | Frost flying | Slashing | Light |
| Elves | Storm ranged | Piercing | Light |
| Elves | Shadow melee | Slashing | Medium |
| Orcs | Fire siege | Siege | Unarmored |
| Orcs | Frost melee | Slashing | Light |
| Orcs | Storm flying | Piercing | Light |
| Orcs | Earth melee | Slashing | Unarmored |
| Orcs | Shadow ranged | Piercing | Light |
| Orcs | Light melee | Slashing | Heavy |
| Undead | Fire melee | Slashing | Medium |
| Undead | Storm melee | Slashing | Light |
| Undead | Earth siege | Siege | Medium |
| Undead | Shadow flying | Magic | Unarmored |
| Undead | Light caster | Magic | Unarmored |
| Demons | Frost ranged | Piercing | Light |
| Demons | Storm caster | Magic | Unarmored |
| Demons | Earth flying | Siege | Heavy |
| Demons | Shadow melee | Slashing | Unarmored |
| Demons | Light melee | Piercing | Heavy |

Rarity grid (adopted). Every faction and every element has 3 Bronze, 2 Silver, 1 Gold. Gold buildings: Dwarf Earth melee, Elf Light aura, Human Frost melee, Orc Fire siege, Undead Shadow flying, Demon Storm caster.

| Element | Humans | Dwarves | Elves | Orcs | Undead | Demons |
|---|---|---|---|---|---|---|
| Fire | Bronze | Silver | Bronze | Gold | Bronze | Silver |
| Frost | Gold | Bronze | Bronze | Bronze | Silver | Silver |
| Storm | Bronze | Bronze | Silver | Silver | Bronze | Gold |
| Earth | Bronze | Gold | Silver | Bronze | Silver | Bronze |
| Shadow | Silver | Bronze | Bronze | Silver | Gold | Bronze |
| Light | Silver | Silver | Gold | Bronze | Bronze | Bronze |

Bonus levels ("narrow then wide", adopted to stop six level-2 bonuses beating every deeper build): at level 2 a count bonus gives its full numbers but only to units and buildings of that tag's own buildings; at level 4 it spreads to your whole army and gets stronger (Evan, 2026-12-22: "Yes, make it stronger", see Unit abilities); level 6 adds a different, flashy perk.

Level-6 faction perks (adopted):
- Humans, Veterans: every unit that survives a round gains a small permanent stat boost, stacking each round it stays alive.
- Elves, Double Strike: every third attack by each unit hits twice, and on-hit effects (Wildfire, Chill, Chain Lightning) trigger twice too.
- Dwarves, Masterwork: every building you place arrives already at level 2. (Changed from "one level beyond the maximum" when the level cap was removed.)
- Orcs, War Drums: every third round, all your spawner buildings trigger twice.
- Undead, Bone Colossus: every set number of deaths on the lane (yours or theirs) assembles one giant bone construct for you.
- Demons, Hellgate: every few rounds a portal opens at your front line and one greater demon steps out.

Level-6 element perks (adopted):
- Fire, Conflagration: an enemy killed by splash damage explodes, splashing its neighbours again.
- Frost, Shatter: an enemy chilled several times freezes solid for a moment, and frozen enemies take double damage.
- Storm, Thunderhead: every few seconds a lightning bolt strikes the enemy unit with the most health.
- Earth, Living Stone: stone shields regrow at the start of every round on units that are still alive.
- Shadow, Ambush: after a unit dodges, its next attack is a guaranteed critical hit for double damage.
- Light, Radiant Burst: when a unit's Divine Shield triggers, it releases a burst that heals nearby allies and damages nearby enemies.

Aura buildings buff their neighbours: an aura strengthens the units of spawner buildings touching it on the grid. Income comes from the gold mine alone; there are no economy buildings.

Complementary bonuses by unit design (no rule change): each faction's own units gain less from its bonus than other factions' units do.

| Faction | Unit profile | Its bonus suits best |
|---|---|---|
| Humans | sturdy, low damage | Discipline: fragile hard-hitters |
| Elves | fast, fragile, light hits | Swiftness: slow heavy hitters |
| Dwarves | few, slow, heavy hits, cheap upgrades | Master Craft: costly upgrade paths |
| Orcs | many cheap bodies | Warband: buildings with 1-2 elite units |
| Undead | durable, slow to die | Reanimation: swarms that die often |
| Demons | few, elite, ranged/caster/flying lean | Terror: big melee front lines |

## Faction count bonuses
Each grows at 2, 4 and 6 different buildings of the faction; numbers undecided.
- Humans, Discipline: all your units take reduced damage.
- Elves, Swiftness: all your units move and attack faster.
- Dwarves, Master Craft: in-battle building upgrades cost less gold.
- Orcs, Warband: spawner buildings produce extra units.
- Undead, Reanimation: when one of your units dies it has a chance to rise again as a weak skeleton.
- Demons, Terror: enemies near your units deal less damage.

## Element count bonuses
Each grows at 2, 4 and 6 different buildings of the element; numbers undecided.
- Fire, Wildfire: your units' attacks splash a little damage onto enemies next to the target.
- Frost, Chill: your units' attacks slow the movement and attack speed of enemies they hit.
- Storm, Chain Lightning: your units' attacks sometimes arc to a second and third enemy.
- Earth, Stoneskin: your units spawn with a stone shield that absorbs a set amount of damage.
- Shadow, Evasion: your units have a chance to dodge attacks entirely.
- Light, Divine Shield: the first time each unit would die, it survives with a sliver of health and is briefly invulnerable.

## Combat rules
- Damage types: Slashing, Piercing, Magic, Siege. Armor types: Unarmored, Light, Medium, Heavy.
- Damage vs armor (Siege has no 200%: see Battle):

| | Unarmored | Light | Medium | Heavy |
|---|---|---|---|---|
| Slashing | 200% | 100% | 100% | 50% |
| Piercing | 100% | 200% | 50% | 100% |
| Magic | 50% | 100% | 200% | 100% |
| Siege | 100% | 50% | 100% | 100% |

- Towers have a special structure armor of their own: non-Siege 100%, Siege 150% (see Battle).
- Unit kinds: melee and ranged, flying, casters and support, siege.

## Enemy
- AI plays by the same rules with a hidden base; you learn its buildings from the units that appear.
- Each encounter's enemy has a preset themed building pool.
- What the AI knows depends on difficulty: only your units on lower tiers; it can see your base on higher tiers.
- Encounters vary through battlefield modifiers and unique boss mechanics. No enemy head start: the enemy starts every battle with nothing placed and the same gold as you.
- Difficulty ramps through smarter AI, a stronger enemy pool, a tougher enemy tower and a strongest spawner that levels up (next line). The enemy gets no extra gold or income (Evan, 2026-12-17, after the seventh playtest). Enemy buildings arriving upgraded on later floors (Evan, 2026-12-18: "Enemies grow", then "Arrive upgraded") was set back to level 1 everywhere on 2026-12-19 ("Level 1 start", see Unit abilities).
- The enemy's strongest spawner gains 1 level every 2 floors, on top of the level its buildings arrive at (Evan, 2026-12-18, after the ninth playtest: "Strongest spawner"). The strongest spawner is the one in its pool with the most units per spawn times each unit's health and damage rate, and every copy it places arrives at that level. The floor where it starts is undecided; since balance pass 4 (2026-12-22) it is one level up in the last battle floor before the boss and in the boss fight ("Ease the ramp" had only the boss's). The scout used to show that level; Evan's note of 2026-12-21 ("there is way too much information displayed") replaced that, so it stays hidden (see Scouting under Run structure).
- AI tries to counter the buildings you place. Encounters get harder through the run.

## Enemy AI rules
Written on paper on 2026-12-16 and built (`aiBuild` in `godot/sim/sim.gd`); all numbers undecided.
- Timing: the AI commits its builds at the start of each build phase, using only what happened up to the end of the last round. It never reacts to what you place in the current phase.
- What it reads (fair tiers): your whole army seen on the lane: how much of each damage type and each armor type, and how many flyers.
- Opening: each encounter has a short authored themed opening (its first two or three placements); scoring takes over once it has seen your army.
- Choosing a building: it scores every building in its pool (damage that beats your armor mix, armor that resists your damage mix, progress toward its own count bonuses) and buys the best score it can afford.
- Placement: it tries every open position and every way round, and takes the one with the most aura coverage, breaking ties toward packing snugly so big shapes still find room.
- Spending: one adaptive rule for every enemy. It grows the mine while safe and switches to buildings when losing. It never buys tower upgrades (decided after the sixth playtest): all its gold goes to buildings and the mine. "Safe" is judged by army strength: the total value of its surviving units compared with yours.
- Re-countering: the AI can sell under the same refund rules as the player (full in the phase placed, partial later) and rebuild into counters.
- Getting smarter through the run: two dials. Reaction delay (early enemies counter what they saw two or three rounds ago, late ones last round) and mistake rate (early enemies sometimes take their second or third best score). Since "Ease the ramp" the demo uses 5 rounds early, 2 later, and 1 for elites and the final boss (placeholders).
- Pool size grows through the run: early enemies have 3 buildings (4 until 2026-12-22, see "Lighter early enemies" under Unit abilities), mid-run 6, elites and the boss 8.
- Elites and the boss use the same rules with the sharpest dials and the 8-building pool; the boss's unique mechanics sit on top as special buildings or rules.
- Boss rules (Evan, 2026-12-18, after the ninth playtest: "A few rules", then "Swarm Lord and Last Stand"): each run rolls one boss rule. Claude made up the names. Swarm Lord: the boss's spawners send 1 extra unit, each with less health, so splash pays off. Last Stand: once the boss's tower drops below a share of its life, its units hit harder. Elemental Ward and Ironclad Host were offered and not picked. The numbers are placeholders: extra units at 45% health, and 1.8x damage below 40% tower life. The mid-run boss has the other rule. In co-op every boss base has the run's one rule. You read a boss's rule by clicking the boss on the map (see Run structure).
- The last boss's second phase (Evan, 2026-12-22, after critic pass 15: "Do all of them simultaneously", to five ideas for the critic's scores; then "The Ashen Warlord", chosen over a second warband). At half tower life his gate bursts: fire takes both armies, the round ends, and both sides build again on an empty lane. The Ashen Warlord then fights in person with what was left of the tower's life; killing him wins, and the empty tower neither shoots nor can be hurt. Losing the fight still ends the run. Both boss rules go on as before. Only the last boss has it. Names and numbers are Claude's: he deals 60 damage every 1.4 seconds to up to 3 units, hits flyers, can't be slowed or stunned, and wears Heavy armor. A flame marks half life on his bar, and his map pop-up tells the rest. Measured on the same 400 seeds, without and with it: runs won 43.2 and 43.5%, the last boss beaten 69 and 70% of the time in 11.8 and 12.7 rounds; the 58 wins by round 8 took 6.3 rounds and now 9.1, and 86% of them are still wins. Also tried: a second warband (his base burns and he spends the same gold on one of other factions: 40.5% of runs) and shutting your best building every round (26% against 45%). He uses the Wight's model for now; one of his own is a question for later. With the nine battle twists in too: 43.8% of 600 runs won (seeds 1 to 600), and 44.7% when the same last bosses are fought without him.
- The enemy upgrades smartly (decided after the fifth playtest, where it bought copies first and upgraded only with leftover gold, so loadouts that upgrade won 83 of 100 simulated battles): each round it compares upgrading a building with buying a new one and takes the better value, like a good player.
- Higher difficulty tiers, when the AI can see your base: it reads your placed buildings and levels to counter what will spawn next round, and also reads your gold and mine level, so it rushes when you are greedy and goes greedy when you are not.

## Run structure
- Before a run: choose a commander and a difficulty tier.
- Commander gives a passive bonus, a unique building, and changes the tower. First playable version has 1 to 2 commanders.
- Start: a starting shop (see Starting shop below).
- Normal battle win: choose ONE of a 1 of 3 building or a 1 of 3 upgrade (a head start) for buildings you own. Relics are not offered on normal wins, so relics keep a cost.
- Relics come only from elites, shops and the mid-run boss. There is no limit on how many you can hold.
- Relic offers lean toward your deck (Evan, 2026-12-22: "Do all of them simultaneously", to five ideas of which this is part; in the game since 2026-12-23): part of each offer is drawn by how many buildings you own of the relic's faction or element, and one place stays open to every relic. How it works: `docs/run-layer.md`.
- The Thrown Gauntlet, an event to accept or leave: your next battle becomes an elite, and winning it gives 2 relics (Evan, 2026-12-23: "I like the thrown gauntlet but not the others", to five events drafted by Claude). Turned down: The Twin Vow, The Moneylender's Key, The Grim Recruiter and The Bone Toll.
- Boss win: account experience, and it unlocks the next difficulty tier when beaten on your current highest tier. No in-run reward, since the run ends there. (Account experience waits for the Steam release. The tiers are built: see "Difficulty tiers" below.)
- A 1 of 3 reward can be skipped for run currency.
- A 1 of 3 offer can be rerolled for run currency; each reroll of the same offer costs more than the last.
- Tag relics: twelve relics, one per faction and element, each counting as +1 building of its fixed tag.
- Tag-change events: some events let you pick one building and change either its faction or its element to a tag you choose.
- Shops use a separate run currency; battle gold stays inside each battle.
- Shops sell buildings, relics and tower upgrades (not building upgrades), and buy buildings: you can sell a building from your pool for run currency, in shops only. There are no other removals.
- Permanent building upgrades come from random events and the dedicated map node (one free upgrade per visit).
- The whole map is visible from the start of a run, boss included. Evan's words, 2026-12-17: "All of it".
- Scouting: clicking a battle on the map shows who it is, the enemy's factions and its tower's life, so you can choose your path by it. The enemy's elements are hidden (Evan, 2026-12-21: "when you click on a battle, there is way too much information displayed. no need to display the floor number or the fact that it is a battle, that is clear from the icon. which elements the enemy uses should be hidden. remove the text that says 'Its buildings stay hidden; it brings 4 kinds of building and may place one of each'"). This replaces showing the elements and, from "Real numbers" (2026-12-18), the number of kinds of building.
  - The pop-up has no Close button (a click elsewhere, Escape or the controller's B closes it), and its button says "Fight" on a battle (Evan, 2026-12-21: "Remove the close button, 'travel here' should say 'fight' if its a battle"). Claude picked the other words: Trade (market), Explore (event), Upgrade (anvil), Rest (rest site).
- The boss rules show only when you click a boss on the map (Evan, 2026-12-21: "remove the text about the boss rules, if the player wants to know the boss rules they can click on the bosses in the map to read them"). This replaces the line that showed them from the start of the run.
- The run map is the War Map (Evan, 2026-12-21: "War Map", picked from three prototypes, after "this screen doesn't really need to be 3d, it doesn't look good as it is"): one flat inked parchment showing the whole run, left to right. It replaces the 3D Campaign Diorama of 2026-12-18.
- Nothing on the run map moves by itself (Evan, 2026-12-21: "the moving yellow arrows showing the possible paths give me motion sickness"), and the hint line "Choose a glowing camp to scout it" is gone ("this text is completely unnecessary").
- Relics affect battle economy and units and combat (not the tower, run or map). Two later additions: tag relics, and Surveyor's Stakes, which opens more of the grid.
- Rule-changing relics (Evan, 2026-12-18, after the ninth playtest: "Rule-changing relics", then "Build all five"): five relics that change a rule, sold and won the same way as the tag relics (markets, elite wins and the mid-run boss), to pull builds away from leaning on one carry. Names and rules made up by Claude:
  - Lattice Compass: aura buildings reach every building within 2 tiles, not only the ones touching them (Evan, 2026-12-19, after critic pass 11 and balance pass 2 found the diagonal version did nothing measurable: "Reach 2 tiles", chosen over replacing the relic). It started as: aura buildings also touch diagonally.
  - Surveyor's Stakes: your base opens every battle with 6 more tiles (Evan, 2026-12-21: "Surveyor's Stakes", chosen over leaving four rule relics). It replaces Kinship Rune, whose mechanic was removed (see Base and buildings); a saved run that held the Rune loads without it. The 6 was tested on 2026-12-22: bots given it from the start won 51% of 500 runs against 47% without, in line with the other relics.
  - Mixed Ranks Pennant: your units deal +4% damage for each kind of spawner you have placed (melee, ranged, caster, siege, flying). It replaced Ferryman's Coin (selling a building always refunds the full price), which the tenth-playtest critic found worth about 20 gold a battle, 45% run wins against 46% without (Evan, 2026-12-18: "Replace it", chosen over a refund that grows each round a building stood, then "Mixed Ranks Pennant", chosen over Quartermaster's Ledger and Muster Horn). The +4% is a placeholder. A saved run that held Ferryman's Coin gets the Pennant.
  - Skyhook Charm: your melee units can hit flying units. It replaced Pathfinder's Chalk (build on locked rubble at double the price), which the tenth-playtest critic found never fired (Evan, 2026-12-18: "Replace it", then "Skyhook"). A saved run that held Chalk gets Skyhook.
  - Lone Banner: a spawner with no copies in your base spawns 1 extra unit every 3rd round.
  The 1 extra unit and every 3rd round are placeholders. In the demo since 2026-12-18; 1 extra unit every round was far too strong in the sims (run wins 50% to 72%), every 3rd round gives 56%.
  Your base marks what each rule relic affects (Evan, 2026-12-18, after the tenth-playtest critic found nothing shows when they fire: "Markers only", chosen over markers plus a line per relic in the after-battle report). Each affected building carries the relic's icon (Skyhook Charm: melee spawners; Lone Banner: spawners with no copies; Lattice Compass: an aura and a building it reaches without touching), and the Mixed Ranks Pennant shows its current bonus as one flag on the base.
- Elites reward a relic, rarer buildings in the 1 of 3 choice, and extra run currency.
- The elite's relic is a pick: an elite win offers 3 relics you don't have yet and you take 1 (Evan, 2026-12-18, after the tenth playtest: "Pick of three", chosen over a market line saying what each relic does for your pool). The 3 are drawn from all relics, tag and rule alike, and the relic is taken before the building in the demo (demo defaults, not decisions). Tuning, smart bot over 300 runs with a relic from the start (baseline 44% to 45%): Lone Banner 50% to 51%, Kinship Rune (since taken out) 48%, Lattice Compass and Ferryman's Coin 46%, Pathfinder's Chalk 42% at double price, 45% at 1.5 times and 46% at the normal price. The bot doesn't build around a relic, so these only show what a relic does by itself; the numbers were left as they were.
- Elites are built from only a few elements (Evan, 2026-12-17, after the seventh playtest: "Fewer elements"; the scout listed elements then). The cap is undecided (the demo uses 4 as a placeholder).
- Roads between map stops: 3 to 4 stops per floor, every stop reachable, every path reaching the boss, and no two roads crossing. Evan first asked for fewer (2026-12-18: "Fewer connections between map nodes", "Merge fewer roads", then "Still too many paths on the map" and "Fewer crossings"), and after critic pass 11 for "More forks" (2026-12-19, see Balance), which is how maps are made now. The exact numbers are placeholders.
- Branching node map in two acts, 17 floors, with 10 to 12 battles in a run (elites and bosses included) and about 2 hours to play. It started as one act with one boss and 8 to 10 battles; Evan picked "Both" for a mid-run boss and a camp before the final boss (2026-12-19, see Unit abilities), then "2 more" battle floors in act two (chosen over 4 more, 2 per act), then a rest site before the mid-run boss (2026-12-21, see Rest sites).
  - The mid-run boss stands alone on floor 7. Demo choices (placeholders): it is named The Iron Regent; its strength is a pool of 4 since "Ease the ramp"; its prize is a pick of 1 from 3 relics, then 1 from up to 3 Gold buildings you don't own, plus elite crowns; Echoes never stand there.
  - The rest site, Vigil Fire, greys out the life with full lives, sells a normal market, and can be left without choosing; in co-op each player chooses, and a life back is the team's.
- Starting shop: a run opens with a shop instead of a draft (Evan, 2026-12-21: "I don't like the idea of a starting draft, lets do a starting shop instead"). This replaces "Draft 4 of 6" (2026-12-17). You get crowns to spend on buildings at the usual shop prices, and "Spend it or lose it" (Evan, 2026-12-21, chosen over crowns that carry over): crowns you don't spend are gone when the run begins. It has one free reroll, as the draft had ("Free reroll", 2026-12-18), which redraws every building you haven't bought ("Keep it as is", 2026-12-18).
  - Placeholders: 160 crowns, 8 buildings in stock, 1 free reroll. Measured with the smart bot on main after the Frost Wolves change (1,000 runs each): 41% of runs won, the same as with the draft (41%), and the first four battles go the same way (63 to 71% won). It buys 3 or 4 buildings. 200 crowns also gives 41% (1,000 runs), 120 gives 40%, 6 in stock 39% and 10 in stock 42% (500 runs each), all within the noise, so changing them moves little. On the War Map with its extra rest sites (1,000 runs each), 49% of runs are won with the shop (55% with the draft), so the shop sits inside the 45 to 50% aim.
  - Demo choices: you need at least one spawner to begin; an aura that would leave you with no spawner and no crowns for one can't be bought yet; beginning with crowns that could still buy something asks once more; in co-op each player has their own starting shop; a run saved during the old draft opens the shop instead. Claude named the shop The Quartermaster.
- The first market of a run has two cheap Bronze buildings and one cheap relic (Evan, 2026-12-18, after the eighth playtest: "2 cheap buildings and a cheap relic"). You can buy all three deals if you can afford them (Evan: "All three"). The cheap buildings cost 20 crowns, so a player who lost both first fights (10 crowns each) can still buy one (Evan, 2026-12-18, after the ninth playtest: "Cheaper first market"). The relic's price is undecided (the demo uses 40 crowns as a placeholder). That cheap relic is always a rule relic you don't have yet, so a rule relic can arrive early enough to build around (Evan, 2026-12-18, after the tenth playtest's relic pass: "Market relic", chosen over a pick of 3 rule relics at the start of a run). In sims of 300 runs with a bot that buys it and builds around it, 70% of runs held a rule relic (was 23%) and run wins were 48% (was 47%).
- The starting shop shows the buildings you have bought so far, with a count of each faction and element among them (carried over from the starting draft; Evan, 2026-12-18: "In the draft, you should be able to see what you've already drafted", then "And a count of the themes you've drafted"). Layout and wording are demo choices.
- The inventory is a grid (Evan, 2026-12-21: "I want you to build a new inventory that is a grid itself"). Every building copy takes up its real shape in it; it starts small and a full grid means selling or skipping ("Limited space"). More room is bought at markets with crowns (Evan, 2026-12-22: "Buy it at markets", chosen over winning battles and over picking it as a reward). It replaces the deck list and the market's sell list. Rules, numbers and screens: `docs/inventory.md`.
  - Placeholders, from sims: 5 by 4 tiles open of 8 by 6; 6 tiles for 40 crowns, 15 more each time, twice a market.
  - Demo choices: selling works any time between battles at half price, but never the last building that sends units; a building with no room waits beside the grid with Skip, Sell and Take in view.
- Rest sites (Evan, 2026-12-21: "add a rest site before the mid run boss and make it so that there is a path that has at least 3 rest sites"): one stands right below each boss, so every path meets two, and one stop on the way through act two is a third, so every map has a path with 3. Each works like the Vigil Fire: a life back, a head start or a market. The rest site below the mid-run boss has a floor of its own, so a run is 17 floors (was 16), with the same 10 to 12 battles, and the mid-run boss is on floor 7. Which act two floor holds the third (one of the two with no battles) is a demo choice. Measured with the smart bot (500 runs each): whole runs won 56% (was 41%); 52% with only the one below the mid-run boss.
- Lives: a run starts with 3 and they cannot be regained, except at a rest site. Losing a battle costs a life; you move on with a 1 of 3 pick limited to Bronze buildings.
- Losing the boss battle ends the run regardless of lives left. Asked again after critic pass 15, with the last boss costing a life and offering another try instead (50% of test runs won against 44%, same 288 seeds), he kept it (Evan, 2026-12-22: "Keep it as it is").
- Selling in shops can take your pool down to 1 building, never to 0. Evan's words, 2026-12-17: "Keep 1".
- Losing a battle (not the boss) pays a little run currency, so a run going badly can still shop. The amount is undecided (the demo uses 10 as a placeholder, against 25 for a normal win). Evan's words, 2026-12-17: "Losses pay a little".
- Leaving a battle partway through a run counts as a loss (a life lost and the loss pick; the run ends if it was the boss or the last life). Evan's words, 2026-12-17: "Counts as a loss". Reloading or closing the page during a battle counts as a loss the same way (Evan, 2026-12-17: "Counts as a loss").
- Meta progression: unlock new buildings and difficulty tiers only (no permanent power). New buildings unlock through account level (experience from every run). Difficulty tiers add stacking modifiers, one new rule per tier, ascension style.
- Battle twists (Evan, 2026-12-22: "Do all of them simultaneously", to five ideas for the critic's score, then "Put the nine in"): every battle and elite between the mid-run boss and the last boss is fought under one rule, the same for both sides, shown on the map from the start of the run. Nine are in the game: Tight Quarters, Ley Line, Thick Fog, Scorched Ground, Masons' Strike, Empty Veins, Rust Moon, Restless Dead and Gathered Banners. Crumbling Walls was left out, because it changed fights the least. What each does: `docs/run-layer.md`, "Battle twists".
- Difficulty tiers no longer wait for Steam (Evan, 2026-12-22, 6:10 PM: "Do all of them simultaneously", said to a list of five ways to a better critic score that named the tiers and that he had set them aside until Steam). This replaces "Wait for Steam" of 2026-12-18 for the tiers only.
  - Five, in this order; each keeps the ones before it (Evan, 2026-12-22, 11:22 PM: "Add all 5", to Claude's draft of these names and rules):
    1. Spoils of War: every elite and the mid-run boss carry a relic that works for them, shown when you click them on the map. Beat them and it is one of the three you pick from.
    2. Dead Weight: a lump of rubble covers 4 tiles of the inventory's first block, in another place each run, for the whole run.
    3. Watchful Foes: enemies build against what stands in your base, not against what they saw some rounds ago, and rush you while your gold mine is ahead of theirs (Evan's own rule for higher tiers, see Enemy AI rules).
    4. Weary Champions: from the mid-run boss on, the unit building that dealt the most damage sits out your next battle, the last boss's included. Never your only unit building.
    5. Twin Crowns: the last boss has both boss rules, in both phases of the fight.
  - Runs won by the test bot, the same 152 seeds each, on dd13433 (twists, the Ashen Warlord and the Thrown Gauntlet in): Normal 44%, then 43, 44, 27, 18 and 13% on tiers 1 to 5. Shares this size move about 4 points either way by chance, so tiers 1 and 2 are as hard as Normal for the bot.
  - Demo defaults, not decisions: New run goes straight to the starting shop until the first win; after it, a Difficulty screen asks, with the tier you chose last already picked. A locked tier shows its rule. Someone who won a run before the tiers came starts with tier 1 open. Co-op runs have no tiers yet and open none.
  - Tier progress is saved with the run save, in the Steam cloud when there is one.

## Platform and presentation
- Unit looks (Evan, 2026-12-22): "The rarer and more upgraded a unit is should be indicated somehow in its visual 3d model. Higher level and rarity units should get fancier animations. Lets do some particle effects or something cool like that". Built: metal for rarity, element power for level, on every unit (`docs/unit-looks.md`). He said "Looks good" to the strength.
- PC (Steam). 3D battle view with a player-controlled camera (pan and zoom along the lane).
- Battle perspective: the lane runs roughly top to bottom on screen as a slight diagonal (bottom-left to top-right, isometric style). Your tower is at the bottom, the enemy tower at the top.
- Battle screen, Godot version (Evan's notes of 2026-12-21, item 7):
  - Camera: "WASD and arrow keys should pan the camera. research standard RTS controls and implement them". The set and its sources are in `docs/controls.md` (Claude's choice: H your base, Space the fight, Home resets the view, screen edge, middle drag; the command letters moved off WASD: upgrade U, path A Z, path B C, sell Delete).
  - The console's middle: "way too much information presented in a wall of text that will make players balk". It shows the name and level, one row of stat icons, one short ability line and small chips that say more on hover; the two upgrade paths appear only when it's time to pick. With nothing selected it hides.
  - "for a new game, default the playback speed to 1x": every new run starts at 1x; a speed picked during the run is kept from battle to battle.
  - Removed: "Pick a building to place, or tap one in your base to upgrade or sell it" and "Last round: Base income +40. Base income rises 5 each round". The status line now shows only for a problem.
  - "move the bonuses to a floating menu in the top left of the battle/build screen. scouting can be on the top right under where the coins and income is currently displayed". The enemy's elements are left out of scouting, as on the map.
  - "i should be able to see my opponents gold mine level": it heads the scouting list, live.
  - Lane floor: "make the lane floor texture more interesting, its just kind of a shitty brown path right now". Now mossy flagstones at your tower that break up into rutted earth and end in burnt stone at the enemy's, painted by `godot/battle/tools/paint_floor.py`.
  - Lane edges: "Can we make the edges of the lane look a little less straight" (Evan, 2026-12-21). The border wanders outward by up to nearly 4 m, differently on each side, with grass in the dips, loose stones and worn patches beside it. The ground units walk on is unchanged and never shows grass at its rim.
- Build area (Evan, 2026-12-22: "Improve the look of the ground under the build section. And the build area in general needs an update"): **Mason's Court** (his pick, over Palisade Yard and Green Terrace; the names are Claude's). A low stone wall round a yard of cut flagstones, with a worn dirt apron outside.
  - An open tile is pale, dressed stone. A tile that isn't open yet is dark earth under brush and rubble. The tiles that open next are cleared and roped off with stakes.
  - The pale, blue-grey stone and the grass in the joints keep it apart from the warm stone round the tower. Nothing on it moves.
  - The enemy's base has the same court in its team colour. The Classic art set keeps the old slab.
- Gold mine (Evan, 2026-12-22: "Make a better gold mine in blender"): modelled in Blender, and its look shows its level, from boarded up at 0 to heaped with gold at 8. The floating "Gold mine Lv" label over it is gone, since the mine's button already shows the level (Claude's choice, after his wish for less text).
- Engine: Godot 4.7 with GDScript (Evan, 2026-12-18: "GDScript", chosen over C#). GDScript's maths matched the browser demo's, which let the port be checked battle by battle. A 200-unit test showed Godot can handle the unit counts (normal skeletons first, baked animation later if needed).
- Godot port and Steam plan: https://claude.ai/artifact/1MZAYYfa7i7mh1MQy24S4s. Everything in it is undecided unless listed here.
- Browser demo: removed (Evan, 2026-12-22: "Get rid of the browser demo and it's code"). This replaces "Replace with godot web" of 2026-12-18, which would have frozen the demo and put a Godot web build in its place: Godot is the only version, and a web build is made only if he asks for one. The demo's page, screens, 3D view, music and online play are gone; its rules files stay only until the numbers, the tests and the sims work from Godot itself. Rules changes are made only in Godot from then on.
- Launch platforms: Windows, Linux and Steam Deck. Mac and phones come after launch (Evan, 2026-12-18: "Windows Linux steam deck").
- Steamworks sign-up (Evan's own step: $100 fee, tax form, identity check): starts once the Godot version matches the browser demo, not before (Evan, 2026-12-18: "Wait for the port"). The tax check can take up to 30 days, so Steam features may wait on it. The versions have matched since 2026-12-19, so it can start whenever he likes.
- Daily run (the same seed for everyone, with a shared score): waits for the Steam version and Steam leaderboards (Evan, 2026-12-18, after the ninth playtest: "Wait for Steam").
- Difficulty tiers waited for the Steam version too, so tier progress lives with the Steam account (Evan, 2026-12-18, after the ninth playtest: "Wait for Steam"). **Replaced on 2026-12-22**, when he asked for them now (see Meta progression). How they work, and the five of them, are decided (see Meta progression).
- Building unlocks (new buildings open up as your account levels up from every run) wait for the Steam version too, with the tiers, so all account progress lives in one place (Evan, 2026-12-18, after the ninth playtest: "Wait for Steam"). Steam-era features so far: the daily run and building unlocks.

## Steam version: art
- Art style: hand-painted textures, the Warcraft 3 look, chosen over flat colours on low-poly shapes (Evan, 2026-12-18: "I prefer hand painted"). AI-made textures will need cleanup to match from model to model.
- Who makes the art: Claude makes the final models and hand-painted textures, and Evan reviews them (Evan, 2026-12-18: "You make the art", chosen over hiring a freelance artist).
- Every unit has its own model; no two units share a body (Evan, 2026-12-18: "Can we get distinct models for each unit?"). The six body shapes (foot soldier, brute, archer, caster, flyer, siege engine) still set how a unit moves; each unit is dressed on its own (face, armour, weapon, headgear). The looks are Claude's work under "You make the art"; Evan reviews them. `tools/art-compare.html` shows every unit in both sets.
- Every unit moves and fights in a way that fits its weapon and body (Evan, 2026-12-18: "Give them better animations"). Pikemen jab, the Fallen Lancer drives a couched lance, Frostbreaker slams its hammer two-handed, Nightblade jabs with both daggers, Grunts and goblins chop, the Cinder Ghoul rakes with its claws, the Greater Demon swings its blade flat; each has its own walk. Each caster casts its own way, flyers fly by kind (heavy wyvern and gargoyle beats, gliding birds, a drifting wraith). The Skeleton collapses and its skull rolls off; the Wraith dwindles away. Claude's work under "You make the art"; Evan reviews them. The model viewer (`tools/model-viewer.html`) plays them.
- Units are rebuilt in Blender: sculpted models with skeletons, hand-painted textures and keyed animations, saved as glTF (Evan, 2026-12-18: "Rebuild in Blender", after "You can do better with the models and animations"). Still Claude's work under "You make the art". One finished unit is shown to Evan before the rest are made.
- After seeing the first one, the Fallen Lancer, Evan asked for the rest the same way (2026-12-18: "The other units should get similar treatment"). Every unit has a Blender model with a painted texture and stand, walk, attack and die animations, viewable in the model viewer page: 34 now, the 30 spawner units and 4 summoned ones.
- Still to decide: proportions, the colour palette for each element, and the camera angle.
- One battle screen for both phases (Evan, 2026-12-18, after the tenth playtest: "Combine the building and combat ui", then "Same rules", chosen over building during combat): building and combat share one screen, and you still build only between rounds. Also asked: "Make the building ui nicer". Layout: one battlefield, chosen over a stacked lane and base (Evan: "One battlefield"): your base sits on the battlefield behind your tower, so the lane and your base are one 3D scene. This replaced a base grid that slid in as a panel.
- Modes: single player, co-op for 2 to 4 players (see Co-op) and asynchronous battles against Echoes (see Echoes; hidden for now). Both multiplayer modes were added to the browser demo on 2026-12-18.

## Asynchronous multiplayer (Echoes)
- **Hidden for now** (Evan, 2026-12-22, 1:59 PM: "Hide echos for now. We will bring them in later."). This replaces that morning's "No, keep them" until they come back. `ON` in `godot/steam/echo_store.gd` is the one switch, and it is `false`: every normal stop is the built-in enemy, nothing on screen speaks of Echoes, no battle is kept or shared as one, and a saved run with Echoes on its map plays on with the built-in enemies. The code, the training Echoes and the tests stay. Setting `ON` to `true` brings all of it back, the test bot's default included. The rest of this section says how Echoes work while they are on.
- Plan: https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH. Ghosts of other players are called Echoes (name Claude made up). Everything in the plan is undecided unless listed here.
- An Echo rebuilds the other player's real base each round: at the start of every combat round its base becomes the base that player really had in that round of their own battle. It has no gold and makes no choices, so it does not react to you. Evan's words, 2026-12-18: "Rebuild their real base" (chosen over the enemy AI playing their buildings).
- Where Echoes are stored: through Steam, with no server of our own. Evan paused the choice of an outside storage service, "hoping there is something in the steam ecosystem we can leverage" (2026-12-18). The plan was then rewritten to keep each Echo as a small file attached to a Steam leaderboard entry, and Evan said "Start building Echoes". The details (one board per rules version and floor, how Echoes are matched) are in the plan and are not decisions.
- Without Steam, the game uses training Echoes (made by bots with `godot/bots/make_echoes.gd`) and the player's own past runs. Echoes appear at normal battles only; elites and the boss stay the enemy AI. Built and merged on Evan's "Start building Echoes" and "Merge all four" (2026-12-18). Co-op battles get no Echoes for now (a demo default, not a decision).
- Floor 1 is always the enemy AI, never an Echo, and the map marks Echo battles with their own icon (teal rings), so taking one is the player's choice. Evan's words after the tenth playtest, 2026-12-18: "AI first floor" (chosen over serving only training Echoes that pushed). The icon and colour are demo choices, not decisions.
- Echoes stay as strong as they are, with no cap on their strength (Evan, 2026-12-22, after critic pass 14: "No, keep them"). He was asked whether they should be at most 80% as strong as the player. Measured with the smart bot on the same 150 seeds: 45% of runs won without Echoes, 25% with them as the game is, 46% with the cap. Every normal stop from floor 2 on was an Echo in those runs. Balance test runs follow the switch above: they leave Echoes out while the game does. Win rates measured before this date leave them out too, unless they say otherwise.

## Co-op
- Co-op for up to 4 players: the lane is wider and every player's units march in the same lane against the enemy (Evan, 2026-12-18: "Add a coop mode where the lane is wider and each player's units appear in the same lane. Up to 4 players"). This replaces the earlier idea of panning sideways to a partner's lane.
- Players connect online with a room code: each plays on their own device, and the host's copy runs the game (Evan, 2026-12-18: "Online with a code").
- Co-op players go through a whole run together: one shared map and shared lives, and each player shops for their own buildings (Evan, 2026-12-18: "Whole run together", picking that option as described).
- Co-op players defend one shared tower: the team wins or loses each battle together (Evan, 2026-12-18: "One shared tower").
- The enemy grows with the team: one enemy base (its own AI) per player, all feeding the one enemy tower and the shared lane (Evan, 2026-12-18: "One base per player").
- The next stop on the run map is a team vote: everyone taps a stop, the most votes win, and the host breaks a tie (Evan, 2026-12-18: "Team vote").
- Any player can buy the shared tower's next level with their own gold, as in single player (Evan, 2026-12-18: "Any player buys").
- Every player's units appear anywhere across the wider lane, mixed from the start (Evan, 2026-12-18: "Anywhere across lane").
- Each player's units carry a small ring in that player's colour, so mixed armies can be told apart; faction colours stay on the units (Evan, 2026-12-18: "Colour ring"). The colours, named by Claude: Gold, Teal, Violet and Rose, switching to Yellow, Green, Pink and White with the colourblind-safe setting (details in `docs/run-layer.md`).
- Built and merged into the demo on 2026-12-18 (Evan: "Merge co-op"). Defaults the demo chose (everyone taps Ready, a player who leaves plays on by itself, no saving, no Echoes) are listed in `docs/run-layer.md` and are not decisions. Not yet tested between two real devices.

## Build variety study (2026-12-18)
- Evan asked for an analysis of how varied builds are, and whether more factions or more loadout slots would help. Write-up: https://claude.ai/artifact/SGk9Gio7t375CEaQJYWHeK; harness and results are in the Claude project's shared folder (`tug-of-war-game/build-variety/`).
- Findings, not decisions: about 5 of the 24 spawners carry won battles and Fallen Bastion alone carries 55%; 8 loadout slots raised run wins (61% to 66%) without adding variety. The study recommended keeping 6 slots and holding off on new factions; Evan's picks of 2026-12-21 and 22 go the other way on both (see Decided, not built yet). It was measured before the shapes, the six new spawners and the balance passes.
- Prototyping its two top ideas, Keystones and Kindred offers: "Not yet" (Evan, 2026-12-18). Don't build them without asking.

## Balance (2026-12-18)
- Fallen Bastion is toned down with both changes together (Evan, 2026-12-18, after balance pass 1: "Bigger cost and less health"): cost 50 to 60 gold, and the Fallen Lancer's health 260 to 210. Both numbers are placeholders. Sims (smart bot, paired seeds): with it forced into every run, run wins 67% to 55%; the bot makes it the carry in 33% of battles (was 55%), and its share of the damage drops from 80% to 48%; overall run wins 49% to 40%, which overstates the drop because the bot's drafting doesn't adapt. Full study: `docs/balance-pass-1.md`.
- Economy buildings are to be removed, with the gold mine doing that job; their slots become more unit-producing buildings (Evan, 2026-12-18: "Let's take away economy buildings and use the gold mine for that purpose", then "Replace the economy buildings with more unit producers"). The six new spawners follow the same draft (Evan, 2026-12-19: "Fine"): each keeps its slot's faction, element, rarity and size: Thunderhoof Stables (Humans, Storm), Chapter of Dawn (Humans, Light), Flamecaster Foundry (Dwarves, Fire), Stonebreaker Gate (Dwarves, Earth), Frostfang Kennels (Orcs, Frost) and Imp Warren (Demons, Shadow). Their numbers are placeholders.
- Upgrading a building no longer adds units: the milestone extra unit (every third level) is removed, and each level raises the units' stats by more to make up for it (Evan, 2026-12-18: "Upgrading buildings should not increase the number of units spawned, just increase the stats of the units more to compensate"). How much more is a placeholder. This replaces the milestone rule under Base and buildings; the full-price rule for milestone levels is dropped, so every level gets the same discounts (Evan, 2026-12-19: "Drop it", chosen over moving it to level 4). The enemy no longer takes milestone levels first, since there are none.
- Every building gets two upgrade paths after level 3 (Evan, 2026-12-18: "There should be 2 upgrade paths for each building after level 3"). The pick happens in battle: a building's 4th level makes you choose path A or B, and these replace the run's between-battle A and B upgrades (Evan, 2026-12-18: "Pick in battle", chosen over keeping them between battles for buildings taken to level 3). What each path does follows the draft in [Upgrade paths and new spawners](https://claude.ai/artifact/NfbMAxLA9sXtgMV9jbEDyp), which Evan approved as drafted on 2026-12-19 ("Fine"); its numbers are placeholders. After the pick, each later level also strengthens the path, on top of the health and damage gain (Evan, 2026-12-19: "Path grows too", chosen over stats only); how much it grows per level is a placeholder. The enemy picks the path that best fits its base, judged the way it already judges upgrades (Evan, 2026-12-19: "Best fit", chosen over random). The run's between-battle upgrades (Tempering Anvil stops, upgrade events and the upgrade picks on reward screens) now give a head start instead of A and B: the chosen building arrives one level higher in every battle for the rest of the run, as enemy buildings arrive upgraded (Evan, 2026-12-19: "Head start", chosen over removing them).
- The whole game moves into the 3D space, is ported to Godot, and gets Steam integration (Evan, 2026-12-18: "Move the whole game into the 3d space and port it to godot and add the steam integration"). Steam is wired to Valve's public test app until Evan has his own app ID (the Steamworks sign-up stays his step, after the port matches the demo).
- Battles that stall and then snap are fine and intended (Evan, 2026-12-19, after critic pass 11: "I don't want that, leave the snaps. Document that snaps are fine"). Overtime stays as it is (+10% damage to every unit per round from round 8). Tested and turned down: tower-only overtime (didn't change the stalls) and surviving units hitting the enemy tower at each round's end (ended the stalls). Future critic passes should not raise quiet middle rounds or one-round tower collapses as a problem.
- The first fight stays blind: the starting shop (was the starting draft) doesn't show floor 1's enemy. Instead, a loss reward always offers one building that beats the armour that beat you (Evan, 2026-12-19, after critic pass 11: "Keep it blind", chosen over showing floor 1's armour and damage types on the draft). The armour is worn by the units of the enemy building that dealt the most damage, the one the battle report names first (it was the armour most of the enemy's whole list wear, which could name a crowd that never hurt you: critic pass 12). The counter is a Bronze building whose damage type does the most against it; nothing does double against Heavy, so any type that isn't halved counts (build choices, not decisions).
- More forks on the map (Evan, 2026-12-19, after critic pass 11: "More forks", chosen over keeping the roads and putting two stops side by side on floors 3 and 7). On every path, of any two roads in a row at least one leaves a stop with a choice of two ways; the roads into the boss are the exception, since the boss is a single stop. Roads still never cross. In 1,000 test maps a path now has about 7.7 forks (was 1.7), no path is without one (was 23%), and a map has about 66 roads (was 48). How the roads are drawn is a demo choice.
- More of the grid is open from the start, so a big building can go down early (Evan, 2026-12-19, after critic pass 11 found 3x3 buildings first fit around round 8 to 11: "Have more of the grid open from the start", chosen over opening tiles faster). The demo opens the centre 5x5 (25 of 49 tiles) and still 3 tiles a round, so the board is full by round 9 (was round 15); both are placeholders. Every shape fits the opening board.
- Head starts stack on one building, but at most 2 levels in all, so a building arrives at level 3 at most (Evan, 2026-12-19: "Cap at 2 levels", chosen over one head start per building). Balance pass 2 had found that unlimited stacking on one building won 58% of bot runs against 31% when spread, and a level-9 Gargoyle had won a boss fight in round 1.

## Unit abilities (2026-12-19)
- Every unit has one ability that fits its theme, animated where possible (Evan, 2026-12-19: "I want each unit to have one ability. It can be simple like a short burst of speed or a bigger attack every 3 hits. Whatever the ability is, it should match the theme of the unit. It should also be animated if possible."). The unit's current rule becomes that one ability, made visible, and the quiet always-on rules (Reach and the like) are reworked into abilities, along with any upgrade paths that build on them (Evan, 2026-12-19: "Replace", chosen over adding a new ability on top of each unit's current rule). Abilities trigger on their own; there is no tapping in battle. What each unit's ability is waits on his review of the draft list.
- Each unit's ability follows the approved draft [Unit abilities (draft)](https://claude.ai/artifact/X4bPUdBVEkMZDp8P2eteLB) (Evan, 2026-12-19: "Build it"): 23 units keep their rule as their ability, with an effect on the lane; seven quiet rules are reworked into abilities that trigger, each with its own body move on the unit's model: Set spears (Pikeman; hitting flyers stays as a plain stat), Challenge (Winterguard Knight), Consecrate (Paladin), Howl (Frost Wolf), Bristle (Ironhide), Harpoon (Wyvern Rider) and Breach shot (Dawn Cannon). Five paths change with them: Bristling line replaces Brace, and Holy ground, Pack hunt, Barbed hide and Siege shells now work through the new abilities. All numbers are placeholders; Consecrate's damage cut is 30% and Holy ground's heal 10% (the draft's 40% and 15% ran about 8 points over the old Devotion in forced sim runs).
- Summoned units: Skeletons and Flung Goblins have no ability; the Bone Colossus and the Greater Demon get one each (Evan, 2026-12-19: "Big two get one", chosen over leaving all summons without one). Approved and built as drafted (Evan, 2026-12-19: "Build both"): Bone feast (when any unit dies near the Bone Colossus, it heals 5% of its health) and Brimstone stomp (every 6 seconds the Greater Demon sets up to 3 enemies around it burning for 3 seconds). The numbers are placeholders.
- Difficulty comes back by easing the ramp's edges, not by flattening it (Evan, 2026-12-19: "Ease the ramp", chosen over every enemy arriving at level 1): enemies still arrive upgraded on later floors, but the strongest enemy spawner starts levelling later, mid-run enemies stay at level 1 longer, and the boss's Last Stand and Swarm Lord rules hit softer. The aim is bot runs winning about 45 to 50% again. Numbers set in balance pass 3 (placeholders): mid enemies at level 1 to floor 10 (was 7), the strongest spawner levels from floor 14, the boss's own floor (was 10), enemy tower bonus 100 life and 0.5 damage per floor (was 150 and 1), early enemy dials 5 / 50% and late 2 / 20% (were 3 / 35% and 1 / 15%), mid-run boss pool 4, dials 3 / 30% and no extra floors (was 8, 1 / 5%, +2), Last Stand 1.8x below 40% (was 2x below 50%), Swarm Lord's extra units at 45% health (was 60%). Measured with the smart bot (1,000 runs, after the stat-bonus partners): whole runs won 47.5% (was 19.9%); battles won early 76%, mid 90%, late 81%, elite 76%, mid-run boss 77%, boss 70% when reached; a head-start-stacking bot 57.9%. For the bot the first floors stay a little harder than the middle ones whatever the early enemy's dials.
- Three readability additions (Evan, 2026-12-19, after critic pass 11: "Add all three", chosen over only the overtime marker): overtime shows over the battlefield with its current bonus; starting shop (was the draft) and reward cards show each building's gold cost in battle; the starting shop's faction and element counts show the 2, 4 and 6 marks where a bonus switches on. Look and wording are demo choices.
- Battle pacing is fine as it is (Evan, 2026-12-19, after critic pass 11 scored run shape and pacing 4/10: "I don't mind the pacing currently, what about run shape?"). No round limit and no shorter rounds; long battles and quiet rounds are not a problem for critic passes to raise. Run shape (the climb across floors and the build-up to the boss) is still open.
- Run shape gets two acts and a camp (Evan, 2026-12-19, after critic pass 11: "Both", to a mid-run boss on floor 6 and a camp before the final boss). A mid-run boss stands alone on floor 6, so every path meets it; it has its own boss rule, and beating it pays a bigger prize, a relic plus a Gold building. The last stop before the final boss is a camp where you choose one: get a life back, take a head start, or shop. How the prize is picked, the mid-boss's strength and the camp's exact offers are demo choices (placeholders). Since the rest site before it (2026-12-21) the mid-run boss is on floor 7.
- The whole game should have Warcraft 3 vibes (Evan, 2026-12-19: "I want this game to have warcraft 3 vibes"): units, abilities, buildings, themes and interface lean that way, as original work, never Blizzard's own characters, names or art.
- Fallen Bastion's lance charge hits for 1.5x instead of 3x (Evan, 2026-12-19, after balance pass 3: "Softer charge", chosen over cutting its health to 170). Measured: forced into every run it wins 54% (was 59%; other Bronze about 48%), whole runs barely change. 1.5 is a placeholder.
- Dawn Cannon gets both changes (Evan, 2026-12-19, after balance pass 3: "Both"): cost 75 to 95 gold, shells 55 to 45 damage, fired every 4.5 seconds instead of 3.5. Measured: as the carry with every head start it wins 66% of runs (was 88%; other Silver buildings about 69%), and whole runs win 45%. All three numbers are placeholders.
- Moonwell costs 160 gold instead of 100 (Evan, 2026-12-19, after balance pass 3: "160 gold", chosen over 130). Measured: runs that bring it win 53% (was 71%; other auras about 53%); whole runs drop about 5 points. 160 is a placeholder.
- Imp Warren's Shade Imps drop to 100 health (was 130) and 14 damage (was 17) (Evan, 2026-12-19, after balance pass 3: "Weaker imps", chosen over 2 imps instead of 3). Measured: as the carry with every head start it wins 53% (was 77%; other Bronze about 48%); whole runs drop about 5 points. Placeholders.
- Stormbow Lodge's Stormbows drop to 9 damage (was 10) and 36 health (was 45) (Evan, 2026-12-19, after balance pass 3: "Lighter pair"; he first picked both of 8 damage and 36 health, then chose this lighter pair once the earlier changes had already brought it to 71%). Measured on main after the Fallen Bastion, Dawn Cannon, Moonwell and Imp Warren changes: as the carry with every head start it wins 64% (was 71%; 8 damage and 36 health would give 56%); whole runs barely move. Placeholders.
- Late enemies and the boss start at level 1 (were level 2) (Evan, 2026-12-19: "Level 1 start", chosen over a fourth life plus late enemies at level 1). After the Fallen Bastion, Dawn Cannon, Moonwell, Imp Warren and Stormbow Lodge changes, bot runs had fallen to 33%; weaker enemy towers or sloppier enemy dials did not move them. This partly undoes "Ease the ramp": late enemies no longer arrive upgraded, but the strongest spawner still levels from the boss's floor. Measured with the smart bot (500 runs): whole runs 49% (was 33%); battles won 79%, mid-run boss 74%, elite 76%, boss 79% when reached (was 62%).
- Lightning Rod costs 55 gold (was 40) and its arc deals 25% damage (was 40%) (Evan, 2026-12-19: "25% arc", chosen over a 30% arc, knowing whole runs dip under the 45 to 50% aim). Its Overcharge path's arcs deal the same 25% (they had matched the old 40%). Measured on main after the level 1 start (300 runs with it forced into the loadout): runs won 57% (was 72%; other auras 43 to 55%; 55 gold alone 69%); whole runs 42% (was 49%). Placeholders.
- Frostfang Kennels' Frost Wolves drop to 140 health (was 170) (Evan, 2026-12-19: "140 health", chosen over 14 damage). Measured after the Lightning Rod change (300 runs, as the carry with every head start): it wins 58% (was 77%; Bronze median about 52%); whole runs 41% (was 42%). Placeholders.
- Two buildings no longer share their unit's name (Evan, 2026-12-22: "bonehurler is the name of the building that makes bonehurlers?"): the building Bonehurler is now the Boneyard and the building Dawn Cannon is now the Dawnfire Battery (names picked by Claude). The units keep their names, and older notes on this page that name the buildings mean these two.
- Upgrade prices climb twice as fast (Evan, 2026-12-22, after critic pass 12: "Yes, twice as fast"): each level costs 80% of the building's price more than the one before (was 40%), so a 50-gold building's levels 2 to 5 cost 30, 70, 110 and 150 (were 30, 50, 70 and 90). Both sides pay it. Measured with every new rule in: one building does at least half the damage in 53% of battles (was 86%), bases hold about 5 buildings (was 4), and whole runs win 53% (was 47%).
- Balance pass 4 (2026-12-22; Evan, going to sleep: "just merge everything and I'll review it when I get up", and "When everything is done, do a balance pass"). Claude's picks, for his review; all placeholders. Up: Nightblade Den, Barrow of Wights, Cinder Crypt, Grunt Warrens, Frostwing Aerie, Winterguard Keep. Down: Runecaster's Vault, Wraithspire, Stormbow Lodge (damage 9 to 7, after his "Lighter pair"). The last battle before the boss and both boss rules are a little harder, which takes back a small part of "Ease the ramp". Automata enemies place each building once like every other enemy. Whole runs win 47.8% (1,000 runs; the aim is 45 to 50%). Every number, before and after, is in `docs/balance-pass-4.md`.
- Lighter early enemies and tougher late ones (Evan, 2026-12-22, after critic pass 13: "Yes, change it"). Enemies on the first floors bring 3 buildings (was 4). The enemy's strongest spawner starts levelling one floor sooner (`peakFrom` 12, was 13), still 1 level every 2 floors, so it is one level up in the last two battle floors and two levels up with the boss (was one). To land on the 45 to 50% aim, both boss rules went back to the "Ease the ramp" numbers that balance pass 4 had raised: Last Stand 1.8x (was 1.9x), Swarm Lord's extra units 45% health (was 50%). Everything still starts at level 1 otherwise. Measured on the same 600 seeds: first battle won 68% (was 52%), first three 68, 75 and 78% (were 52, 63 and 72%), ninth 86% (was 88%), the last boss 67% (was 72%), lost runs over by floor 4 11% (was 25%), whole runs 49.7% (was 49.0%). The Godot bot agrees: 49.7% of 600 runs, the last boss 66%. Tried and left out: starting the levels even earlier with a slower climb (46 to 48% of runs, late battles only 2 points harder). The numbers are placeholders. Later the same day the stronger bonuses at 4 (next line) took over the late half: levels start at `peakFrom` 13 again and the boss rules are back at 1.9x and 50%.
- The bonus at 4 is stronger, not only army-wide (Evan, 2026-12-22, after critic pass 13: "Yes, make it stronger"). Both sides get it. At 2 / at 4: Discipline 20 / 35% less damage taken, Swiftness 25 / 45% faster, Master Craft 30 / 45% cheaper upgrades, Warband 1 extra unit / also 20% more health and damage, Reanimation 30 / 55% chance, Terror 20 / 35% less damage dealt, Open Range 3% up to 24% / 6% up to 48%, Assembly Line 8 / 16%, Wildfire 30 / 55%, Chill 30 / 50%, Chain Lightning 25 / 45%, Stoneskin 25 / 45%, Evasion 20 / 35%, Divine Shield 1.5 / 3 seconds unhurt. Late enemies often have four of a tag, so they got tougher by themselves; to stay in the 45 to 50% aim, their strongest spawner levels from floor 13 again (was 12 for a few hours) and the boss rules went back to 1.9x and 50%. Measured on the same 400 seeds, before and after: a bot that leans towards one faction or element won 42.8% of runs against 47.0% for one that ignores them, and now 44.8% against 45.8%. Battles with a bonus at 4 are won 86% of the time against 77% with 2 at the same point in a run (were 82 and 79%). The ordinary bot wins 47.0% of 600 runs (was 49.7%; the Godot bot 47.8%), 68% of first battles (68%), 63% against the mid-run boss (69%), 61% of elites (67%) and 67% against the last boss (67%). Going all in on tags, whatever the building, still loses: 36% of runs. Also tried: softer numbers at 4, and a 3-building mid-run boss instead of the softer late levels (40.5% of runs). The numbers are placeholders.
- Second-half enemies are tougher (Evan, 2026-12-22, after critic pass 15: "Yes, make them tougher"): from the first floor after the mid-run boss, the strongest spawner of every enemy arrives at level 2 (`peakFrom` 6, was 13, so only the last battle before the boss had it). It stays at one extra level to the end of the run (`peakEvery` 9, was 2), so the last boss is as strong as before, and losing to it still ends the run. This takes back more of "Ease the ramp"; he was told so when he was asked. Measured with the smart bot, Echoes hidden: 45.5% of 600 whole runs won (was 47.8% of 600; the aim is 45 to 50%), battles between the mid-run boss and the last boss 77% (was 82%), the last boss 71%.

## Screens and wording (2026-12-22, the UI pass)
Evan went through the Godot version screen by screen. His rule for all of it: "try to reduce the amount of redundant or unnecessary text being shown to players when updating text in the game".
- Splash: key art of the two armies under their towers behind a new logo; the line "Pull. Hold. Break their tower." is gone; tips change slowly and their box never changes height; the button says "Enter the battlefield" (his notes: "press any button looks like a button, so change its text to something else that is more relevant"; the words are Claude's).
- Main menu: the same logo, no tagline, "Online Co-op", and every button fits at any window and text size.
- Top bar in a run: no "Crowns" word, no floor text, no settings cog (Settings is in the Menu). Relics show as icons in the top left under the bar, with their name and effect on hover, focus or tap, and nothing while there are none.
- The buildings you own are your **deck** (was "pool"). Code names keep `pool`.
- Reward and market cards show what a building brings your faction and element counts to, like "Shadow 3 → 4" (Evan, 2026-12-22, after critic pass 14: "Yes, show the count"). How it looks, and leaving the rarity badge off those tiles to make room, are Claude's choices; see `docs/cards.md`.
- Relic cards for a faction or element, and the screens where you change a building's faction or element (The Turncoat's Oath and the Banner of Many Colours), show the same count (Evan, 2026-12-22, after critic pass 15: "Yes, show it there too"). That the tag a building gives up shows its fall, like "4 → 3", once you choose another is Claude's choice.
- Building details: a filled red heart, a plain sword, an archery target and a gust of wind for the four stats; no icons for spawners or unit types; the unit's name before its ability; the unit itself in 3D, attacking; the footprint drawn instead of "2x2"; the two upgrade paths side by side with "or" between them.
- Rerolling, buying or taking refreshes the screen in place; it never goes dark.
- Buildings that shared their unit's name are renamed: Boneyard (makes Bonehurlers) and Dawnfire Battery (makes the Dawn Cannon).

## Sound effects (2026-12-22)
Evan: "Consider what each sound effect is trying to represent", study similar recordings, "then reproduce the audio yourself so we can use it without copyright issues". No sound-generating AI ("No, just yours"). All of them are made by `tools/sound`.
- He chose each one by ear on a listening page. 41 new sounds are in the game, among them Claws for bites, Hiss for bows, Zap for tower shots, Three floors for a falling tower, Jolt for storm, Lance for charges and Bronze for a win (names are Claude's). He leans to short, dry sounds with one hard front, and turned down voices, choirs and creaks.
- What a unit holds decides its sound, not what kind of unit it is. Falling fighters and struck towers are heard now.
- Three are being made again: the howl (silent until he picks), losing and not allowed (both keep the old sound).

## Wireframes
Four game-style screen mockups (build phase, combat phase, reward draft, run map): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- Screens must read as a game, not a website: the battlefield fills the screen and the HUD floats over it.
- Mockup look: dark fantasy HUD (dark stone and metal panels, gold accents, moody battlefield). The game's art style has since been decided as hand-painted (see Steam version: art).
