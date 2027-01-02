# The game's numbers

Every number, building, card text, relic and name is in `godot/data/game_data.json`. Edit it by hand. This page says what each number means and which ones Evan decided; a number not marked as his is a placeholder. `docs/design-decisions.md` has the whole list of decisions.

After a change to a number:

1. `godot --headless --path . -s godot/bots/make_echoes.gd`: training Echoes again (it takes minutes, on 4 cores). Echoes are hidden for now (`ON` in `godot/steam/echo_store.gd`), but their tests still run and fail without this. It is needed after a change to any number in `CFG`, `TYPE_TABLE`, `ELEMENT_RING`, `SUMMONS`, the three lists of buildings or `RUN`, because an Echo is made by playing its whole run again. A change to words alone, `COOP_CFG`, `RUN.ENDLESS` or `RUN.BOONS` doesn't need it (`fingerprint` in `godot/sim/game_data.gd`).
2. `godot --headless --path . -s godot/bots/make_roster.gd`: `docs/building-roster.md`.
3. `godot --headless --path . -s godot/tests/all.gd`: every test. The card test fails when a card's text no longer says the rules' number.

To see what a change does to win rates, without changing the file: `godot --headless --path . -s godot/bots/sims.gd -- runs=400 'patch={"h_fire": {"cost": 60}}'`.

## A building (`BUILDINGS`)

| Field | What it is |
|---|---|
| `id` | Never changes, even when the name does: saves, Echoes and models use it. |
| `bounty` | What the other side earns for one of its units at level 1 with an average roll, an even number of gold (`Sim.bountyOf` adds `CFG.bountyStep` of it for each level, and more or less for the roll). Every building that sends units has its own; the tests want one. The rule behind the numbers is under Bounties in `docs/design-decisions.md`. A new building starts at 9% of its price, split over its units. |
| `role` | What its unit is for, one of `ROLES` in `godot/ui/core/card_text.gd`: a word on its card, no rule of its own. `docs/roles.md` has the numbers a role stands for; `godot/tests/roles_test.gd` checks them. An aura has none. |
| `faction`, `element`, `rarity`, `cost` | Two of a faction or element turn its bonus on (`BONUS_INFO`); rarity sets how often it is offered and its price in markets. |
| `kind` | `spawner` (has a `unit`) or `aura` (has an `aura`, which works on the spawners it touches: `traits` it lends their units, `dmgMult` and `hpMult`, and rules of their own such as `pride`, `retrigger` and `champion`). |
| `shape` | The tiles it covers, one text for each row, back row first, `#` for a tile. |
| `unit` | `n` units each round, `hp` health, `dmg` damage every `ivl` seconds, `rng` range in metres, `spd` a flyer's speed in metres a second (everybody on foot walks at `walk`), `kind` (melee, ranged, caster, siege, flying), `dt` damage type, `at` armor, `rad` body size when it is a big one, `traits` its ability. |
| `card` | The ability's name and the one line on the card. |
| `text` | The ability in full, on the detail sheet. |
| `paths` | The two upgrade paths, `A` and `B`. `v` is the path's number; `grow` says whether each level after the pick adds to it, `growTo` until which level; `fit` is what the enemy AI likes it against (`base` always, the rest by what it has seen). |

`HERO_BUILDINGS` (one a faction, `hero`: `docs/heroes.md`) have `abilities` in place of `paths`: five of them, each with a `name`, a `text` and the traits it `gives` from that level on.

`COMMANDER_BUILDINGS` (one for each commander, named in `commander`) and `UNIQUE_BUILDINGS` (rare finds that change a rule: `unique`, rarity `Unique`, no stat roll) have the same fields, and are never an enemy's. `look`, on a building or its unit, is the building whose model it borrows in the art sets where it has none of its own. `like`, on the Mustering Field's unit: as how many units it counts for its levels and bounty, since `n` grows with the base.

`SUMMONS` are the units that no building spawns: those that rise in battle, the Headsman and the last boss. `TYPE_TABLE` is damage type against armor (Siege has no bonus against Heavy: Evan, sixth playtest). `FACTIONS` and `ELEMENTS` are the lists of both, in the order they show. `BONUS_INFO` holds each bonus's name and texts for 2, 4 and 6 buildings; the numbers in them are typed by hand, so change them with the ones in `CFG`.

## Battles (`CFG`)

| Numbers | What they do |
|---|---|
| `walk` | How fast everybody on foot walks, in metres a second (Evan: "make them all the same movement speed"). |
| `tankAhead`, `tankHp` | Tanks come onto the lane this many metres ahead of the others (Evan: "spawn the tanks in front"): the role Tank, and everybody else who fights up close with `tankHp` health or more at level 1 (`Sim.tanky`). |
| `laneLen`, `laneHalf` | The lane's length, and half its width. A longer lane needs longer rounds (`roundTime`), or standoffs grow: `docs/run-layer.md`. |
| `roundTime`, `dt` | A round's seconds, and the length of one step of the battle. An empty lane ends the round sooner (`EMPTY_PAUSE` in `sim.gd`). |
| `priceStep` | Prices come out in steps of this many gold. Gold is ten times finer than prices need, so that bounties can be tuned (Evan, 2026-12-26: "I suggest we multiply all gold values by 10 so that we can have more fine control over how much bounty a unit gives"). Gold in older documents and notes is ten times smaller. |
| `startGold`, `baseIncome`, `incomeGrowth` | Gold at the start, the first round's income, and how much it grows each round. |
| `bountyStep` | How much more of its bounty a unit pays for each level above the first. |
| `towerKill` | The share of its bounty a unit pays when the tower kills it (Evan, 2026-12-26: "Tower kills should be worth 50% gold"). |
| `gateMarks`, `gateGold` | The shares of a tower's health that pay the other team the first time it falls to them (Evan: "maybe 25% intervals"), and the gold for each (a placeholder). |
| `lonelyMax` | The White Stag: the most its empty places can add. |
| `graveDeep` | Paupers' Grave, Deep grave: for how many fallen units it spawns 1 more. |
| `lanternHp` | Widow's Lantern: the health a unit comes back with. |
| `beggarEvery`, `beggarN`, `beggarCost` | The Beggar King's Hall: how often Bronze buildings spawn more units, how many, and what Silver and Gold ones cost to build and upgrade against the usual. |
| `mineIncome`, `mineIncomeStep`, `mineBaseCost`, `mineStepCost`, `mineMax` | The gold mine: the first level's income, how much more each later level brings than the one before (150, 200, 250 and so on), the first upgrade's price, what each later one costs more, the top level. |
| `foeMineStepCost` | The same last step for the enemy's mine, so that changing your prices doesn't change its. Every level of its mine brings `mineIncome`: it gets no extra gold. |
| `towerHp`, `towerDmg`, `towerIvl`, `towerRng` | The tower's life, damage, seconds between shots and range. |
| `gunStagger`, `gunWobble` | Co-op, where the tower shoots once for every player: how long a player's first shot may wait after a rest, and how much each later one may come early or late, as shares of `towerIvl`. |
| `rangeGap` | The tower outranges every unit (Evan, first playtest): whatever raises a unit's range, it stops this far short of the tower's. |
| `shotTime` | Seconds a shot is in the air, by the kind of unit that shoots (or the tower). It does nothing until it strikes (Evan, 2026-12-23). The game draws shots with the same numbers. |
| `towerUpCost`, `towerUpStep`, `towerUpHp`, `towerUpDmg`, `towerUpDecay`, `towerMax` | Tower upgrades: price, what each one adds to it, the first one's life (added to what it has left and to the most it can have) and damage, how much of that the next one still gives, the top level. |
| `towerElementAt` | The tower level that takes an element (Evan, 2026-12-23: the first; it was 5). |
| `towerFactionAt` | The tower level that takes a faction (Evan, 2026-12-24). |
| `towerShield`, `towerShieldCap` | An Earth tower's shot gives your unit nearest the target a shield worth this share of the shot, up to this share of the unit's health. |
| `towerBlind`, `towerBlindTime` | A Shadow tower's shot: the target misses this share of its attacks, for how many seconds. |
| `towerMend` | A Light tower's shot heals your most hurt unit in the tower's range by this share of the shot. Fire, Frost and Storm shots do a weaker version of their bonus (`towerSplash`, `chillSlow`, `chillTime`, `towerArc`, `chainPct`). |
| `towerSplash`, `towerArc` | A Fire tower's splash, as a share of the shot; a Storm tower's chance to arc. |
| `structSiege`, `structOther` | Damage to towers from Siege, and from everything else. |
| `elementEdge`, `aetherDmg`, `aiElements` | How much more damage a unit deals to the element it beats, and less to the one that beats it (Evan: "plus or minus 20 percent"); Aether's damage against each of the six (Evan: +10%); how much the enemy AI cares about elements beside armor when it picks a building (1 is as much as it matters, 0 not at all). |
| `gridW`, `gridH`, `base` | The base: the board's size, and which tiles of it are open, a text for each row, back row first (`0` open, `.` not). In a run this is the enemy's; yours is smaller and grows with land (`RUN.LAND`, below). A commander has their own `base`, below. The border's models (`tools/blender/ink/base_ink.py`) and the gold mine's place are made for this size. |
| `RUN.LAND` | Your base at the start of a run without a commander, and what land costs: `gold` for the first piece of a battle and `goldStep` more for each after it, `crowns` and `crownStep` the same at markets, `choices` the pieces a market shows, `stakes` the free ones of Surveyor's Stakes. |
| `gridStart`, `unlockPerRound` | Only without `base`: the open square in the middle, and the tiles that open each round. `unlockPerRound` is 0 and stays 0 while no base grows. |
| `upBase`, `upStep`, `upgradeStat` | A level's price as a share of the building's, what each level adds to that (Evan: "Climb slower"), and the health and damage a level gives. |
| `levelUnitWorth` | Levels add no units (Evan, 2026-12-18), so each one also makes its units this share stronger, on top of `upgradeStat`: at level 2 health and damage are ×1.63, at 3 ×2.4, at 4 ×3.33, at 5 ×4.4, at 6 ×5.63 (×1.87, 3, 4.4, 6.1 and 8 until battles were made longer on 2026-12-28). The same for every building since 2026-12-28; before, a building that spawns three units shared one unit's worth between them, and gained much less from an upgrade than one with a single unit. |
| `milestoneEvery`, `loadout` | Not used any more. |
| `sellLater` | The share of gold back for a building placed in an earlier round. |
| `...4` | A number ending in 4 (`discipline4` beside `discipline`) takes over when four different buildings of the tag are placed (Evan, 2026-12-22: "Yes, make it stronger"; about a third stronger again since 2026-12-24: "Yes, do both"; the sizes are placeholders). |
| `discipline`, `discipline4`, `veteran` | Humans: damage taken; what survivors gain each round. |
| `starStep`, `starMax` | Aether's own bonus, Starlight: how much health and damage units gain with every round of the battle, and the most of it; with three Aether buildings both are doubled. |
| `swiftness`, `swiftness4`, `doubleEvery` | Elves: how fast Elf units attack with two; how fast all units attack with four; with six, every how many attacks one hits twice. |
| `masterCraft`, `masterCraft4`, `masterworkTo` | Dwarves: what upgrades cost; with six, the level up to which each round's first one is free. |
| `warband`, `warband4`, `warDrumsEvery`, `warDrumsN` | Orcs: how much more health and damage units have with two and with four different Orc buildings; with six, every how many rounds each building spawns more units, and how many. |
| `reanimChance`, `reanimChance4`, `skeletonPct`, `colossusDeaths` | Undead: the chance to rise as a skeleton; also for the Bone Chill Obelisk, the share of the fallen unit's health and damage that skeleton has (never less than a plain Skeleton's); deaths for a Bone Colossus. |
| `terror`, `terror4`, `terrorRange`, `hellgateEvery` | Demons: damage enemies near them deal, and how near; every how many rounds a Greater Demon comes. |
| `openStep`, `openCap`, `openStep4`, `openCap4`, `stampedeEvery`, `stampedeTime`, `stampedeMult` | Beastkin: damage for each empty tile next to the spawner, and the most it gives; Stampede's rounds, seconds and speed. |
| `assembly`, `assembly4`, `assemblyMost`, `overclockEvery`, `enemyTwins` | Automata: health and damage for each copy in the base; how many copies of one building count toward their bonus; with six, every how many rounds the best building spawns twice; an Automata enemy brings a second copy of this many of its cheapest Automata spawners. |
| `wrath`, `wrath4`, `dragonK` | Dragonkin: the most damage lost health adds, at 2 and at 4; what a Dragon's health and damage are multiplied by (6). |
| `depth`, `depth4`, `depthMax`, `depthMax4`, `abyss`, `whirl`, `whirlR` | Tidefolk, Crushing Depths: how much more damage each hit makes its target take for good, at 2 and at 4; the most it can come to, at 2 and at 4; how many seconds the Abyss (6) stuns whoever reaches that, once each; how often a hit counts with The Whirlpool, and how near its path Flood looks for two more. |
| `furyTime`, `kindleR`, `kindleDps`, `searDps`, `boilR`, `scaldDps` | Dragonkin's and Tidefolk's units: seconds Pack fury and Moonrise last; how far Kindle and Molten breath reach, and what each burns for a second, as a share of the hit; how far Scald reaches, and what Burning steam burns. |
| `hoardGold`, `broodMax`, `hatchEvery`, `breakR` | how many times its share a Coinwyrm's Hoard adds at most; how many other Dragonkin buildings the Golden Egg counts, and every how many rounds its Dragon comes after the first; how far from the target Oren's tower finds two more. |
| `wildfirePct`, `wildfirePct4`, `wildfireR`, `conflagPct` | Fire: the splash's share of the damage, and its reach; with six, the explosion's damage as a share of the fallen enemy's health. |
| `frostSlow`, `frostSlow4`, `frostTime`, `shatterStacks`, `shatterTime` | Frost: speed left, for how long; chills to freeze, and the freeze's seconds. |
| `chillSlow`, `chillTime` | The same for every other slow: Rimefiends, Frost towers and paths. |
| `chainChance`, `chainChance4`, `chainPct`, `thunderEvery`, `thunderDmg`, `thunderPct` | Storm: the chance to arc and the arc's damage; Thunderhead's seconds and damage, and the share of the target's full health it adds. |
| `stoneskin`, `stoneskin4` | Earth: the shield's share of health. |
| `evasion`, `evasion4`, `ambushDmg` | Shadow: the chance to dodge; with six, how many times the damage the next attack deals. |
| `divineTime`, `divineTime4`, `radiant` | Light: seconds safe after the killing blow; what Radiant Burst heals and hurts. |
| `splashCap` | A splash hits at most this many, the main target included (Evan, fourth playtest: 3). |
| `meetGap` | The front lines count as met when they are this close. |
| `sight` | How far up and down the lane a unit looks for an enemy to go for, unless it strikes further. It sees across the whole width. |
| `sideStep` | Whom a unit goes for: a metre across the lane counts for this share of one along it, so an enemy level with it at the side comes before one further on. |
| `flyBack` | A flyer that is after an enemy when new units leave its base lets go of it once they are this many metres away. |
| `foeTime` | How many seconds a unit remembers who shot it from range. That long it goes for the shooter, however far off, when nothing in its reach can hurt it. |
| `supportDmg`, `supportStep`, `supportCap` | What an aura adds to the damage of the spawners it touches, what each level adds, and the most all auras together give (Evan, fifth playtest: supports multiply the carry). |
| `overtimeFrom`, `overtimePush` | Overtime: from this round on, every unit deals this much more damage each round (Evan, ninth playtest: "Earlier and smaller", round 8 and 10%). |
| `lastRound` | The last round of a battle (Evan, 2026-12-24). If both towers still stand after it, the one with the larger share of its health left wins, and a tie goes to the player. The share is the one its bar shows (`Sim.towerShare`). |
| `latticeReach`, `lone`, `pennantStep` | The rule relics: Lattice Compass's reach (Evan: 2), Brotherhood Banner's health and damage for units from buildings with a copy, Mixed Ranks Pennant's damage for each unit type. |
| `hermit`, `drill`, `mason`, `masonMin`, `satchel`, `bothLevel` | The newer rule relics (2026-12-25), what they do to a base's units: Hermit's Lantern's health and damage; Drillmaster's Whistle's attack speed; Mason's Level's damage, and from how many tiles a building counts as large; the share of their health Surgeon's Satchel heals; the level at which Master's Blueprint gives the other upgrade path. |
| `scales`, `motley`, `motleyPer`, `gem`, `gemRank`, `nest`, `nestPer`, `acorn`, `acornMax`, `eggN`, `eggMin`, `eggEvery` | The rule relics of 2026-12-26: Balanced Scales' damage while your tower has less health; Patchwork Cloak's health, and for how many active bonuses each time; Rough Diamond's, and the best roll colour it still counts (2: Average); Magpie's Nest's damage, and for how many relics each time; Deeproot Acorn's for each round a building stays, and its most; Broodmother's Egg's extra units, how many a building must spawn by itself to get them, and every how many rounds it does. |
| `hammerFrom`, `hammerCost`, `twinCost` | Gold: from which level Old Smith's Hammer makes upgrades cheaper, and the share of the price left; the share of its price a copy costs with the Twin Seal. |
| `vulture`, `vultureAt` | Vulture's Eye's damage, and below which share of its health an enemy takes it. |
| `keystone`, `hornAt`, `hornHp` | Keystone's health and damage for each tower level; the share of tower health Last Horn blows at, and of their health its units come with. |
| `swarmN`, `swarmHp`, `lastStandAt`, `lastStandDmg` | The boss rules: how many times the units Swarm Lord's buildings spawn, and the share of health and damage they keep, Last Stand's share of tower life and its damage. Both eased by Evan's "Ease the ramp" (2026-12-19), then partly put back by balance pass 4. |
| `gateAt` | The last boss's second phase begins when his tower is down to this share of its life. What is left is then the Ashen Warlord's own life; the rest of him is in `SUMMONS.warlord` (its `hp` is not used). |
| `pathLevel`, `pathGrow`, `pathR` | The level an upgrade path is picked at, what each level after it adds to the path's number, and how near "nearby" is for path effects. |
| `heroMore`, `heroHeal`, `heroGrow`, `heroXp`, `heroXpStep`, `heroXpLeast`, `heroXpR` | Hero buildings: how much more health and damage a hero has for each extra unit anything else would add; the share of his missing health he gets back as a new round begins; how much of what a level adds to other units it adds to him (every level brings an ability too); the experience he needs for level 2, and how much more each level after it takes than the last; what an enemy without a bounty is worth to him (any other: its bounty); how near to him an enemy has to die. |
| `abNear` | How near an enemy must be before Consecrate, Howl and Bristle fire. |
| `devotionR`, `consEvery`, `consTime` | Consecrate's reach, wait and length. |
| `packR`, `howlEvery`, `howlTime` | Howl's reach, wait and length. |
| `bristleEvery`, `bristleTime` | Bristle's wait and length. |
| `challengeEvery`, `challengeTime`, `challengeR` | Challenge's wait and length, and the reach it adds to the Knight's. |
| `quakeR`, `spearsKnock` | Quake's reach, how far Set spears knocks back. |
| `snareNear`, `snareR`, `snareHold`, `snareGap`, `snareMax`, `snareWideR` | Snare: how near an enemy must be before an Imp lays it, how near one must step to spring it, the seconds it holds, how far apart a team's snares lie, how many each player has at most, and Wide snares' reach. A snare's damage is the Imp's damage times its `snare` trait. |
| `zoneDps`, `zoneR` | Burning and poisoned ground: damage a second as a share of the unit's, and its reach. |
| `harpoonEvery`, `breachEvery` | Every how many javelins at a flyer, and shells at the tower, is a special one. |
| `feastR`, `stompR`, `stompEvery` | The Bone Colossus's feast and the Greater Demon's stomp: reach, and the stomp's wait. |
| `trailGap`, `trailR`, `trailTime`, `trailDps` | Ember trail: metres between patches, their reach, seconds and damage a second. |
| `hookR`, `hookMin`, `hookAir`, `hookTime`, `hookHold` | Chain hook: how far the Fallen Lancer throws it and how near is too near, seconds until it bites, seconds to drag its catch in, and how long he goes for that one whoever is nearer. |
| `sneakR` | Shadowstep: how far off, in metres, the back line enemy may stand that a Nightblade teleports behind once the lines meet. |
| `blinkHide`, `blinkHold` | Shadowstep: seconds nobody can aim at a unit after it, and how long it keeps to the enemy it came out behind. How often is the unit's `blink` trait, in seconds. |
| `digNear`, `digTime`, `digPast` | Tunnel: how near the enemy front it digs in, seconds underground, how far behind it comes up. |
| `mobCap`, `lockStep`, `lockMax` | Mob counts at most this many other crows; Lock on's damage for each shot in a row, and the most shots that count. |
| `trampleSmall`, `trampleSpd`, `trampleSlow` | Trample: the share of the Rimehorn's health below which an enemy is small, its speed meanwhile, seconds slowed. |
| `rubbleR`, `rubbleTime` | Reassemble: how close two Cobblekin must fall, and how long the first one's rubble waits. |
| `relayR` | Relay: how near the other drones must be. |
| `meltAt`, `meltDmg`, `meltBurn` | Meltdown: the share of health it starts below, its damage, the health it burns each second. |

`ELEMENT_RING` is who beats whom: each element beats the next in the list, and the last beats the first. Swapping two in that one line changes the rule, the AI and every tooltip.

`COOP_CFG`, what a team changes in a battle:

| Numbers | What they do |
|---|---|
| `laneWiden` | Each extra player widens the lane by this share of its solo width. |
| `laneLengthen` | How much longer the lane is, as a share of its solo length, for 1, 2, 3 and 4 players. |
| `towerGrow` | For each extra player the team's tower begins with this many more plain towers' life (`towerHp`). Evan: "multiplied by the number of players", so 1. |
| `foeTowerGrow` | The same for the enemy's one tower. Evan: "In coop the enemy tower needs to scale per player", so 1. |
| `foeTowerShots` | For each extra player the enemy's tower shoots this many times as often more, each shot a whole one. Evan: "Add the shots", so 1: once for every player, like the team's. |
| `foeStats` | How much more health and damage the enemy's units have, as a share, for 1, 2, 3 and 4 players, up to and with the mid-run boss. |
| `foeLate` | The same in every fight after him (elites too) but the last boss's. The same as `foeStats` for now. |
| `foeSurge` | After the mid-run boss, the last boss's fight included, each enemy building spawns one unit more every so many rounds, for 1, 2, 3 and 4 players; 0: never. |
| `bossStats` | The same as `foeStats` at the last boss, instead of it: below 0, less than alone. |
| `chasmHalf` | Half the width of the chasm between two players' strips on a Sundered Field, in metres. |
| `sunderFoe` | How much stronger still the enemy's units are there, as a share on top of `foeStats` or `foeLate`. |

## Runs (`RUN.RUN_CFG`)

| Numbers | What they do |
|---|---|
| `lives`, `offerSize` | Lives in a run (3) and buildings in a battle reward (5), both Evan's. |
| `branching`, `pathFights` | `branching` false: the run is a single path (Evan, 2026-12-27: "Instead of a branching map, let's try a single path"); true: the branching map. `pathFights`: the fewest and the most battles in each act of the path, bosses left out; `pathTypes` in `make_map.gd` puts the stops in order. |
| `floorPlan` | What each floor of the branching map holds, bottom to top: battles, `other` stops (market, event, Forge), `mixed` (a battle or one of those), `supply` (Forges and markets, right below a boss), the mid-run boss and the boss. The single path is as long and has its bosses in the same places. |
| `widthMin`, `widthMax`, `mixedBattleChance`, `otherWeights` | Stops on a floor, the chance of a battle on a mixed floor, how often each other stop comes up (`shop`, `event`, `upgrade`: the Forge). |
| `eliteFrom`, `eliteChance` | The first floor with elites, and on the branching map the chance of one. The single path has one in each act. |
| `stages` | Normal enemies by floor, each line up to its `toFloor` (from 0, the stops right below a boss left out): buildings in their pool (`poolSize`), how many rounds late the AI reacts (`ai.delay`), how often it errs (`ai.mistake`), and the level its buildings arrive at (`startLevel`; Evan, 2026-12-19: "Level 1 start"). `units`: how much more health and damage its units have, as a share, summoned ones too (Evan, 2026-12-24: "The run was too easy"); alone it adds to `soloFoe`, in co-op to `foeStats`. |
| `soloFoe` | How much more health and damage still the enemy's units have when you play alone, as a share, in every fight but the last boss's and the Glass Duel. It sets how hard solo is without touching co-op, as `COOP_CFG.foeStats` does for each team size. |
| `elite`, `midboss`, `boss` | The same for the big fights; `extraSteps` adds floors' worth of tower strength, `maxElements` keeps their elements few, `early` holds what differs for elites before the mid-run boss, `goldChoices` and `crowns` are the mid-run boss's prize (how many Gold buildings you pick from, and the crowns beside `winCrowns`), `modifier` the battle twist he always has (`riven`, the Split Lane). `peakOpens`: the mid-run boss, and elites after him, set out their strongest spawner first (Evan, 2026-12-24: "Yes, make them tougher"). `units`: as in `stages`. `peak`: levels more for the strongest spawner, on top of the two lines below. |
| `peakEvery`, `peakFrom` | The enemy's strongest spawner gains a level every so many floors, from this floor on (Evan, ninth playtest). Now one level, from the first floor after the mid-run boss to the end of the run (Evan, 2026-12-22: "Yes, make them tougher"); `peakFrom` counts from 0 and leaves out the stops right below a boss. |
| `secondHalfPeak` | How many levels more that spawner arrives with in every ordinary and elite fight after the mid-run boss, not at the last boss (Evan, 2026-12-23: "Make them tougher"). 0 since the balance pass of 2026-12-26: it came at level 3 and won many fights in two or three rounds; stronger units (`stages[].units`) make up for it. |
| `advTowerHp`, `advTowerDmg` | What enemy towers gain each floor. |
| `firstHalfIncome` | Gold a round every enemy up to and with the mid-run boss earns more or, below 0, less (Evan, 2026-12-23: "Weaken enemies"). |
| `startRoll` | The roll colour, counted from 0, that at least one building in the starting shop opens with: 5, Superb (Evan, 2027-01-01). 0 switches it off, to compare. |
| `startCrowns`, `startStock`, `startRerolls` | The starting shop: 200 crowns without a commander (Evan, 2026-12-26: "Let's start with 40 more crowns"; 160 before; each commander has their own `crowns`), 8 buildings, a free reroll. Crowns left over stay with you (Evan). |
| `winGold`, `winGoldMost` | What each battle won adds to the gold you start later ones with (Evan, 2027-01-01: "Yes, with the extra gold"), and the most it adds up to, ten wins' worth, which only an Endless run reaches. |
| `winCrowns`, `eliteCrowns`, `lossCrowns`, `skipValue` | Crowns for a win, extra for an elite, for a loss, and for skipping a reward. |
| `rerollBase`, `rerollStep` | A market reroll's price, and what each later one adds. It resets at each market (Evan: "Keep resetting"). |
| `weights`, `eliteWeights` | How often each rarity is offered. The hero buildings share the Gold places with the other Gold ones, so Gold itself comes as often as without them. |
| `rollMax`, `rollSteps`, `rollRanks` | Stat rolls: up to 25% either way (Evan, 2026-12-24; 40% before), in 8 even steps each way, rounded to whole percents; how good a roll must be for each colour, worst to best. The steps set how rare each colour is, `rollMax` only what it is worth. |
| `uniqueChance` | How many runs hold a unique building (2 in 3). |
| `uniqueFrom`, `uniqueLate` | It lies in the first market or elite reward. From this floor on (0 is the first) it may also turn up in any other battle's reward, with this chance; the mid-run boss has it if nothing else did. |
| `aetherChance` | How often a building on offer comes as Aether in place of its own element (Evan: 1%). |
| `aetherMore` | Added to that chance while you own an Aether building, so that its bonuses at 2 and 3 can happen: 5 points, so 6% (Evan, 2026-12-30, "Put starlight in"). |
| `traitChance`, `traitRank` | How often a building that spawns units comes with a trait (one in six), and the best colour it can then have, counted from 0: a trait or a high roll, never both. |
| `RUN.TRAITS` | The traits: what each `gives` its units (`thorns`: the share of a melee hit sent back; `shielded`: a shield of this much at level 1, growing with the level, so it does most for small units; `volatile`: the explosion's radius and damage at level 1, growing with the level; `freezing`: seconds, on each unit's first hit; `vampiric`: the share of its damage it heals; `splitting`: the share of its health and damage each small copy has) and the buildings it `never` comes on, since they do the same already. |
| `shopBuildings`, `shopRelics`, `price`, `relicPrice`, `sellPct`, `minPool` | Markets: what is for sale and for how much, what a sale pays back, and the last building you can't sell. |
| `firstShopCheap`, `firstShopDeals`, `firstShopRelic`, `firstShopOneDeal` | The first market's deals (Evan, eighth and ninth playtests): the price of its cheap buildings, how many there are, the price of its cheap relic, and whether buying one deal puts the others back at their full price (off). |
| `eliteRelicChoices` | Relics to pick from after an elite (Evan: "Pick of three"). |
| `eventUpgradeChance` | The share of events that upgrade a building instead of changing a tag. |
| `upgradeRanks` | An upgrade between battles rolls a building's health and damage again: how many colours better the new roll is at least (Evan, 2026-12-24: "reroll it's stats at a higher rarity"). Neither number ever comes back lower. |
| `eventWeights` | How often each dare comes up at an event, beside `old` (an upgrade or a new tag, split by `eventUpgradeChance`). 0 takes that one out of the game; with every dare at 0 events are as they were. A run meets each dare once. `sundered` only comes up in co-op. |
| `RUN.VAT` | The Alchemist's Vat, the event that gives buildings a random trait: `count`, how many of them; `health`, the percent of its health each loses; `weight` as for `RUN.STAR`. |
| `RUN.STAR` | The Hollow Star, the event that turns a building to Aether: `health`, the points of its health roll the building gives up (in the steps of a roll; an aura loses half as much of its effect), and `weight`, how often it comes up beside `eventWeights`; 0 takes it out of the game. |
| `gauntletRelics`, `oathKeep`, `hourglassRounds`, `hourglassCrowns` | The Thrown Gauntlet: relics you take from the elite. The Oath of Three: how many buildings fight. The Burning Hourglass: the rounds your tower lasts without upgrades, losing an equal share of the life it began with after each, and the crowns. |
| `headsmanHp`, `headsmanGrow` | The Headsman's health: at the first floor, and more for each floor after it. The rest of him is `SUMMONS.headsman` (its `hp` is not used); `CFG.headsmanRound` is the round he comes in. |
| `relicTagMax` | The most relics in one offer that count as one more building; the others change a rule. |
| `relicLean` | How many places of a relic offer lean toward what you own: `win` of the 3 after an elite or the mid-run boss, `shop` of a market's 2, and `first` 1 when the first market's cheap relic must be one your buildings can use. 0 is an open draw. |

`RUN.MAP_STRAIGHT`: how often a road goes straight up instead of across. `RUN.PROVING.on`: whether the map names one dare between the two bosses from the start (the Challenge). `RUN.DECK` is the deck's limit (`docs/deck.md`): `size` buildings when a run begins, and up to `most` more places, one for sale at each market at `price` plus `priceStep` for each one bought before.

`RUN.TWISTS`: the battle twists of act two (`docs/run-layer.md`). `on` says whether new runs get one, `v` holds its numbers: `tight.start` the open square's side, `ley.rows` and `ley.dmg` the rows one is picked from for each battle (0 at the back) and the extra damage, `fog.range` the longest range, `scorch.half` and `scorch.hp` the strip's half width and the share of health lost a second, `strike.cost` the upgrade price's factor, `veins.gold` the extra gold, `restless.hp` and `restless.dmg` the skeleton, `banners.n` what each count gains, `crumble.life` the towers' share of life. `outpost` is an elite's (`elite`): how much longer the `lane` is, how near units have to be (`r`), for how many seconds (`take`) and by how much the bigger army (`more`), how many buildings each player picks (`n`), and how much stronger or weaker an elite is there (`foe`, `foeLate` after the mid-run boss). `riven` is the mid-run boss's Split Lane, so it is not `on` for other battles: `lanes`, the `share` of his army he sends down the lane you guard least, every how many rounds he looks again (`hold`), and the gold a round that makes up for what he earns less than you, never more (`income`). `cart` is an elite's (`elite`): how far along the lane units count (`r`), its speed with one unit more, for each further one and at most (`spd`, `each`, `top`), the share of a tower's health it takes (`hit`), how near a tower that happens (`gate`), and how far ahead of it units with nobody to fight may go (`lead`), and what the enemy units' strength changes by (`foe`, after the mid-run boss `foeLate`). `giant.hp` his health asleep for each player, `giant.half` how near his middle units come, `giant.rise` the seconds he takes to get up, `giant.team` how much more damage he does for each player after the first, `giant.foe` what the enemy units' strength changes by beside him, `giant.foeLate` the same after the mid-run boss; awake he is `SUMMONS.giant`. `blade` is an elite's too: how many times the health and damage whoever holds the sword has (`hp`, `dmg`), the share of his health he loses a second while he fights (`burn`), from how near it is picked up (`r`), and what the enemy units' strength changes by (`foe`, after the mid-run boss `foeLate`, and for teams of two and more `foeTeam` on top).

`RUN_CFG.tierFoe` is what every difficulty tier adds to enemy units: `dmg` and `hp` for each tier, and `early`, the share of it that counts before the mid-run boss. `RUN.TIERS` are the difficulty tiers in order; tier 3 has the rules of the first three. `id` ties a tier to its rule in the code, `name` and `text` are what the player reads, and the rest is that rule's own: `relics` (Spoils of War: what an enemy may carry besides its factions' relics), `slots` (Dead Weight: how many fewer buildings the deck holds), `dig` (Watchful Foes: the enemy digs its mine while its army is worth at least this share of yours; without sight it is 1; with it, never while your mine is ahead of its own). To measure a tier: `sims.gd -- runs=400 tier=3`.

`RUN.ENDLESS` is the Endless run (`docs/run-layer.md`): `grow` the share by which enemy units and both towers grow with every floor past the first last boss, `rules` and `teamRules` the tier rules it adds, one a loop, `eliteStep` and `eliteMost` how much more often elites come up each loop and at most (the branching map only), `midboss` what differs for the mid-run boss from loop 2 on, `bossCrowns` the crowns for the last boss beside `winCrowns`, `boonPrice`, `boonStep` and `boonChoices` the boons' price and how many you pick from. `RUN.BOONS` are the boons; `gives` is what one adds: `hp`, `dmg` and `haste` as shares, `gold` and `income`. Neither changes the Echoes' rules version. To measure: `sims.gd -- endless=true`.

`RUN.COMMANDERS` are the commanders, in the order they show. `building` is the one they bring (in `COMMANDER_BUILDINGS`), `crowns` the starting shop's, `per` the tiles that open each round (0 for all), `base` a text for each row as in `CFG.base`, and `baseText` says how many tiles are open, and `v` their own numbers: `first`, `upgrades` (price factors), `levels`, `income`, `growth`, `retune` (crowns), `towerDmg`, `towerEach`, `towerShots`, `towerPart`, `towerHp`, `towerEl`, `toll` (gold for each of the own units that dies), `towerDead` (how many of them for 1 tower damage) and `towerDeadMax`, `copies` (how many copies of a building count toward bonuses), `offerCopy` (every reward has a copy of one you own), `mend` (tower health a round), `traited` (buildings on offer come with a trait, auras too), `share` (buildings share traits with those beside them) and `towerTrait` (tower damage for each different trait in the base). In co-op the shared tower ignores all that is about the tower. The rest is what the player reads.

`RUN.NAMES`, `RELICS`, `EVENTS` (the dares), `BOSS_RULES` and `BOSS_PHASE` hold the names and texts. A relic has a `tag` (it counts as one more building of it) or a `rule` (what it changes, by its name in the code); `short` is the line under its name, `more` the small print, and `team` is for relics and dares that only come up in co-op. Claude made up the names.
