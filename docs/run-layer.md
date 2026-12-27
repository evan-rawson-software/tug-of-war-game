# The run layer

How a whole run works (`godot/run/run.gd`): its rules, the placeholder numbers, the co-op defaults and the names Claude made up. Nothing here is a design decision: the decisions, and the changes picked but not built yet, are in `docs/design-decisions.md`.

## What the run does (from `docs/design-decisions.md`)

- Start: a shop, The Quartermaster (Evan, 2026-12-21, in place of the starting draft): 200 crowns (Evan, 2026-12-26: "Let's start with 40 more crowns"; 160 before), 8 buildings in stock, one free reroll. You need at least one spawner to begin, and crowns you don't spend come along into the run (Evan, 2026-12-23: "The first shop should not be spend it or lose it", in place of 2026-12-21's "Spend it or lose it"). A commander sets their own number of crowns (see Commanders). The first market has two cheap Bronze buildings and one cheap relic (owner's decision after the eighth playtest); you can buy all three deals (owner's decision: "All three"). Measured 2026-12-23 on 400 test runs with the same seeds: 45.0% won when leftovers were lost, 44.5% when they come along (within 4.9 either way), because the test player spends nearly everything. Told to save about 55 crowns (`keep=0.5` in `sims.gd`), it won 37.5%, so buying early is still the stronger start for it.
- Branching node map in two acts (Evan, 2026-12-19: "Both"): a mid-run boss stands alone on floor 6, so every path meets it, and the last stop before each boss is a rest site. 13 floors (Evan, 2026-12-24: "The map is too large, let's shorten the number of encounters by 4"; it was 17), 7 to 9 battles per run, elites, the mid-run boss and the boss included (was 10 to 12).
- Mid-run boss: its own boss rule, rolled from the boss rules and never the final boss's. Beating it pays a relic plus a Gold building; losing it costs a life and gives the normal loss pick, like any battle before the boss.
- Rest sites (the last stop before each boss, plus one stop on an act two floor, `sideCamps`, so some path has 3): choose one of a life back (up to 3), a free upgrade (as at the Forge), or a market.
- Deck: a plain set of buildings with a size limit; each market sells one more place (`docs/deck.md`). All of it comes to every battle, and a full deck means selling or skipping (Evan, 2026-12-24: "Sell or skip"). Base resets every battle; only the pool carries over.
- Normal battle win: one of 5 random buildings, copies of ones you own included. Battles give no upgrades (Evan, 2026-12-23: "let's have them only offer new buildings") and no relics.
- What a building on offer can bring: a health and damage roll (`rollMax`, with a colour for how good it is), now and then a trait or Aether as its element, and in about 2 runs of 3 one unique building. The numbers are in the table under Placeholders, the rules in `docs/design-decisions.md`.
- Elite win: a relic (pick 1 of 3; the stop's pop-up says so), one of 5 buildings from rarer odds, extra run currency.
- Any reward can be skipped for run currency, and none can be rerolled. Markets have the reroll (Evan, 2026-12-23: "the market should have rerolls but the enemy rewards shouldnt"): crowns swap the buildings still for sale, each reroll at the same market costing more than the last; relics, the bigger deck and a unique building stay, and a first market's cheap building becomes another cheap Bronze one. The starting shop has one free reroll per run.
- Lives: 3. A rest site can give one back (up to 3); nothing else does. Losing a normal, elite or mid-run boss battle costs a life and gives a pick of 5 random Bronze buildings; none is picked to counter what beat you (Evan, 2026-12-23). Losing the last boss ends the run whatever the lives (not in Endless).
- The last boss has a second phase (Evan, 2026-12-22: "Do all of them simultaneously", to five ideas of which this is one; then "The Ashen Warlord", over a second base of other factions). When his tower is down to half its life (`CFG.gateAt`, a flame on its bar) the gate bursts: fire takes every unit on the lane, both sides', the round ends there and both sides build again. "Out of the Ashes" (`RUN.BOSS_PHASE`, `Sim.gateBreaks`): The Ashen Warlord comes out himself. What was left of the tower's life is his, the empty tower neither shoots nor can be hurt, and killing him wins. His army's bonuses are not his; Last Stand and Swarm Lord work as before. He has his own model and moves (`godot/battle/warlord.gd`).
- Ashfall (Evan, 2026-12-23: "Build it", for him to try; Claude's name): as that gate bursts, the building of each base that has dealt the most damage burns, and all the gold spent on it comes back before the build phase (`RUN.ASHFALL`, `Sim.ashfall`). It is gone for the rest of the battle, its tiles are free, and it no longer counts for bonuses. Only buildings that send units burn, and a base's only one is spared. In co-op every base loses its own. You see it burn once the camera is home, with the gold rising from it; the boss's map pop-up says the rule, and the report marks what burned with a flame. Measured 2026-12-23 on 200 runs, the same last bosses with and without it (134 of them): 46.0% of runs won either way, 69% of last bosses; gold for the build phase before him 295 instead of 123 (middle value), and 1.1 buildings placed after the gate instead of 0.7. **To take it out, set `on` to false in `RUN.ASHFALL`.**
- Boss win ends the run (account experience; no in-run reward).
- Shops: run currency. Sell buildings, relics and a bigger deck. No upgrades for buildings, and none for the tower (Evan, 2026-12-25: "Remove tower upgrades from the shop"; until then markets sold it more life and damage for the run, and a saved run keeps what it bought). Ilvane can also change a building's element there, and Endless sells boons. You can sell buildings from your deck any time between battles, for half their price.
- Upgrades between battles (Evan, 2026-12-24: "When you upgrade a building outside of combat, instead of having it start at a certain level, have it reroll it's stats at a higher rarity"; this replaces the head starts of 2026-12-19, a level more at the start of every battle, up to 2): upgrade events, rest sites, the dedicated upgrade node (the Forge, one per visit) and the Oath of Three's prize roll a building's health and damage again, for the rest of the run.
  - "Rarity" is read as the roll's colour. The new roll is drawn evenly from every roll at least `upgradeRanks` colours better than the old one, so it can jump further, among those where neither health nor damage is lower than it was (Evan, 2026-12-26: "Upgrading a building should never cause one of its stats to decrease. The original stats need to be the minimum"). Measured on solo Normal, 400 runs each with the same seeds: 26.8% won with that rule, 27.0% without, no difference (about 2 points either way). It is two colours: a white building comes back blue or better. Over blue and orange there is only the perfect, holographic roll, and a perfect one can't be upgraded.
  - Every building starts a battle at level 1. Levels come from gold in the battle, and from three things that are no upgrade and stayed: Ser Odrane (a level more for all), the Dwarves' Masterwork and the Automata's Overclock. In Endless a perfect building can still be upgraded, and that is a level (`Run.levelsUp`). Enemy levels didn't change.
  - A run saved before keeps the levels it had (`head`), and its buildings can still be upgraded.
  - You see each result before you pick (Evan, 2026-12-26: "On the upgrade menu in the forge, I should see the new numbers for the upgraded versions of the buildings so I can judge which one to pick"): the Forge, the Camp and the smith's event share one shelf (`upgrade_shelf` in `godot/ui/core/screen.gd`), and every card and the chosen one's sheet show the new roll, health and damage beside the old (`godot/ui/core/upgrade_view.gd`; green when it goes up). `Run.upgraded` works out what a building becomes, and that is exactly what it gets. Each building has numbers of its own, made from the run's numbers, the stop and its key without moving the run's on, so opening the screen again, saving, quitting or a teammate's choices can't change them; another stop has others.
  - The Oath of Three's upgrades come with the win, unseen: its shelf says the least colour ("Rerolls to Great or better"), and `godot/ui/core/reroll_window.gd` shows how they came out, once: the old and new colour, health and damage. That window no longer comes after an upgrade you picked from its numbers.
  - The test player and the AI that plays for a missing teammate look at the results too (`blind=true` in `godot/bots/sims.gd` is the way it was). Measured: solo Normal, 400 runs each with the same seeds (no commander, Magra, Odrane, Ilvane, Hadrum): 24.5% won looking, 25% not, which is no difference (about 2 points either way).
- Upgrade paths (Evan, 2026-12-19, "Pick in battle"): a building's 4th level in a battle picks path A or B for that battle; later levels also grow the path. The enemy picks the path that best fits its base. The paths are with each building in `godot/data/game_data.json`, and in `docs/building-roster.md`.
- Tag relics: fourteen, one for each of the eight factions and six elements, each counting as +1 building of its tag. Relics come only from elites, markets, the mid-run boss and the Sundered Field; no limit held.
- Rule relics: twenty-six that change a rule. The first five: Lattice Compass, Surveyor's Stakes, Mixed Ranks Pennant, Skyhook Charm and Lone Banner. The twelve of 2026-12-25: Old Smith's Hammer, Master's Blueprint, Surgeon's Satchel, Homecoming Bell, Mason's Level, Hermit's Lantern, Drillmaster's Whistle, Vulture's Eye, Keystone, Last Horn, Twin Seal and Debtor's Purse. The nine of 2026-12-26: Balanced Scales, Patchwork Cloak, Rough Diamond, Magpie's Nest, Deeproot Acorn, Broodmother's Egg, Tidecaller's Conch, Weaver's Spindle and Allied Standard, which is only offered in co-op (`team` in the data). `docs/design-decisions.md` says what each does.
- Tag-change events: pick one building and change its faction or its element to a tag you choose.
- The Hollow Star (`RUN.STAR`; Evan, 2026-12-24: "Add an event to turn a buildings element into aether"): one of your buildings becomes Aether for the rest of the run, and gives up 55 points of its health roll for good (+10% becomes −45%; an aura loses half as much of its effect). It keeps its shape, faction, levels and damage roll. An upgrade rolls it as if it still had that health, then takes the 55 points off again (`lost` on its pool entry). Claude's name, price and rules: a run meets it at most once, and only while you own a building that isn't Aether yet (a unique can't turn, nor the Singing Spire, which has your tower's element). It is no dare, so it can come right before a boss or while a dare is pending, and never stands at the Challenge. In co-op it comes only when everyone in the room could take it, and each player chooses for their own deck. What was measured: `docs/design-decisions.md`.
- The Alchemist's Vat (`RUN.VAT`; Evan, 2026-12-26: "Build it"): two of your buildings each gain a random trait and lose 15% of their health for the run.
  - Who can go in: any building of yours that spawns units and has no trait, but no unique and no Aether one (as with traits you find). The Vat is offered only while two fit, at most once a run. It is no dare, so like the Hollow Star it can come right before a boss or beside a pending dare, and never at the Challenge. In co-op it comes only when everyone in the room has two that fit, and each player uses their own deck.
  - Each trait is drawn from numbers of the building's own (the run's, the stop and its key, as an upgrade's are), so it is the same on every computer, after loading a save, and whichever building goes in with it. Any trait that building can be found with is as likely as the next (`Run.traitsFor`).
  - The health is taken after the roll (`vat: true` on the pool entry, `d.vat` = 0.85 in battle): the roll and its colour stay, so 15% is 15% for a Bad and a Perfect one alike, and an upgrade later raises the roll without giving the health back.
  - The event waits until you leave (`event.got`: the keys of the two), so you see what each got, and see it again if you quit there.
  - Whole Ozrith runs have it next to never, since everything he finds has a trait.
  - Measured 2026-12-27 with 1,800 runs without battles, on a random way with 4 of 5 battles won: 8 in 100 runs meet it, and 12 when the player always goes for events (the Hollow Star: 10 and 15). At weight 4 it would be 14 and 20.
  - Its scene is a stand-in: `stops.gd` `_vat` stands a big barrel with green light on the event's ridge. A model of its own goes into the set `stops` (`tools/blender/ink/stage_stops.py`, `PROPS`) as `vat`, and `_vat` puts it in place of the barrel, the disc and the bubbles.
- Dares (`RUN.EVENTS`): events with a harder next battle for a bigger prize, to accept or leave. The Thrown Gauntlet came first (Evan, 2026-12-23: "I like the thrown gauntlet but not the others"), then four more like it ("Yes, draft a few", then "All four"). Names by Claude; the prizes are first guesses.
  - The Thrown Gauntlet: that battle is an elite; win and take 2 of its 3 relics.
  - The Oath of Three: you choose three of your buildings, one of them a spawner, and only they fight; win and each rolls its health and damage again at a better colour, as an upgrade does. If they were all sold on the way, or no spawner is left, the oath is void.
  - The Glass Duel: the enemy has your own deck as you bring it, with your copies, rolls and relics, behind its usual tower and with its usual wits; win and take a true copy of one of your buildings (not a unique).
  - The Headsman's Purse: a giant champion joins the enemy in round 3; win and take one of three Gold buildings.
  - The Burning Hourglass: your tower loses a twelfth of its full life at the end of every round, so the twelfth is the last; win and earn 120 crowns.
  - A dare's prize comes on top of the battle's usual reward (after an elite's relic, before the building). It can lie on an elite or under a battle twist; both count. A run has one dare at a time and meets each at most once, never when the next battle is a boss. A loss costs what any loss does, and the dare is over.
  - `run.dare` is the one taken: `id`, `stops` (where that battle can be: the next one on every way from here), `keys` (the Oath) and `was` (what the Gauntlet's stops were, so the ones you don't take go back). Its red badge is on those stops and in their pop-up, and its chip stands under the round in battle.
  - The Sundered Field (co-op only, `"team": true`; Evan, 2026-12-24: "I like the sundered field"): the next battle's lane is split into one per player, with drops between them, against enemies 8% stronger; win and each player takes a relic. It is the whole team's, see "Team dares" under Co-op.
  - Co-op: of the others only the Oath and the Duel, because the rest change the whole team's battle. Everyone is offered the same one and answers for themselves ("Events" under Co-op).
  - `RUN_CFG.eventWeights` says how often each comes beside the ordinary events (`old`: an upgrade or a new tag); the Hollow Star's is `RUN.STAR.weight`, the Alchemist's Vat's `RUN.VAT.weight`.
  - The Challenge (Evan, 2026-12-23, after critic pass 17: "Yes, build it"; Claude's name): on every map one event stop between the two bosses holds a dare that the map names from the start. It has its own mark, the dare's badge on its shoulder, and a pop-up with the prize and the cost. `Run.provingGround` picks it (`n.dare` on the stop): an event with a stop before it from which another road leaves, so there is a road to it and one around it; when a map has none, a market or a Forge makes room (about 1 map in 10). Every dare is as likely as `eventWeights` says. No other event of the run offers the same one, and a deck that can't take it gets another dare there. The picks don't touch `run.rng`, so a seed's run is otherwise unchanged. A co-op team gets the Oath, the Duel or the Sundered Field. Off with `RUN.PROVING.on`.
- Relic offers lean (in since 2026-12-23): 2 of the 3 relics after an elite or the mid-run boss, and 1 of a market's 2, are drawn by how many different buildings you own of the relic's faction or element (a tag relic counts 0 once you own 6 of its tag; a rule relic counts as 1 when your buildings can use it: an aura for Lattice Compass, a melee spawner for Skyhook Charm, two kinds of spawner for Mixed Ranks Pennant; `Run.relicWeight` has them all). Since 2026-12-25 at most 1 relic of an offer is a tag relic (`RUN_CFG.relicTagMax`), so the other leaning place is a rule relic of use to your buildings, and the last place is open to every rule relic. A tag relic takes a second place only when you own nearly all the rule relics. Nothing looks at whether a relic would complete a bonus. The first market's cheap rule relic is one your buildings can use.
- Scouting: every battle node shows the enemy's name, factions and tower life (not its elements or buildings), and what is special about the battle: its twist, a dare, a boss's rules, the relic it carries.
- Enemies: preset themed pool per encounter; pool of 3 buildings early, 4 for the mid-run boss, 6 later, 6 for elites before the mid-run boss, 8 for elites after it and for the boss. Harder through the run by smarter AI (shorter reaction delay, fewer mistakes), a bigger pool, a tougher enemy tower, a level or more on the strongest building (`peakFrom`, `peakEvery`) and, but for the last boss, units with more health and damage (`units`) (no extra enemy gold or income: owner's decision after the seventh playtest; up to the mid-run boss they earn 5 less a round). Elites and the boss use the sharpest dials.
- Tower between battles: life and in-battle upgrades reset. Nothing in a run raises its starting stats any more, but for a commander.

- Difficulty tiers (`RUN.TIERS`): `Run.newRun(seed, tier, commander, endless)` begins a run on one, `run.tier` keeps it, and `Run.tierRule(run, id)` gives a rule when the run has it. Each tier also makes enemy units stronger (`RUN_CFG.tierFoe`, `Run.tierFoe`): half as much before the mid-run boss, not at all at the last boss. The map and the first shop stay what the seed makes them. The rules are in `docs/design-decisions.md`, under Meta progression. `run.resting` is the key of the building that sits out the next battle, `node.enemy.relic` what an elite or the mid-run boss carries: when you get that relic elsewhere first, it takes up another of its own that you don't have (`Run._spoils`), or none when you have them all. What a player has opened with each commander is kept by `godot/ui/core/progress.gd`.

## Not built (undecided in detail; questions for the owner)

- Account experience and building unlocks.
- Boss mechanics beyond the two boss rules, Swarm Lord and Last Stand, and the last boss's second phase.
- Anything under "Decided, not built yet" in `docs/design-decisions.md`. The two new factions, Beastkin and Automata, are in the game.

## Commanders

Eight, chosen before a run beside the difficulty (`godot/ui/screens/commander.gd`). `RUN.COMMANDERS` holds their numbers and words, `COMMANDER_BUILDINGS` the building each one brings. Names and numbers are Claude's; the decisions are in `docs/design-decisions.md`, under Run structure.

| | Passive | Building | Tower | Base |
|---|---|---|---|---|
| Magra Thousand-Tents | The first building placed each round costs 25% less, upgrades 20% more | Mustering Field: a Clansman for every 2 buildings in the base, up to 5 | 15 less damage, 3 more for each building in the base | 32 tiles across the whole width, 4 more a round |
| Ser Odrane | Buildings arrive a level higher | Champion's Dais (aura): the strongest spawner it touches sends one champion with the health and damage of its whole group | Shoots two enemies, each for 25% less | 24 tiles, 2 more a round, 36 at most |
| Ilvane Towersong | At each market one building's element can be changed, for 40 crowns | Singing Spire: every 8th hit calls a tower shot onto the same enemy; always of the tower's element | Has the element she brings most of from round 1 (another can be picked until that round starts), counts as a building of it from its first upgrade; 1,500 less life | A star of 40 tiles, 3 more a round |
| Hadrum the Patient | Income starts 150 lower and grows by 100 a round instead of 50 | Titan's Cradle: a Stone Titan every 3rd round, each 30% stronger | 1,000 more life, a third less damage | Two halls of 15 tiles with rock between, dug out 3 a round |
| Ysolt Gravetithe | 30 gold whenever one of her units dies, summoned and revived ones too; 200 less income | Paupers' Grave: 3 Paupers, and 1 more for every 4 of her units that died last round, up to 5 more | 15 less damage, 1 more for every 3 of her units that died in the battle, up to 45 | A coffin of 46 tiles, 3 more a round |
| Pell Patternmaker | Copies cost no more than the first and count toward bonuses, up to 6 of one building; every building reward has a copy of one in the deck | Casting Floor: spawns the same units as the strongest adjacent building, at its own level | Repairs 200 health after each round | A hall of 30 tiles, a row of 6 more a round |
| Ozrith Manyskin | Every building he finds has a trait, auras too, and shares it with the buildings beside it; 200 less income | Chimera Pit: one Chimera with every trait in the base | 25 less damage, 5 more for each different trait in the base | A cross of 24 tiles, 4 more a round |
| Fenja Wildwhistle | After each round she can pay to tame one of the three strongest enemies she killed in it, and two of it fight for her until they die | Whistler's Pen: 2 Trappers, and one more of the enemy she tamed at half health and damage | 15 less damage, 5 more for each tamed unit alive | A paw of 26 tiles, a toe of 4 more a round |

- Gold is ten times bigger since 2026-12-26. The measurements below give prices and incomes in the old gold.
- `run.commander` is the id; runs from before there were any, and training runs, have none and play as they did. The starting shop has 160 crowns instead of 200, because the building is already in the deck (180 for Magra, who loses half her first fights, and the full 200 for Odrane, whose Dais sends no units, and for Pell, who needs copies to begin). It may be sold, and is never offered again.
- Ysolt (2026-12-26): the enemy's bounty for the same units is paid as always, and is less than her 30 gold for the cheap crowds she wants. Her gold floats up from each of her fallen (`st.golds`, with `own`: her side alone sees and gets it) and is the line "Fallen units" of the round's income. `side.deathsAll`, `deathsLast` and `deathsRound` count them.
- Pell (2026-12-26): `Run.tagBonus` carries `Sim.COPIES`, so everything that counts a deck counts the copies too. The copy in a reward (`Run._offerCopy`) is never the commander's own building or a unique one, and at the mid-run boss only a Gold one; its card shows what you would have, "×2". The tower repairs only what the enemy did: what the Burning Hourglass has burned stays burned.
- The Casting Floor (`Sim.recast`, `Sim.madeAs`): strongest is price times level, as for the Moonwell. The units are the neighbour's as they rolled, with its trait, faction and element, at the Casting Floor's level, with its own roll and path on top; not the neighbour's path. It counts as one more copy of that building for Assembly Line, and never copies another Casting Floor. With nobody beside it, it spawns 2 Blanks. A blue line joins the two in the base.
- Ozrith (2026-12-26): `Run.rollFor` gives every building it can a trait, and does not bring a high roll down for it as it does for others; a unique has none. For him an Aether building has one too; for everybody else it has none. An aura has no units to use its trait, it only passes it on (`Run.canCarry`). Sharing is the Weaver's Spindle's rule (`Sim.shares`, `Sim.traitsWith`), so that relic is never offered to him; a building still never gets a trait on its `never` list, and a trait goes no further than the buildings beside it. `Sim.traitsIn` are the different ones in the base. While a building is being placed, badges over the base show whose units have which traits, bigger where the new one would add one; with a building picked, over it and those beside it (`base_board.gd _show_traits`). The Spindle shows them too.
- Fenja (2026-12-26), all in `sim.gd` under "Fenja: taming". `side.catches` are the enemies killed this round that somebody paid for (those with a bounty: no Skeletons, summons, bosses or tamed units), by her own units or by a tower or a bonus; in co-op each player has their own and those of the shared tower. After the round `cagesOf` keeps the strongest of each kind, three at most, and `tame` pays for one (`tameCost`: `tamePrice` times its bounty), gives it back when it is picked again, or changes it for another; it is an action like any other for co-op and for the proof of an Echo. As the next round starts `comeTamed` sends `tameN` of it, and one more for each Whistler's Pen, with the health, damage, abilities, faction and element it had. They stay until they die, pay the enemy nothing, can't be tamed again, and count on a line of their own in the damage list and the report (`side.tameCount`). `Unit.kin` keeps the building it came from, for its look and its card. The row of cages is the box the tower's element is picked in; it comes up by itself after a round, and the Tame button beside the tower (K) opens it again.
- Fenja toned down 2026-12-26 (rules version 49), solo Normal, `tower=1 tower_from=2`, 240 runs each on the same seeds (301 to 540), within 6 either way. With the new bounties, at 9 times the bounty, she won 38%, nobody and Ozrith 30%, Ysolt 28%; without her Whistler's Pen 20%. Now 33%, without the Pen 25%: taming costs 8 bounties, the Pen's one more comes at half health and damage (`traits.tamer`), and its Trappers have 45 health and 5 damage (were 55 and 6). Also tried on 80 to 160 of them: 8 bounties and only the weaker Trappers 34%, 7 bounties with Trappers of 40 and 4.5 40%, 7 bounties and only the half strength 41%. Without the Pen she starts with a building less, so she never does as well. Co-op for two on the same 48 seeds, within 14 either way: her twice 44%, Ozrith twice 44%, nobody 21%.
- Fenja's first numbers, measured 2026-12-26, solo Normal, `tower=1 tower_from=2`, 80 seeds each. In the game as merged (rules version 45, with the faster flyers; 101 to 180): 44%, without her Whistler's Pen 21%, nobody 31%. With the new bounties (rules version 46) 46% at 9 times the bounty, 54% at the 7 times she had. Before the flyers: with the final numbers 36 and 44% (101 to 180, after and before gold times ten) and 38% (181 to 260); nobody won 30 and 40% on the same seeds. Without her Whistler's Pen (`ban=c_pen`) 30 and 25%, never taming (`tame=false`) 29% of the first 80. The draft sent one of each catch at 4 times its bounty for 10 less income (in the old gold): 36% with the Pen, 10% without, because one unit for that price is a poor buy. Two of each for no income cut lifts her without the Pen to 28%, but with it to 59%, so its Trappers went from 70 health and 8.5 damage to 55 and 6, and the price to 7 times the bounty. Also tried: half the price (44 and 14%), catches with 50% more health and damage (44 and 15%), 5 less income (38 and 20%). Co-op for two with her twice: 40% of 48, nobody 33%.
- Ysolt and Pell measured 2026-12-26 on rules version 39, solo Normal, `tower=1 tower_from=2`, the same 80 seeds each (101 to 180), within 10 either way: nobody 30%, Ysolt 31%, Pell 30%. Ysolt won 40% with 180 crowns and 15 less income, 37.5% with 160 crowns and 15 less, so she has 160 and 20 less. The test player does better when it plays to their plans: with `plan=-0.06` against `plan=0.06`, without tower levels, Ysolt 17.5 and 22.5% of 80; for Pell battles after the mid-run boss with two copies or more in the base were won 53%, with fewer 27%. Co-op for two with the same commander twice, 24 runs each: Ysolt 42% (before her two cuts), Pell 21%.
- Ozrith measured 2026-12-26 on rules version 41, solo Normal, `tower=1 tower_from=2`, two lots of 80 seeds (101 to 260): 35% with 20 less income, nobody 35% on the same seeds. With 15 less he won 51 and 50%, with 25 less 28 and 30%, with 120 crowns and 15 less 40% of the first 80. Against his plan (`plan=-0.06`, no liking for new traits) 44%, with it 51%, both at 15 less. Co-op for two with him twice, at 15 less: 37.5% of 48, nobody 33%, Ysolt twice 23% (her final numbers).
- Second balance pass (2026-12-23), 200 runs each on the same seeds: Magra with 20 more starting crowns 47.5% (was 42%), Ser Odrane with 20 more 46% (was 43.5%), Ilvane 48%, Hadrum 49%; together 47.6% of 800, within 3.5 either way. Also tried: Magra's upgrades 30% dearer instead of 35% (48.5%, but her first fight stayed at 46% won), Odrane's shots each 10% weaker instead of 25% (41%).
- With the weaker first-half enemies (2026-12-23), 150 runs each on Normal: Magra 41%, Ser Odrane 43%, Ilvane 49%, Hadrum 53%, together 46.3% (`docs/design-decisions.md`, Unit abilities).
- Measured on 23eefec (2026-12-23, the first four commanders, with their numbers of then), the same 100 seeds each, on Normal: 41% of test runs won without a commander, Magra 42%, Odrane 40%, Ilvane 44%, Hadrum 44% (each within 10 either way). Tried on the way: Ilvane's Spire at 60 gold, calling every 6th hit, with 1,000 less tower life won 61%; Magra's upgrades 25% dearer 56%, 40% dearer 35%; Odrane with 120 crowns, 1 tile a round and shots 35% weaker 33%. Magra varies most: 35% on another 100 seeds. Ilvane upgrading her tower to level 5 from round 10 wins the same 44%. Measure one with `sims.gd -- commander=magra`. The test player didn't change elements at markets and didn't play for Hadrum's every third round.
- Rules: `Run.arriveUp`, `Run.startCrowns`, `Run.shopRetune`; in battle `side.cmd`, `Sim.cost`, `upgradeCost`, `baseIncome`, `towerPower`, `champions`, `sleeps`, `elementIn`, `canRetune`. `GD.base_of` gives a base's tiles in the order they open. Tight Quarters opens the usual nine first; a Ley Line opens the tiles on its side first.
- Where one shows: the portrait at the left end of the top bar (what they change on hover, focus or tap), the end of a run, Run history, and in battle only where a rule changes something you read (Magra's first price in green, the tower's tooltip, Ilvane's Element button in round 1, Zzz over a sleeping Cradle). `godot/ui/core/commander_ui.gd` draws them all; portraits are `godot/ui/commanders/<id>.webp`, and a crest stands in for a missing one.
- Changing what a commander says: `text`, `towerText` and `baseText` in the data. Pictures: `godot/ui/tools/commander_shots.gd`.

## Endless

Evan, 2026-12-25: "Make an infinite run mode where it gets harder and harder until the player loses". Everything below is Claude's choice, and the numbers are placeholders (`RUN.ENDLESS`, `RUN.BOONS`; `docs/numbers.md`).

- **Picked on the Commander screen**, beside the difficulty tiers. It has no tier of its own and opens none. In co-op the host picks it in the room.
- **The first map is a normal run's**, stop for stop and number for number (the same seed makes the same one). After the last boss and his reward comes another map of the same 13 stops, "Loop 2", and so on. Floors count on: loop 2 begins on floor 14.
- **Enemies** go on from where the normal run ends: the climb's tower strength and levels count on, and from floor 14 their units have 3% more health and damage for every floor (`grow`), compounding, without a cap: ×1.5 at the end of loop 2, ×2.2, ×3.2, ×4.7. It is worked out from the normal run's numbers, so a change to those changes Endless too. Both towers grow by the same factor, or one lost round would end a late battle.
- **What they bring changes too.** From loop 2 every battle has a twist, the last boss's too, elites come up more often (25%, then 10 points more each loop, up to 55%) and nobody is on the gentler numbers of the first floors. Each loop adds one of the difficulty rules: Spoils of War, Watchful Foes, Weary Champions, Twin Crowns, Dead Weight; in co-op Watchful Foes, Twin Crowns, Dead Weight, the ones that work for a team. A deck that was full when Dead Weight comes keeps all it holds: a new building still goes in for one sold.
- **Boons** stack without limit: Vigor +10% health, Might +10% damage, Haste +8% attack speed, War Chest +600 starting gold, Tribute +80 gold each round. You pick 1 of 3 for beating the last boss, before his relic and building; from loop 2 on every market sells one, 60 crowns and 20 more for each one bought in the run, and another takes its place at once. When you own every relic, elites and the mid-run boss give a boon and markets sell more of them.
- **Upgrades never run dry.** A building with the top roll starts battles one level higher instead (`Run.levelsUp`).
- **Events and uniques come round again** each loop; a unique you were offered doesn't return.
- **Lives** work as ever. A loss to the last boss costs one and leads on to the next loop, without his prize; the run ends with the last life. Camps still give one back.
- **How far you got** is the floor. The best is kept for each commander, and for each team size in co-op (`godot/ui/core/progress.gd`), on this computer and in the player's own Steam cloud save. It goes up while the run goes on. Endless runs stay out of runs won, lost and streaks.
- Echoes never appear in it, when they are on.

Measured 2026-12-26 with `sims.gd` (`endless=true`): the ordinary test player (40 runs) gets past the first last boss in 45% and reaches floor 11 in the middle run, 17 when it got past; the stronger one (Odrane, `strong=true tower=1 any_relic=true`, 30 runs) floor 17, 20 when it got past, the best 56; one that starts with six relics and earns twice the crowns, to stand in for a very good player, floor 42 in the middle run of 20, the best 74. It wins 89, 84, 71, 50 and 55% of its battles in loops 1 to 5. Two players against enemies a quarter weaker (8 runs): floor 29, the best 42. Every run ended. `godot/tests/endless_test.gd` goes to loop 25.

## Battle twists

Every battle and elite between the mid-run boss and the last boss is fought under one rule, the same for both sides. Its badge is on the stop from the start of the run, its text in the stop's pop-up, and in battle a chip under the round (hover it for the text). They are `RUN.TWISTS` in `game_data.json`; `"on": false` leaves one out of new runs. The nine below are on. Names and numbers are Claude's.

| Twist | The rule | What it asks of a build |
|---|---|---|
| Tight Quarters | Both bases start with 9 open tiles (3 by 3), then grow by as many a round as always | Small shapes first |
| Ley Line | Buildings on the glowing row send units with 40% more damage. Each battle lights a random row, the same for both sides | Building toward the row, or staying put |
| Thick Fog | No unit has a range above 7 | Melee and tough casters; ranged units lose their distance |
| Scorched Ground | Units walking the middle 20 m of the lane lose 3% of their health a second (4% until 2026-12-26) | Flyers and long range |
| Masons' Strike | Building upgrades cost half as much again (twice as much until 2026-12-26) | A wide deck and good rolls, not one carry |
| Empty Veins | Gold mines are closed; both sides start with 1,500 more gold (3,000 until 2026-12-26) | A strong opening |
| Rust Moon | Every unit counts as Unarmored | Slashing; Magic is at its worst |
| Restless Dead | Every unit that falls rises as a skeleton (110 health, 11 damage) for the other side | Few strong units, not swarms |
| Gathered Banners | Every faction and element in a base counts 1 higher | Placing the building that reaches 2, 4 or 6 |

A tenth, Crumbling Walls (both towers start with 50% of their life), is built but off: it changed fights the least, and Evan left it out (2026-12-22).

**Split Lane** is the mid-run boss's own twist (`RUN_CFG.midboss.modifier`, id `riven`), and no other battle has it (Evan, 2026-12-24: "the lane is split in two, you pick which lane you want your units from each building to spawn", for the "Mid-run boss"). The name, the numbers and the rest below are Claude's.

- There are two lanes with a drop between them (Evan, 2026-12-26: "is it possible to change the split lane fight so there is a gap between the lanes? Like, 2 lanes basically instead of 1"). They part at each tower's ground. Nothing crosses the gap, no shot, no splash and no flyer; the towers at the ends reach both lanes.
- How far apart the lanes lie is drawing only (`battle_lane.gd` `Way`; `GAP`, `GAP_WIDER`, `GAP_MANY` for three and four lanes, `FORK`, `SWING` are Claude's numbers): each moves out by 4 m in solo and 7 m with four players, over the first 16 to 24 m from a tower. The rules still have one straight lane with a 2.4 m chasm (`COOP_CFG.chasmHalf`), so the fight is exactly as hard as before. The Sundered Field's lanes are drawn the same way.
- Each building that spawns units has a lane (`Building.strip`, 0 at the top of the usual view), shown by an arrow over it. Switching is free, as often as you like, in the build phase: select the building and press Lane (L, RT). The arrow itself only shows it. Units already out stay in theirs. A new building goes to the lane with fewer of yours unless you pick.
- The Iron Regent spawns two thirds of his army in the lane you guard least and looks again every second round (`v.share`, `v.hold`). He picks as the round ends, before you do, and the counts beside the twist's name show both sides' buildings in each lane. He earns 50 more gold a round there (`v.income`), because without it the split made him easier: 87% won against 79%.
- In co-op there are two lanes for any team size, both open to everyone.
- Measured 2026-12-24 on 399 mid-run bosses saved from runs on the 13-stop map: 71% won without the split; with it 72% for a test player who shares his buildings out as the boss does, 73% for one who splits them evenly, 42% for one who uses one lane only. Battles last 12 rounds, not 14, and your tower comes through almost untouched in 37% of them, not 58%.
- On the merged game (2026-12-24): solo runs 48.0% of 400 won, him beaten in 80%; teams of two 50.9% of 108, him in 89%.
- In code: `Sim.riven`, `setLane`, `pickRoads` ("road" there means one of the two lanes); the split itself is `st.strips` (`stripAt`), and where a place on it is drawn is `L.way(st).z(pos, lat)`, never `L.wz(lat)`. `sims.gd road=one` (or `even`) makes the test player choose otherwise.

- `godot/sim/twists.gd` deals them: never two alike on one floor or one after the other on a road, and with random numbers of its own, so the rest of a seed's run is the same with or without them. A stop's twist is `node.enemy.modifier`; `Run.twist(node)` gives its name and text.
- Any battle can have any of them, several at once: `Sim.newBattle(ids, enemy, {"twists": ["fog", "rust"]})`. What each does is in `sim.gd` (`st.twists`, `side.twists`).
- The Ley Line's row comes from the enemy's seed (`Twists.rules`), so saves and co-op agree on it. It is one of the four outer rows (`ley.rows`): 0 and 1 at the back, 6 and 7 at the front (Evan, 2026-12-23: "Yes, random row", then "Outer rows only"; the middle three gave the bonus almost for free). Rows 1 and 6 are open from the first round. Rows 0 and 7 are open by round 3, because the base grows on the glowing side first (`Sim.gridOf`), with as many tiles a round as always. A commander's base keeps its own shape and also grows on that side first; Odrane's, which would never reach row 0 or 7, lies a row nearer to it. The whole row glows, fainter on tiles that are not open yet, so you can plan for it. The enemy and the test player build toward the row and favour upgrades there. Measured 2026-12-23 in the same 179 second-half battles, share of the test player's damage that comes from the row: 49, 91, 84 and 50% for rows 0, 1, 5 and 6 (17, 28, 16 and 5% when it takes no notice). It won 79% of them, as without a twist.
- Echoes are hidden for now (`ON` in `godot/steam/echo_store.gd`). A stop with an Echo has no twist, because an Echo's base was built under the usual rules, and a battle under a twist is not kept as an Echo. When Echoes come back, decide which of the two a stop gets.
- `sims.gd twist=fog` plays runs with only that one, `twist=none` with none.

## Code

- `godot/run/run.gd`: the run's rules (`Run`): map, offers, rewards, shops, events, the Forge, rest sites, lives, crowns, the enemy for each stop, battle setup.
- `godot/sim/sim.gd`: battles, reached through `newBattle(playerIds, enemy, opts)` (relic tag counts, tower starting stats, enemy advantages).
- The screens: `godot/ui/screens/` for the run, `godot/battle_ui/` for battles.
- `godot/tests/run_test.gd` and `coop_test.gd`: bots play whole runs, alone and in co-op. `godot/bots/`: the bots that measure win rates (README, "Checks").

### `Run` API (between the run's rules and the screens)

All of it is static functions in `godot/run/run.gd`. The run is one plain Dictionary that saves as JSON (the screens save it after every step with `SteamService`: `run_save.json` in the save folder and the Steam cloud; `Run.fromSave` turns the numbers it reads back into whole ones). The actions change it in place and return `true` or `false` (or the value named). The screens send them through `main.run_act(name, args)`, which goes to `Coop.run_action`, so a solo run and a co-op player's own part take the same ones: `pick`, `skip`, `shopBuy`, `shopSell`, `shopReroll`, `shopRetune`, `eventChoose`, `upgradeNode`, `campChoose`, `leave` (`Coop.OWN`).

```
run = {
  v, seed, rng, rollMax,              // rng: a number state; rollMax: how far rolls went when it was saved
  phase,                              // 'start-shop' | 'map' | 'loadout' | 'reward' | 'shop' | 'event' | 'upgrade' | 'camp' | 'over'
  lives, crowns,                      // crowns: run currency
  commander?, tier?, resting?,        // ids; resting: the pool key that sits out the next battle (Weary Champions)
  pool: [{ key, id, head, faction, element, roll?, trait?, lost?, vat? }], // the deck. key unique per entry; id = base building id; roll: [health, damage] in percent; head: levels more it arrives at (Endless, and runs saved before 2026-12-24); lost: health given to the Hollow Star; vat: it was in the Alchemist's Vat
  slots, nextKey,                     // places in the deck bought at markets; key counter
  relics: [relicId], unique?,         // unique: the unique building this run was offered, taken or not
  tower: { hp, dmg, bought },         // starting stats bought at markets before 2026-12-25; 0 in a new run
  map: { floors: [[node]] }, at, visited: [nodeId],
  offer,                              // see below, or null
  shop,                               // { items: [{ kind: 'building'|'relic'|'slot'|'retune'|'boon', id, price, sold, roll?, cheap? }], start?, rerolls?, rerollCost?, camp?, unique? } or null
  event,                              // { kind: 'retag'|'upgrade', title, text, keys, tags? }, { kind: 'star', title, text, keys } (the Hollow Star), { kind: 'vat', title, text, keys, got? } (the Alchemist's Vat; got: the two that went in), { kind: 'bargain', id, title } (a dare) or null
  eventsMet?, dare?,                  // ids of RUN.EVENTS this run has met, 'star' for the Hollow Star and 'vat' for the Alchemist's Vat; the dare taken
  rerolled?,                          // the last upgrade, for the screens
  endless?, loop?, climbed?, boons?, boonsBought?, uniquesMet?,   // an Endless run; climbed: floors of the maps behind you; boons: { id: how many }
  team?, echoesMet?, inBattle,        // players of a co-op team; Echoes fought; the stop whose battle is under way
  battles: { won, lost }, stats, result,  // result: null | 'won' | 'lost'
  log: [string]                       // short lines the screens can show ("Lost a life to ...")
}
node  = { id, floor, col, type: 'battle'|'elite'|'midboss'|'shop'|'event'|'upgrade'|'camp'|'boss', next: [nodeId],
          dare?,                      // the Challenge: the dare it holds
          enemy?: { name, factions, elements, pool, opening, seed, poolSize, modifier, tier, rule, ai, adv, relic? } }  // modifier: the twist's id or null; rule: a boss's rule or null
offer = { kind: 'win'|'elite'|'midboss'|'loss'|'boss',   // 'boss' in Endless only
          buildings: [id], rolls: [roll], skipValue, canSkip, gained, relics?, relicPicks?, prize?, boons?, dare?, unique? }
```

Functions:
- `Run.newRun(seed, tier = 0, commander = null, endless = false)` -> run in phase `start-shop`, with `Run.startCrowns(run)` crowns and `run.shop = { start: true, rerolls, items }` (`startStock` buildings).
- The starting shop: `Run.shopBuy(run, i)`; `Run.shopReroll(run)` redraws the unsold wares while `run.shop.rerolls` is above 0; `Run.canStart(run)`; `Run.leave(run)` begins the run (refused without a spawner) and keeps the crowns you have left.
- `Run.buyBlock(run, i)` -> why a ware can't be bought in either shop (`"sold"`, `"crowns"`, `"spawner"`, `"full"`), or `""` when it can.
- `Run.upgradeSave(run)` brings an older save up to date: rolls from before 25%, the old draft, offers with head starts, the grid, tower items at a market.
- `Run.pick(run, what, i, out)`: takes something of the offer; `what` is `"boon"`, `"relic"`, `"prize"` (a dare's building; `i` -1 leaves it) or `"building"`, in that order. `out` is the pool key sold for it when the deck is full. `Run.skip(run)` skips the building for crowns.
- A market's reroll: `Run.shopReroll(run)`, for `Run.shopRerollCost(run)` crowns; `Run.hasReroll(run)` says whether the shop you are in has one left and buildings to swap.
- `Run.reachable(run)` -> [nodeId]; `Run.node(run, id)` -> node; `Run.travel(run, nodeId)` (battle nodes go to `loadout`).
- `Run.battleSetup(run, poolKeys)` -> `{ playerIds, enemy, opts }` for `Sim.newBattle(playerIds, enemy, opts)`. The screens give it the whole deck; a building that rests, and in the Oath of Three's battle all but the three, stay out.
- `Run.finishBattle(run, won, mine)` -> sets the next phase (`reward` or `over`). `mine` is your side as the battle ended, for Weary Champions.
- `Run.shopBuy(run, i, out)`, `Run.shopSell(run, poolKey)`, `Run.canSell(run, poolKey)`, `Run.canSwap(run, poolKey, id)`, `Run.sellValue(run, poolKey)`, `Run.shopRetune(run, i, poolKey, element)` (Ilvane's).
- `Run.eventChoose(run, choice)` (retag: `{ key, tag }`; upgrade: `{ key }`; the Hollow Star: `{ key }`; the Alchemist's Vat: `{ key: 'yes', keys }`, then `Run.leave`; a dare: `{ key: 'yes' }`, the Oath with `keys` too).
- `Run.upgradeNode(run, poolKey)`: the Forge. Every upgrade goes through `Run.upgrade(run, entries, where)` and leaves `run.rerolled = { n, list: [{ key, from, to, level? }] }` for the screens; `Run.upgradeRank(entry)` is the least colour it gives, `Run.betterRolls(entry)` what it can give.
- `Run.campChoose(run, 'life'|'upgrade'|'shop', poolKey?)` at the camp (phase `camp`): `'life'` gives a life back (refused when lives are full), `'upgrade'` an upgrade of `poolKey` (refused for a perfect roll, but in Endless), both back to `map`; `'shop'` opens a market (phase `shop`, `run.shop.camp` true), and leaving it goes to `map`. `Run.campOptions(run)` -> `{ life, upgrade, shop }`, which can be chosen now.
- `Run.leave(run)`: leave a shop, event, upgrade node or the camp back to `map`.
- `Run.isFight(node)`: battle, elite, mid-run boss or boss.
- `Run.defFor(poolEntry, copy = 0)` -> the building definition used in battle (variants are registered in `GD.DEF`, `godot/sim/game_data.gd`).
- `Run.RELICS()`, `Run.RELIC(id)`, `Run.describeRelic(id)` -> its name and rule, `Run.relicRule(id)` -> the rule alone; `Run.headOf(poolEntry)` -> levels it arrives higher by (`head`).

**More detail:**
- Node ids are numbers. `Run.reachable` gives floor 0 before the first move and `[]` once the run is over.
- `run.stats` has `crownsEarned`, `midbossWon` and, in Endless, `bosses`.
- `node.enemy.ai` is `{ delay, mistake }` and `adv` is `{ towerHp, towerDmg, startLevel, income, units, peak, grow? }` (`peak` is the strongest spawner's `{ id, level }`, or `null`; `units` how much stronger its units are, 0.25 for 25%; `grow` in Endless).
- A roll on offer is `[health %, damage %]`, with a third number 1 when the building comes as Aether, or `[health %, damage %, 0, trait id]` (with 1 in place of 0 for an Aether one, which only Ozrith is offered); `null` for a unique.
- A won mid-run boss gives an offer of kind `midboss`: `relics` (pick 1 first, as for an elite), then `buildings` holds `RUN_CFG.midboss.goldChoices` Gold buildings, ones you own included. `run.stats.midbossWon` counts the win. Its rule is `node.enemy.rule`, set in `makeMap` from its own enemy seed (no new random draw).
- Win, elite and loss offers carry `gained: { crowns, relic }` (what the battle just gave). An elite offer also carries `relics` (up to `RUN_CFG.eliteRelicChoices` ids, a placeholder 3): `pick(run, 'relic', i)` takes one and clears them (after the Thrown Gauntlet `relicPicks` lets you take two), and until then the offer's buildings can't be taken or skipped.
- A save from before 2026-12-23 can hold an offer with head starts, a counter and rerolls: `Run.upgradeSave` drops them and fills the offer up to `offerSize` buildings. `Run.skip` works only in phase `reward`.
- `Run.eventChoose` and `Run.upgradeNode` finish the node and go straight back to `map`. `Run.leave` is for leaving them without choosing, and for leaving a shop.
- Event fields: `keys` (pool keys that may be chosen) and, for `retag`, `tags` (the 14 tags). A retag tag must differ from the building's current one, and the Singing Spire's element can't be changed.
- `Run.battleSetup` returns `null` for a bad list of buildings (empty, a duplicate or unknown key, or not in phase `loadout`). It registers any variants it needs, so it works after a reload.
- `Run.finishBattle` sets phase `over` and `result` at the last boss (not in Endless) or on the last life; otherwise phase `reward` with the offer.
- Variant definitions have the id `base#-#Faction#Element`, then `#roll#copy#trait#v` as far as needed (`v`: it was in the Alchemist's Vat) (e.g. `h_fire#-#Orcs#Fire`, `h_fire#-#Humans#Fire#6_-3`; `copy` is 2 or more for a second one that is otherwise the same), and `base` = original id. Ids from before head starts (`base#A#...`, `base#B#...`) still resolve, to the same building with no upgrade; an old save's pool entry with `up` loads and the `up` is ignored.
- `Run.battleSetup` passes `opts.player.head = { battle id: levels }` and `Sim.place` adds it to the arrival level.
- Also: `Run.CFG()` (`RUN_CFG`), `Run.NAMES()` (shown names), `Run.upgradable(run)` -> pool keys that can be upgraded (all but perfect rolls and uniques; in Endless perfect ones too), `Run.entry(run, key)`, `Run.tagBonus(run)`.

**`sim.gd` hooks** (defaults leave the single battle exactly as before):
- `Sim.newBattle(playerIds, enemy, opts)`: `opts.player` and `opts.enemy` each take optional `{ tagBonus: { Humans: 1, ... }, rules, head, gold, income, towerHp, towerDmg, units, up, grow, startLevel, peak }`: relic and boss rules, levels a building arrives higher by, extra starting gold, extra income every round shown as "Bonus income", extra tower life and damage, stronger units, boons, Endless's growth, and the level its buildings and its strongest one arrive at. Beside them: `ai` (`{ delay, mistake }`), `twists` (ids), `coop` (the other players' sides), `sunder`, `echo`, `record`.
- `recount` adds `tagBonus` to the faction/element counts. `Sim.base_id(def)` is a variant's original building; the enemy opening check uses it.
- Upgrade paths: `Sim.upgrade(st, si, uid, path)` needs `'A'` or `'B'` for the level that reaches `CFG.pathLevel` (4); `Sim.choosePath(st, si, uid, path)` picks for a building that arrived that high; `Sim.needsPath(b, level)`, `Sim.pathVal(b)`, `Sim.bestPath(st, si, b)` (the enemy's best fit, also used by the bots). Both actions are logged (`['upgrade', uid, path]`, `['path', uid, path]`) so Echoes and co-op replay them; Echo snapshots carry the path as the 7th field of a building.

## Placeholders (not decisions)

In `RUN.RUN_CFG` in `godot/data/game_data.json`, or in `CFG` where a name says so; `docs/numbers.md` lists every one.

Difficulty: the goal is that the harness's smart bot wins 25% of solo Normal runs (Evan, 2026-12-26: "Keep it at 25%"; it was 45 to 50% until his "Yes, 20% stronger" of 2026-12-25). Last measured in the balance pass of 2026-12-26: 26% of 600 runs with `godot/bots/sims.gd`, 120 for nobody and for each of the four commanders there were then. The fights get harder step by step: won 68% of the time at the first stop, 63 and 66% at the two after it, 35% against the mid-run boss, 39 to 46% in ordinary fights after him and 71% against the last boss. Each step and what it measured is in `docs/design-decisions.md` ("Enemy retune", "Enemies 20% stronger", "Balance pass of 2026-12-26"); older win rates in the table are from their own dates. Echoes are hidden for now (Evan, 2026-12-22: `ON` in `godot/steam/echo_store.gd`), and `sims.gd` follows that switch, so these runs meet none. `echoes=true` puts the training Echoes on the battle stops the way the game does when they are on; in critic pass 14 (2026-12-22) that took the bot from 45 to 25% of runs won.

| Name | Value | What it does |
|---|---|---|
| `floorPlan` | battle, other, battle, mixed, **camp**, **midboss**, battle, other, battle, mixed, battle, **camp**, boss | Map floors bottom to top (13, Evan's, 2026-12-24; it was 17). 5 battle floors + the mid-run boss + the boss + up to 2 mixed floors give 7 to 9 battles on every path. Which four went is Claude's choice: one battle floor before the mid-run boss, two after it, and one floor of other stops after it; battles and other stops now take turns, so a dare always has a battle after it. A run saved on the longer map keeps it (`Run.planOf`). The mid-run boss (now floor 6, index 5) and the camp floor right below the boss are the owner's decision (2026-12-19, "Both"), as is the camp floor before the mid-run boss (2026-12-21, "add a rest site before the mid run boss"); the rest is a placeholder |
| `sideCamps` | 1 | Extra rest sites on one of act two's `other` or `mixed` floors, so every map has a path with 3 (Evan, 2026-12-21: "at least 3 rest sites") |
| `widthMin`, `widthMax` | 3, 4 | Nodes per floor (the mid-run boss, camp and boss floors have 1) |
| `midboss` | `modifier` "riven": his battle is a Split Lane battle (see Battle twists); pool 4 (one or two factions), delay 3, mistake 30%, no extra floors of advantage, at most 4 elements, opens with its strongest spawner, which arrives at level 2 (`peak` 1, `peakOpens`), the rest at level 1, units 40% stronger (`units`; 20% until 2026-12-26); +30 crowns on a win; prize pick of 3 relics then 3 Gold buildings | The mid-run boss's strength and prize (demo choices, tier word "mid-boss"). Eased in balance pass 3 (Evan, 2026-12-19: "Ease the ramp"; was pool 8, delay 1, mistake 5%, +2 floors), placeholders. A pool of 5 can't be used: a one-faction pick only fills 4 |
| `campLife` | 1 | Lives the camp gives back (never above `lives`) |
| camp floors and enemy strength | not counted | An enemy's floor number for its tower bonus, strongest-spawner level and stage skips camp floors, so the boss (floor index 12) is built as on floor 10: tower +1,300 life and +9.75 damage (10 + 3 steps of `advTowerHp` and `advTowerDmg`), strongest spawner at level 2 |
| `eliteFrom`, `eliteChance` | floor 2, 25% | First floor that can hold elites, counted from 0 (3 on the 17-floor map: on the shorter one that left 0.4 elites a map before the mid-run boss, from 1.3); chance a battle node is an elite (about 4 elites per map) |
| `mixedBattleChance` | 50% | Chance a node on a mixed floor is a battle |
| `otherWeights` | shop 4, event 3, upgrade 3 | Mix of non-battle nodes |
| `stages` | floor 0, then floors 1-3, early (pool 3, was 4 until the change after critic pass 13; delay 5, mistake 50%); 4-7 mid (to 10 on the 17-floor map; pool 6, delay 2, mistake 25%); 8+ late (pool 6, delay 2, mistake 20%) | Normal enemies by floor, counted from 0 without the camp floors (pool sizes are decided; the floors and dials are not). Balance pass 3 (Evan, 2026-12-19: "Ease the ramp"): mid enemies stay at level 1 to floor 10 (was 7); early and late dials looser (were 3 / 35% and 1 / 15%). `units` 0.2, 0.48, 0.43 and 0.49: 20% more health and damage in the first fight, 48% up to the mid-run boss, then 43 and 49% (0.2 and 0.35 until the balance pass of 2026-12-26, 0 and 0.15 until 2026-12-25; Evan, 2026-12-24: "The run was too easy", 2026-12-25: "Yes, 20% stronger") |
| `elite` | pool 8 (`early`: 6 before the mid-run boss), delay 1, mistake 5%, advantage +2 floors; `units` 0.25: 25% more health and damage (23% after the mid-run boss and 20% before him until 2026-12-26, 3 and 0 until 2026-12-25) | Elite enemies |
| `boss` | pool 8, delay 1, mistake 0%, advantage +3 floors | The boss |
| `firstHalfIncome` | -5 | Gold a round that enemies up to and with the mid-run boss earn less (Evan, 2026-12-23: "Weaken enemies"; Claude's number) |
| `advTowerHp`, `advTowerDmg` | 100, 0.75 per floor (were 150, 1; 100, 0.5 since balance pass 3, "Ease the ramp"; 0.75 with the stronger towers) | Tougher enemy tower: extra tower life and tower damage, times the floor number. The extra gold and income were removed by the owner after the seventh playtest. |
| enemy factions | 1 or 2 for pool 3 and 4, 2 for pool 6 and 8; at most 1 aura | How an enemy pool is rolled (`Run.makeEnemy`) |
| `startCrowns`, `startStock`, `startRerolls` | 200, 8, 1 | The starting shop: crowns to spend (leftovers come along into the run; with a commander it is their own number, `crowns` in `RUN.COMMANDERS`), buildings in stock, free rerolls |
| `winCrowns`, `eliteCrowns`, `lossCrowns` | 25, +30, 10 | Crowns for a normal win, extra for an elite win, for a loss |
| `skipValue` | 15 | Crowns for skipping a reward |
| `rerollBase`, `rerollStep` | 10, +5 | First reroll at a market, and the rise for each later one there; the next market starts at 10 again |
| `stages[].startLevel`, `boss.startLevel` | 1 everywhere | Level each enemy building arrives at (Evan, 2026-12-19: "Level 1 start"; late enemies and the boss were at 2) |
| `peakFrom`, `peakEvery` | 5, 9 (were 13, 2, then 6, 9 on the 17-floor map) | First floor (counted from 0, camp floors not counted) where the enemy's strongest spawner gains an extra level, and how many floors until the next (owner's decision). 5 is the first floor after the mid-run boss, and 9 is past the end of a run, so every enemy from there on, the last boss included, has it at level 2 (Evan, 2026-12-22, after critic pass 15: "Yes, make them tougher"). Before that only the last battle floor and the boss had it ("Ease the ramp", 2026-12-19) |
| `secondHalfPeak` | 0 (1 until the balance pass of 2026-12-26) | Levels on top of that for the strongest spawner of every ordinary and elite enemy after the mid-run boss, never the last boss. With 1 it arrived at level 3 (Evan, 2026-12-23, after critic pass 19: "Make them tougher") and ended many fights in two or three rounds; now it arrives at level 2 and stronger units (`stages[].units`) pay for it |
| `firstShopCheap` | 20 | Price of each cheap Bronze building in the first market of a run (owner's decision after the ninth playtest) |
| `CFG.loneN`, `CFG.loneEvery` | 1, 5 (every 3rd round until 2026-12-25) | Rule relics: Lone Banner extra units and how often (owner's decision; the numbers are placeholders) |
| `CFG.pennantStep` | 0.04 | Mixed Ranks Pennant: extra damage per kind of spawner placed (owner's decision: "Mixed Ranks Pennant"; placeholder) |
| `CFG.swarmN`, `CFG.swarmHp`, `CFG.lastStandAt`, `CFG.lastStandDmg` | 1, 0.5, 0.4, 1.9 (first 1, 0.6, 0.5, 2; balance pass 3, "Ease the ramp", softened both to 0.45 and 1.8, and balance pass 4 put a little back) | Boss rules: Swarm Lord's extra units and their health, Last Stand's tower-life line and damage (owner's decision: Swarm Lord and Last Stand, one rolled per run; the numbers are placeholders) |
| `CFG.gridW`, `CFG.gridH`, `CFG.gridStart`, `CFG.unlockPerRound` | 8, 8, 6, 3 | Build board size, the centred square open at the start, and tiles opened each round, ring by ring, so the board is full by round 11 (Evan: "maybe 1 extra row and 1 extra column", 2026-12-26; before that "Make the bases bigger", then "Have more of the grid open from the start"; the sizes are placeholders) |
| `CFG.stakesTiles`, `CFG.latticeReach` | 6, 2 | Rule relics: Surveyor's Stakes' extra opening tiles (placeholder), and how many tiles away Lattice Compass lets an aura reach (Evan: "Reach 2 tiles") |
| `firstShopDeals`, `firstShopRelic` | 2, 40 | Number of cheap buildings and the cheap relic's price in the first market |
| `firstShopOneDeal` | false | Owner's decision: all three deals can be bought. `true` would make taking one return the others to full price |
| `elite.peakOpens` | true | Elites after the mid-run boss open with their strongest spawner, the one that arrives a level higher (Evan, 2026-12-24, after critic pass 20: "Yes, make them tougher"). Other enemies open with a melee one and may never get to it |
| `elite.maxElements` | 4 | Most elements an elite's buildings use (owner's decision: few elements; the number is a placeholder) |
| `weights` | Bronze 6, Silver 3, Gold 1 | Rarity weights for the starting shop, normal wins and markets |
| `eliteWeights` | Bronze 1, Silver 3, Gold 3 | Rarity weights for elite wins (rarer buildings) |
| `shopBuildings`, `shopRelics` | 3, 2 | Items per shop (plus a place in the deck) |
| `price` | Bronze 40, Silver 60, Gold 90, Unique 60 | Shop building prices |
| `relicPrice` | 80 | Shop relic price |
| `sellPct` | 50% | Buy-back pays this share of the building's shop price |
| `eventUpgradeChance` | 50% | Of the events that are neither a dare nor the Hollow Star nor the Alchemist's Vat, the share that are upgrades (else tag change; always tag change if nothing can take one). How often one of those comes up instead: `eventWeights`, `RUN.STAR.weight`, `RUN.VAT.weight` |
| `upgradeRanks` | 2 | How many colours better, at least, an upgrade rolls a building's health and damage (Evan, 2026-12-24: "at a higher rarity") |
| `CFG.pathLevel`, `CFG.pathGrow` | level 4, +25% | The level that picks the path; after it, each level adds 25% of the path's number (paths with no number don't grow) |
| `uniqueChance`, `uniqueFrom`, `uniqueLate` | 67%, 2, 50% | A run's unique building (`Run.uniqueOf`, from the seed alone) and where it lies (`Run._hideUnique`): the first market or elite reward, or from floor 2 on (the first is 0) any battle's reward half the time, or the mid-run boss's. `run.unique` is the one offered; `offer.unique` and `shop.unique` are its place there. |
| `rollMax`, `rollSteps`, `rollRanks` | 25%, 8 steps each way, seven ranks | How far a building on offer rolls, in how many steps, and the ranks a roll earns. A run saved when rolls went to 40% keeps each roll's step, so its colour, at today's size (`run.rollMax` marks one that is up to date) |
| `aetherChance` | 1% | How often a building on offer comes as Aether. The offer's roll then holds a third number, 1; once owned, the copy's `element` is `Aether`. It is drawn from the run's own random state without moving it, so a seed's offers are otherwise the same |
| `traitChance`, `traitRank` | 1 in 6, Average | How often a building on offer comes with a trait, and the best colour it can then have (a trait or a high roll, never both; an upgrade may raise it later and leaves the trait). The offer's roll then holds a fourth thing, the trait's id; once owned it is the copy's `trait`. Drawn like Aether, so a seed offers the same buildings. Ozrith's buildings always have one, whatever they roll (see Commanders) |
| `tierFoe` | 10% damage, 5% health, half | What each difficulty tier adds to enemy units, and the share of it that counts before the mid-run boss; nothing at the last boss, in Endless or in co-op (Evan, 2026-12-26: "Yes, stronger each tier"; Claude's numbers) |

Run screens (Claude's choices):

- Only one solo run is saved (`user://save/run_save.json`, and Steam Cloud; co-op runs have files of their own, see "Saved co-op runs"); starting a new run while one is saved needs a second tap. A finished run is deleted from the save.
- On screen the pool is called the deck, and an upgrade shows the numbers it gives ("182 → 247"; the Oath of Three, which rolls later, "Rerolls to Great or better").
- Two acts on the screens: each boss shows its rule only when you click it on the map, and the mid-run boss is a dark keep with its name over it. The rest site has three choices (Rest, Upgrade, Market); Rest is greyed out with full lives, Upgrade when every roll is perfect (in Endless it goes on, with a starting level), and you can leave without choosing. Echoes, when they are on, never stand on the mid-run boss. Run history counts mid-run bosses beaten.
- Map look: the War Map, picked by Evan from three prototypes (2026-12-21, "War Map"): the whole run on one flat inked parchment, nearly one and a half screens wide (shorter with the run, Evan, 2026-12-24), that scrolls from left to right (Evan, 2026-12-23) and never moves by itself. It opens on the next stops; `godot/ui/tests/map_test.gd` checks the scrolling. `godot/ui/core/war_map.gd` draws it and finds the spot where a stop's pop-up hides the least of the road ahead; `godot/ui/screens/map.gd` is the screen; `godot/ui/core/stop_card.gd` is the pop-up. The painted sheet, keeps, trees and banner in `godot/ui/map/` come from `godot/ui/tools/map_sprites.gd` (renders the game's models) and then `godot/ui/tools/paint_map.py`. Roads: red walked, gold next, dashed ahead, faint out of reach.
- Scouting (the map's pop-up) shows the enemy's name, factions and tower life, and a boss's rule; the last boss also the Ashen Warlord's own damage and armor types (Evan, 2026-12-23: "Yes, show them"). An elite's says the relics a win gives (Evan, 2026-12-24: "Yes, add it"); a twist, a dare you accepted and a relic the enemy carries (Spoils of War) show there too, and in co-op the number of enemy bases and how much stronger their units are. No elements, floor, threat word or number of buildings (Evan, 2026-12-21).

## Co-op (`godot/run/coop.gd`, `godot/net/`)

The co-op decisions are in `docs/design-decisions.md` ("Co-op"). Everything below fills the gaps: placeholders and defaults Claude chose, not decisions.

| Placeholder or default | Value | What it does |
|---|---|---|
| `COOP_CFG.laneWiden` | 0.75 | Each extra player widens the lane by three quarters of its solo width: 1.75×, 2.5× and 3.25× for 2, 3 and 4 players (was 0.5) |
| `COOP_CFG.laneLengthen` | 8%, 15%, 22% (25%, 35%, 45% while solo's lane was 100 long) | How much longer than solo's the lane is with 2, 3 and 4 players: 130, 138 and 146 (were 125, 135 and 145). More than that brought long standoffs back (below, "Stronger towers and a longer lane") |
| `COOP_CFG.towerGrow` | 1 | The shared tower begins with one more plain tower's life (`CFG.towerHp`) for each extra player (Evan, 2026-12-23: "its base health multiplied by the number of players") |
| `COOP_CFG.foeTowerGrow` | 0 | The enemy's one tower has the same life as in solo |
| `COOP_CFG.foeStats` | 18%, 15%, 8% (7%, 6%, 5% until 2026-12-26, before every player's tower shot did full damage; 3%, 4%, 4% until 2026-12-25; 6%, 10%, 13% until the map got shorter; 2% for two until round 30 became the last) | More health and damage for the enemy's units with 2, 3 and 4 players, summoned ones too, but not the last boss himself (`SideState.edge`). The map's pop-up says it beside the number of enemy bases |
| `COOP_CFG.sunderFoe` | 8% | How much stronger still the enemy's units are on a Sundered Field; the map's pop-up adds it to `foeStats` |
| `COOP_CFG.chasmHalf` | 1.2 | Half the width of the chasm between two strips, in metres, where nobody walks |
| The shared tower's shots | One for each player, at their own target, each with a solo tower's full damage, upgrades and element | Evan, 2026-12-25 and 2026-12-26. When each comes varies a little (`gunStagger`, `gunWobble`). A missing player's shots go at the nearest enemy |
| The shared tower's element, with its first upgrade | Any player picks, the first pick stands | It counts as one more building of that element for every player's own bonuses |
| The shared tower's faction, at level 3 | Any player picks, the first pick stands, out of the factions anyone on the team brought | It counts as one more building of that faction for every player's own bonuses |
| Starting a round | Everyone taps Ready | The host's copy starts the round when every player still in the room is ready (picking a building up takes your Ready back); each partner's row under the gold shows a tick |
| The roll for the next stop | From the run's seed and the floor | The host's copy draws one of the votes, each as likely as the next, as soon as everyone has voted, and every player's view carries the draw. The same run with the same votes rolls the same |
| A missing player | The game pauses; the AI plays for them once everyone else agrees | See "A missing player" below |
| Rejoining | At any time while the run is on | See "A missing player" below. After the run, once someone has pressed Play again, the room's code lets anyone in for the next one |
| When the AI takes over or stops | One line for everyone in the run | "The AI is playing for Sam." and "Sam is back.": under the round for 7 seconds in a battle, clear of the fight, else as the usual notice |
| Play again | Each player's own press on the end screen | It goes back to the same room, with the same code and commanders picked as before. A tick stands by the names of those who pressed, and the button counts them, "Play again (1/3)". Nobody is pulled out of their end screen: the next run starts like the first, when everyone is ready, and the host starts it. The first press opens the room again: players who left lose their seat and new ones can join. A new seed; votes, speed, lives, crowns, relics and deck start over. The host leaving closes the room, and the others keep their end screen |
| Events | The same one for everyone, each choosing for their own deck | Evan, 2026-12-24: "In coop, all players should be given the same event when an event happens". The rest is Claude's choice. The event is one that every deck can take, else another is drawn: no Oath when someone has too few buildings, no free upgrade when someone has nothing left to raise, no Hollow Star or Alchemist's Vat when someone has no building (or no two) for it, no dare while someone still has one. Changing a faction or element fits any deck. That goes for the Challenge's dare too, as it does alone. A player who left holds none back. A dare counts only for those who accept it: they fight with three buildings, or against their own deck, and they alone win its prize, while the others fight as always. `Run.drawEvent` draws it with the host's numbers, `Run.eventFor` makes each player's own copy, `Coop._dealEvent` hands them out |
| Team dares | The Sundered Field: all accept, or nobody does | The idea is Evan's pick of four drafts (2026-12-24: "I like the sundered field"); the rules are Claude's. The lane is split into one strip for each player, held against one enemy base. The strips lie apart with a drop between every two, edged in the colours of the players beside it (Evan, 2026-12-26, asked whether it should get Split Lane's gaps: "Yes, add gaps there"); that is drawing only, as in Split Lane. Units never cross it, shoot over it or help over it: splash, auras, chains and pulls stop at it too. The towers stand behind all strips and shoot into every one. A strip that breaks through reaches the shared tower, so one weak strip is the team's problem. Accepting waits for the others (`event.yes`); it stands once everyone has accepted, and one no ends it for all, who are told whose it was (`view.coop.no`). A player who left goes along. The prize is one relic of three for each player (two of three on an elite), on top of the battle's own building |
| Normal or Endless | The host picks in the room | Everyone sees which. Endless in co-op is under "Endless" above; co-op has no difficulty tiers |
| Commanders | One for each player | Picked in the room (the one you led with last, or Magra, until you do); two players may pick the same. Passive, building and base are each player's own; the shared tower takes nobody's bonus and looks like a keep (`docs/tower.md`). The room passes the picks with its lobby messages (`llead`) |
| Saving | On the host's computer, after every stop | See "Saved co-op runs" below |
| Quitting a co-op battle | Leaves the room | There is no "counts as a loss" quit in co-op |
| Fast speed | By vote | ×1, ×2 or ×4: the most votes win, a tie goes to the slower one. Everyone starts on ×1 and a vote stands for the rest of the run (`docs/design-decisions.md`) |
| Extra enemy bases | One per extra player | Each gets its own enemy from the same stop's floor (`Run.makeEnemy`), all pushing the one enemy tower |
| Echoes | Off | Co-op stops never get an Echo, and co-op battles aren't recorded as Echoes |
| The mid-run boss | A battle like any other | One enemy base per player; its rule is on every base, as the boss's is |
| The camp | Each player's own choice | Like a shop or the Forge. A life back is the team's shared life: each player may take one while the team is below 3. The AI takes one for a missing player while the team is below 3, else it upgrades a building |
| Battle speed setting | Ignored | Every player sees the battle at the speed the team voted for |
| Another version of the game | Can't join | The guest's copy says which rules and numbers it has (`net_room.gd version()`), and the host turns a different one away: the two would fight different battles |
| Connection | Steam lobby with a room code, or the local network | Steam friends join by an invite that shows in their game, from the list of friends' rooms on the co-op screen, or by the 4-letter code, none of which needs Steam's overlay; "Local network" on the co-op screen (Direct IP in the code, UDP port 24642) is for LAN and when Steam is off |
| Lobby | Guests tap I'm ready | The host's Start run needs 2 to 4 players and every guest ready |
| Battles | Lockstep | Every copy fights the same battle on its own battle screen; the host orders every building action, round start and, in a fight, tower target, which each copy applies before the same tick; a guest never runs past the host. Each guest sends a fingerprint of every round; the host's result is the one the run uses |
| Battle speed | One speed for the team | Voted for in the fight. A copy that gets more than a second ahead of the slowest one runs slower until they meet again (`PACE_*` in `coop_session.gd`), down to a quarter of the speed. Only a missing player stops it. The pause menu doesn't hold a co-op battle |
| The vote | "on the map" | A player who hasn't voted yet reads as on the map during the vote |
| Player colours in battle | The decided ones | Gold, Teal, Violet, Rose (Colourblind-safe: Yellow, Green, Pink, White) under each player's units |

Last measured 2026-12-26, with the `foeStats` in the table above and nobody leading: teams of two won 24% of 80 runs, three 25% of 48 and four 20% of 40 (within 9, 12 and 12), about as many as alone, which is the aim. The measurements below, down to "Saved co-op runs", are dated records from before that: they aimed for 45 to 50%, and their win rates are not today's.

Co-op battles last about as long as solo ones (2026-12-23). Test runs without a commander (`sims.gd` with `players=N`; the first row alone under co-op's rules), before and after the lane and the tower grew with the team. Before: the lane half as wide again per extra player and no longer, the tower at 4000 life for any team:

| Players | Rounds in a battle, before | after | Battles over in 5 rounds or less, before | after | Runs won, before | after | Runs played, before and after |
|---|---|---|---|---|---|---|---|
| 1 | 12.3 | the same | 8% | the same | 47% | the same | 100 |
| 2 | 10.4 | 12.7 | 15% | 8% | 55% | 53% | 100, 60 |
| 3 | 9.6 | 12.8 | 19% | 6% | 56% | 67% | 48, 48 |
| 4 | 8.5 | 12.5 | 26% | 8% | 56% | 81% | 48, 48 |

- The team's tower alone (the old lane) only drew out the lost battles: 10.4 rounds with two, 9.3 with four. Most of the length comes from the longer lane: units meet after about 7 seconds instead of 5.
- With four players a lane 75% longer was too much: 15 rounds, every fifth battle 20 or more.
- The enemy's one tower kept solo's life, so bigger teams won more, until `foeStats` evened that out (below). Raising it with the team too (`foeTowerGrow` 1) was tried and is not in the game: with four 69% of 48 runs won and 15.6 rounds, with two 50% of 54 and 13.9; half as much with four (0.5), 75% of 36 and 14.0.

Stronger enemies for teams of three and four (2026-12-24), measured again on the version with the reach fix, tougher enemies after the mid-run boss, the Hook, the snares and towers at 40 gold a level:

| Players | More health and damage for enemy units (`foeStats`) | Runs won | Rounds in a battle | Runs played |
|---|---|---|---|---|
| 2 | none | 63% (±11) | 12.4 | 78 |
| 3 | 10% | 48% (±14) | 13.0 | 48 |
| 4 | 13% | 47% (±12) | 13.7 | 72 |

- With four, 10% left 58% of 48 won and 15% gave 41% of 66.
- With the deck of 8 and 6% for teams of two (2026-12-24, 72 runs each, ±12): two won 50% (12.8 rounds a battle), three 49% (13.2) and four 51% (14.4). Two without the 6% won 65% of 100 (`docs/deck.md`). A few battles never end: 3, 4 and 9 of them were still going at round 60, where the test stops.
- More gold for the enemy instead (10 a round for each base) hardly lowered the wins, 71% of 24 with three and with four, and made battles about 1.5 rounds longer (measured before those changes).

Set again for the 13-stop map (2026-12-24, on f56040b6, with a tower's faction, the new targeting, tougher elites and upgrades that reroll stats). Solo needed nothing: 48.4% of 405 runs won, 81 for each commander and for nobody (nobody 49, Magra 42, Ser Odrane 58, Ilvane 41, Hadrum 52; each within 11).

| Players | `foeStats` | Runs won | Rounds in a battle | Runs played |
|---|---|---|---|---|
| 2 | **2%** | 47% (±9) | 13.9 | 108 |
| 3 | 8% | 32% (±9) | 14.1 | 96 |
| 3 | **4%** | 50% (±10) | 13.4 | 96 |
| 4 | 7% | 45% (±12) | 13.6 | 69 |
| 4 | 6% | 41% (±10) | 13.8 | 96 |
| 4 | **4%** | 46% (±8) | 13.6 | 144 |

- With Split Lane as the mid-run boss (1e5dc2fd), 96 runs each: three players 50% (13.0 rounds) and four 51% (13.3), both within 10. Two players won 51% of 108 there, solo 48% of 400 (measured with Split Lane's merge).
- Before round 30 became the last (Evan's "Yes", 2026-12-24), about 1 co-op battle in 70 never ended (62 of 4,182; solo 4 of 9,072): still going at round 60, where the test stopped and counted it as won. Counted as lost, teams of two won 48%, three 49% and four 44% (47% with Split Lane); left out, about the same. Why: units stay on the lane between rounds, so whoever pushes ahead meets fresh enemies by the far tower while its own help comes from the other end. Overtime's damage only leaves fewer survivors to carry a lead over. On co-op's old lane, no longer than solo's, none of about 1,500 did it.
- Tried for four players, 72 runs each: rounds as much longer as the lane left 2 unfinished (60% won), only from round 8 on 1 (61%), 5% faster marching each overtime round 3 (58%). In the game now: a last round 30, won by the tower with the larger share of its health, which ends them all and keeps the win rates: four 49% of 96, three 56% of 72, two 55% of 96, solo 53% of 402.
- With round 30 as the last (484d0e2b), measured again. Two players needed 3%, the rest nothing:

| Players | `foeStats` | Runs won | Rounds in a battle | Battles that went to health after round 30 (won) | Runs played |
|---|---|---|---|---|---|
| 1 | **none** | 49% (±5) | 11.4 | 48 of 3,042 (33) | 405 |
| 1 | 1% | 45% (±5) | 11.4 | | 405 |
| 2 | 2% | 55% (±7) | 12.6 | | 204 |
| 2 | **3%** | 49% (±7) | 12.7 | 81 of 1,602 (45) | 210 |
| 3 | **4%** | 49% (±10) | 12.3 | 30 of 722 (23) | 96 |
| 3 | 5% | 45% (±10) | 12.3 | | 96 |
| 4 | **4%** | 49% (±10) | 12.7 | 37 of 730 (26) | 96 |

- Difficulty tiers 1 to 5, solo, nobody leading, 99 runs each: 52, 45, 33, 33 and 26% (each within 10).
- Armies built around one building from the start (`force=`), 99 runs each (within 10): Wraithspire 37%, the other six Gold spawners 27 to 40%, 35% together (Stonebreaker Gate 27%, Furnace Works 28% of 201); Stormcrow Rookery 50% of 300, the other ten Silver spawners 32 to 62%, 48% together (Mirrorworks lowest at 32%, Stormbow Lodge highest at 62%). So neither flyer needed a change.

Stronger towers and a longer lane (2026-12-24, Evan after playing: "Increase tower damage overall", "Increase the distance between towers or reduce movement speed and unit ranges"). Solo, nobody leading, on 88a3445 (before the smaller rolls), 60 runs each, about 450 battles. A standoff here is 11 rounds or more in a row in which neither tower is hurt; seconds are fighting time at ×1.

| Version | Rounds in a battle | Seconds | Standoffs | Went to round 30 | Tower's share of the damage in its reach |
|---|---|---|---|---|---|
| Before: lane 100, rounds 20 s, tower 30 | 12.2 | 238 | 10% | 3% | 36% |
| Lane 130 | 13.7 | 269 | 20% | 7% | 32% |
| Lane 130, rounds 26 s | 12.8 | 324 | 10% | 5% | 39% |
| Speeds and ranges a quarter lower | 15.1 | 295 | 27% | 10% | 28% |
| The same, rounds 26 s | 13.3 | 339 | 13% | 5% | 39% |
| Lane 120, speeds 10% and ranges 15% lower | 14.4 | 282 | 23% | 8% | 31% |
| Tower 45 alone | 14.0 | 275 | 13% | 4% | 43% |
| Tower 60 alone | 15.3 | 301 | 17% | 7% | 47% |
| Lane 130, 25 s, tower 60 | 16.1 | 397 | 20% | 9% | 49% |
| Lane 125, 28 s, tower 45 | 13.4 | 369 | 7% | 3% | 55% |
| **In the game: lane 120, 26 s, tower 45** (200 runs, 1,515 battles) | 13.1 | 333 | 9% | 3% | 53% |

- A longer lane, or slower units, with the old rounds: help comes too late, so whoever pushes ahead meets fresh enemies alone and the lines stand still. Longer rounds mend that: reinforcements overlap again, and a battle takes fewer rounds for the same seconds.
- Less tower health (3,400 or 3,200) did not make battles shorter, so it stays at 4,000.
- With two players a lane 25% longer than solo's new one gave 15.1 rounds, 22% standoffs and 12% to round 30 (before: 12.8, 13% and 6%). With 8% it is 13.6, 13% and 5%, so that is in the game (48 runs each, on the version with the smaller rolls).
- Whole runs on the version with the smaller rolls and the unique buildings (e058a4cb): 48% of 200 won alone (43% of 240 before), 13.8 rounds, 10% standoffs; teams of two 42% of 72 (28% of 120 before), 13.5 rounds, 13% standoffs. Four players, 24 runs: 38%, 12.9 rounds. Enemy strength was not retuned for it then; it was on 2026-12-25 and 26.
- In co-op a tower did less of the damage in its reach, 32% with two players and 19% with four, because it shot at one enemy at a time then. Since 2026-12-26 it shoots once for every player.

The Sundered Field (2026-12-24, on the version with 6% for two and the deck of 8): the same battle played twice by the same test team, once on the plain lane and once split with enemies 8% stronger.

| Players | Won, plain lane | Won, Sundered Field | Rounds, plain | Rounds, split | Battles |
|---|---|---|---|---|---|
| 2 | 77% | 69% | 13.0 | 9.5 | 86 |
| 3 | 87% | 69% | 12.1 | 7.5 | 85 |
| 4 | 80% | 64% | 12.9 | 7.0 | 59 |

- Splitting alone hardly changed how often teams won (two players 75% plain and 77% split, three 89 and 76, four 81 and 77), hence the 8%.
- The bots don't plan for their strip: each builds as always, and a partner can't cover a weakness. Real teams may find it harder or easier.

### Saved co-op runs (`godot/net/coop_saves.gd`)

Evan, 2026-12-24: "Allow coop games to be saved and resumed at a later date with the same people. Auto save after each encounter. The host should be the one who has the save". The rest is Claude's:

- **When:** when the whole team is done with a stop (a battle's rewards, a market, the Forge, a camp, an event, the starting shops), before the votes for the next one count, as a battle begins, and as it ends, with its rewards still to pick. So a lost battle stays lost, a battle left half way starts over, and any other stop left half way starts over from the map. Going on with the same battle is Evan's choice (2026-12-25, asked whether leaving a co-op fight should bring you back to that same fight: "Yes, same fight"): a losing fight can't be left for another road. It holds for every battle, both bosses and those with a Challenge's dare too, however the team stopped: by the menu, with the host's game closed or its computer off. The enemies, their numbers and the decks are the same; the buildings placed in it are gone. The co-op screen and the room say "Battle restarts" beside the floor, and the run opens in that battle. The save counts from the moment the vote is in, also when a friend had left at the stop before. A small "Saved" shows in the top bar. The menu tells the host where the team will go on before they leave.
- **Where:** one file for each run in the host's save folder (`save/coop/`), beside the solo run's. Not in Steam Cloud: an older copy from there could bring a lost battle back. A new run always gets a new file, and nothing ever replaces another run's. The file goes when the run is over. Deleting one asks twice.
- **What:** the whole co-op state in Godot's own binary encoding, so every number is exactly what it was, the state of every random draw too: the same offers, markets, events and map rolls come after a resume (`godot/tests/coop_save_test.gd` plays whole runs both ways). Speed votes begin at ×1 again.
- **The same people:** each player gets their own seat back, with their own deck and commander. Over Steam the Steam account decides, whatever the player's name or computer. On a local network it is a number the game keeps in its settings, then the Steam account if there is one, then the same name. Anyone else is told whose run it is.
- **Without a friend:** the run can start without someone once everyone who is there presses "Continue without Sam (1/2)"; somebody coming or going asks again. The host alone may do it too. The AI plays for the missing one, who can join later that evening or on another day. What the AI picks at the stop where it takes over isn't saved over the last save, so a team that stops there finds that friend's choices still open.
- **Where it opens:** a Steam room again (public if it was), or the local network when it was played there or Steam isn't running.
- **Other versions:** a run saved by another version of the game goes on if every building and commander in it still exists. A damaged file, or one that can't go on, says so and can only be deleted. `FORMAT` in the file is for changes of the file itself. An Endless run is 3, a save at the start of a battle 2, and all others are still written as 1: older versions open those, and say of the rest that a newer version saved them. Runs saved before 2026-12-25 go on as they were, from the map or their rewards.

### A missing player (`coop_session.gd`, `godot/run/ally_ai.gd`, `godot/ui/core/hold_panel.gd`)

Evan, 2026-12-24: "Ai will play for missing allies", "But the game should be paused automatically when a player disconnects and only replaced by Ai if the other players all agree to continue without waiting. If a player returns, the ai stops playing for them". The rest is Claude's:

- **Pause:** the run and the battle stand still on every copy, wherever they are. The panel says "Sam disconnected" or "Sam left", with Wait, Continue (1/2) and Menu. Leaving and closing the window tell the others at once. A lost connection shows after 5 seconds of silence (`net_room.gd QUIET`), and the panel goes by itself when they are heard again. While a battle loads, it takes 15 seconds.
- **Continue:** when everyone who is connected has pressed it. A second player going missing asks again. With one player left, their word is enough.
- **What the AI does:** in battle the enemy's own brain (`Sim.aiBuildOne`) builds their base as each round starts, with their buildings and their gold. Rewards: the building and the relic that fit their deck best. Markets: good buildings, a place in the deck for one, and relics that complete a bonus; it keeps the rest of the crowns. Forge and camp: upgrades their strongest building, or takes a life back for the team while one is missing. Events: free upgrades, a changed tag only when it completes a bonus, no challenge of its own; it goes along with a team challenge. In Endless it takes and buys boons. It never sells anything, leaves the shared tower to the others and has no vote for the next stop.
- **Coming back:** their game joins again by itself for a minute after a lost connection; later the co-op screen has "Rejoin Ash". Friends can also use the invite or the room code. Only the player whose seat it is gets in. They have control at once, in a battle from the next build phase: their copy plays the battle so far through at top speed from the host's list of actions, which gives the same battle, and joins the others where they are. If the team is still paused, it waits for that.
- **The host:** holds the run, so without the host it ends for everyone and can be resumed.

## Names Claude made up

Owner's standing rule: Claude names things and tells him.

- Run currency: **Crowns**.
- Tag relics: Lion Banner (Humans), Anvil Sigil (Dwarves), Silverleaf Circlet (Elves), Bloodtusk Totem (Orcs), Gravebound Phylactery (Undead), Infernal Brand (Demons), Primal Fang (Beastkin), Clockwork Heart (Automata), Ember Heart (Fire), Rime Shard (Frost), Thunder Horn (Storm), Stone Idol (Earth), Veil Mask (Shadow), Dawn Prism (Light).
- Rule relics: listed at the top of this file and in `docs/design-decisions.md`.
- Boss encounter: **The Ashen Warlord**.
- The co-op dare with the split lane: **The Sundered Field**.
- Starting shop: **The Quartermaster**. Shop: **Wayfarer's Market**. Upgrade node: **Forge**. The event stop whose dare the map names: **Challenge**. The enemy in The Glass Duel: **Your Reflection**.
- Events: tag change "Banner of Many Colours", "The Turncoat's Oath"; upgrade "The Wandering Smith", "Shrine of Tempering"; Aether "The Hollow Star"; traits "The Alchemist's Vat".
- Normal enemies (by first faction): Border Militia, Crown Levy (Humans); Deepdelve Clan, Ironbeard Hold (Dwarves); Glade Wardens, Moonshade Hunters (Elves); Bloodtusk Raiders, Skullcrag Horde (Orcs); Restless Barrow, Ashen Host (Undead); Brimstone Cult, Pit Legion (Demons); Thornhide Pack, Moonrun Herd (Beastkin); Rustwake Column, Brasswork Legion (Automata).
- Elites: Order of the Silver Lance (Humans), Runelord's Vanguard (Dwarves), Thornqueen's Court (Elves), Warchief Gorrak's Champions (Orcs), Lich-Captain's Guard (Undead), Archfiend's Chosen (Demons), Greatmane's Hunt (Beastkin), The Overseer's Guard (Automata).
- Co-op player colours (the colour rings): **Gold**, **Teal**, **Violet**, **Rose** for players 1 to 4. With the Colourblind-safe team colours they become **Yellow**, **Green**, **Pink** and **White** (Okabe-Ito colours, apart from the blue and orange teams), on that player's device only. The co-op screen is **Online Co-op**; codes are 4 letters with no I, L or O.
- Two acts (2026-12-19): the mid-run boss is **The Iron Regent**; the camp before the boss is **Camp** (its three choices read Rest, Upgrade and Market).
- Named where they are described: commanders, their buildings, boons, battle twists and dares above; relics, traits, difficulty tiers, boss rules and unique buildings in `docs/design-decisions.md`.
- Run screens: the start marker on the map was **Your camp** at first. Everything else on the run screens reuses the names above.

## Answered questions

Kept for the reasons behind the code; the decisions themselves are in `docs/design-decisions.md`.

- Losses pay a little (2026-12-17; 10 crowns is a placeholder), and the pool can be sold down to 1 building.
- Leaving or reloading during a battle counts as a loss (2026-12-17). Built: `battleSetup` marks `run.inBattle`; `Run.settleReload(run)` turns an unfinished battle in a saved run into a loss when the run is continued.
