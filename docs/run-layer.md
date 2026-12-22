# Run layer in the demo

The demo grows from one battle into a whole run. This file is the build plan, the list of placeholders, the names Claude made up, and the design questions still open. Nothing here is a design decision: the decisions are in `docs/design-decisions.md`.

## What the run does (from `docs/design-decisions.md`)

- Start: 6 buildings offered at once, keep 4 (owner's decision after the seventh playtest). The first market has two cheap Bronze buildings and one cheap relic (owner's decision after the eighth playtest); you can buy all three deals (owner's decision: "All three").
- Branching node map in two acts (Evan, 2026-12-19: "Both"): a mid-run boss stands alone on floor 7, so every path meets it, and the last stop before each boss is a rest site (17 floors). 10 to 12 battles per run, elites, the mid-run boss and the boss included (Evan, 2026-12-19: "2 more" battle floors in act two).
- Mid-run boss: its own boss rule, rolled from the boss rules and never the final boss's. Beating it pays a relic plus a Gold building; losing it costs a life and gives the normal loss pick, like any battle before the boss.
- Rest sites (the last stop before each boss, plus one stop on an act two floor, `sideCamps`, so a path has 3): choose one of a life back (up to 3), a free head start (as at the Tempering Anvil, within the head-start cap), or a market.
- Before each battle: choose up to 6 buildings from your pool to bring. Base resets every battle; only the pool carries over.
- Normal battle win: ONE pick, from either a 1 of 3 building offer or a 1 of 3 head-start offer for buildings you own. No relics.
- Elite win: a relic, a 1 of 3 building offer with rarer buildings, extra run currency.
- Any 1 of 3 reward can be skipped for run currency; any offer can be rerolled for run currency, each reroll of the same offer costing more than the last. The starting shop has one free reroll per run.
- Lives: 3. A rest site can give one back (up to 3); nothing else does. Losing a normal, elite or mid-run boss battle costs a life and gives a 1 of 3 pick limited to Bronze buildings. Losing the boss ends the run whatever the lives.
- Boss win ends the run (account experience; no in-run reward).
- Shops: run currency. Sell buildings, relics and tower upgrades (permanent tower starting stats), not building upgrades. Buy buildings from your pool for run currency (shops are the only removal).
- Head starts (Evan, 2026-12-19, "Head start"; they replaced the run's versions A and B): upgrade picks on reward screens, upgrade events and the dedicated upgrade node (the Tempering Anvil, one per visit) make a pool building arrive one level higher in every battle for the rest of the run, as enemy buildings arrive upgraded. Picking the same building again stacks (placeholder, undecided). A building that arrives at level 4 or higher asks for its upgrade path when placed.
- Upgrade paths (Evan, 2026-12-19, "Pick in battle"): a building's 4th level in a battle picks path A or B for that battle; later levels also grow the path. The enemy picks the path that best fits its base. The paths are in `src/data.js` (`PATHS`) and `docs/building-roster.md`.
- Tag relics: twelve, one per faction and element, each counting as +1 building of its tag. Relics come only from elites, shops and the mid-run boss; no limit held.
- Tag-change events: pick one building and change its faction or its element to a tag you choose.
- Scouting: every battle node shows the enemy's name, factions and tower life (not its elements or buildings).
- Enemies: preset themed pool per encounter; pool of 4 buildings early, 6 mid-run, 8 for elites and the boss. Harder through the run by smarter AI (reaction delay 2 to 3 rounds early, last round late; mistake rate falling), a stronger pool and a tougher enemy tower (no extra enemy gold or income: owner's decision after the seventh playtest). Elites and the boss use the sharpest dials.
- Tower between battles: life and in-battle upgrades reset; shop upgrades raise its starting stats.

## Not built (undecided in detail; questions for the owner)

- Commanders (passive, unique building, tower change) and choosing one before a run.
- Difficulty tiers and their modifiers; account experience and unlocks.
- Battlefield modifiers (scouting shows "none yet").
- The boss's unique mechanics (the boss is an 8-building enemy with the sharpest dials and nothing else).
- Relics other than the twelve tag relics and the four rule-changing ones: Lattice Compass, Mixed Ranks Pennant, Skyhook Charm and Lone Banner (see `docs/design-decisions.md`).

## Code plan

- `src/run.js`: run rules, no DOM, works in node and the browser (global `Run`). Map, offers, rewards, shop, events, upgrade node, lives, run currency, enemy for each node, battle setup.
- `src/sim.js`: only small hooks through `newBattle(playerIds, enemy, opts)` (relic tag counts, tower starting stats, enemy advantages). Another branch changes this file, so keep the diff small.
- `src/run-ui.js` and `src/index.html`: run screens (title, starting shop, map, reward, shop, event, upgrade node, run end). `src/ui.js` keeps the battle screen and gains a run mode (loadout limited to the pool, report leads back to the run).
- `tests/run.js`: headless bot runs through whole runs.


### `Run` API (contract between `run.js` and the screens)

The run is one plain object, safe to `JSON.stringify` (the screens save it to `localStorage` after every step). Every function below mutates it in place and returns `true`/`false` (or the value named).

```
run = {
  v, seed, rng,                       // rng: a number state, not a closure
  phase,                              // 'start-shop' | 'map' | 'loadout' | 'reward' | 'shop' | 'event' | 'upgrade' | 'camp' | 'over'
  lives, crowns,                      // crowns: run currency (placeholder name)
  pool: [{ key, id, up, faction, element }],   // key unique per entry; id = base building id; up: null | 'A' | 'B'
  relics: [relicId],
  tower: { hp, dmg, bought },         // permanent starting-stat bonuses from shops
  map: { floors: [[node]] }, at, visited: [nodeId],
  offer,                              // see below, or null
  shop,                               // { items: [{ kind: 'building'|'relic'|'tower', id?, price, sold }] } or null
  event,                              // { kind: 'retag'|'upgrade', title, text, ... } or null
  battles: { won, lost }, result,     // result: null | 'won' | 'lost'
  log: [string]                       // short lines the screens can show ("Lost a life to ...")
}
node  = { id, floor, col, type: 'battle'|'elite'|'midboss'|'shop'|'event'|'upgrade'|'camp'|'boss', next: [nodeId],
          enemy?: { name, factions, elements, pool, opening, seed, poolSize, modifier: null, tier } }
offer = { kind: 'start'|'win'|'elite'|'midboss'|'loss', step?, steps?,  // start: step 1..3 of 3
          buildings: [id], upgrades: [poolKey] (win only),
          rerollCost: { buildings, upgrades }, skipValue, canSkip }
```

Functions (global `Run` in the browser, `module.exports` in node):
- `Run.newRun(seed)` -> run in phase `start-shop`, with `startCrowns` crowns and `run.shop = { start: true, rerolls, items }` (`startStock` buildings).
- The starting shop: `Run.shopBuy(run, i)`; `Run.shopReroll(run)` redraws the unsold wares while `run.shop.rerolls` is above 0; `Run.buyBlock(run, i)` -> why a ware can't be bought (`'sold'`, `'crowns'`, `'spawner'`) or `null`; `Run.canStart(run)`; `Run.leave(run)` begins the run (refused without a spawner) and sets crowns to 0; `Run.upgradeSave(run)` turns a save from the old draft into a fresh starting shop.
- `Run.pick(run, 'building', i)`; `Run.pick(run, 'upgrade', i)` (a head start for that pool building).
- `Run.skip(run)`; `Run.reroll(run, 'buildings'|'upgrades')`.
- `Run.reachable(run)` -> [nodeId]; `Run.node(run, id)` -> node; `Run.travel(run, nodeId)` (battle nodes go to `loadout`).
- `Run.battleSetup(run, poolKeys)` -> `{ playerIds, enemy, opts }` for `Game.newBattle(playerIds, enemy, opts)` (up to 6 keys).
- `Run.finishBattle(run, won)` -> sets the next phase (`reward` or `over`).
- `Run.shopBuy(run, i)`, `Run.shopSell(run, poolKey)`, `Run.sellValue(run, poolKey)`.
- `Run.eventChoose(run, choice)` (retag: `{ key, tag }`; upgrade: `{ key }`, a head start).
- `Run.upgradeNode(run, poolKey)` (a head start).
- `Run.campChoose(run, 'life'|'head'|'shop', poolKey?)` at the camp (phase `camp`): `'life'` gives a life back (refused when lives are full), `'head'` a head start for `poolKey` (refused past `headMax`), both back to `map`; `'shop'` opens a market (phase `shop`, `run.shop.camp` true), and leaving it goes to `map`. `Run.campOptions(run)` -> `{ life, head, shop }`, which can be chosen now.
- `Run.leave(run)`: leave a shop, event, upgrade node or the camp back to `map`.
- `Run.isFight(node)`: battle, elite, mid-run boss or boss.
- `Run.defFor(poolEntry)` -> the building definition used in battle (variants for tag changes are registered in `Game.DEF`).
- `Run.RELICS`, `Run.describeRelic(id)`, `Run.describeHeadStart(poolEntry, extra)` -> short text for cards; `Run.headOf(poolEntry)` -> its head start in levels.

**As built (`src/run.js`), additions and clarifications to the contract above:**
- Load order in the page: `data.js`, `sim.js`, then `run.js`.
- Node ids are numbers. `Run.reachable` gives floor 0 before the first move and `[]` once the run is over.
- Extra run fields: `nextKey` (key counter), `stats.crownsEarned`.
- `node.enemy` also holds `ai` (`{ delay, mistake }`) and `adv` (`{ gold, income, towerHp, towerDmg }`). Scouting shows only `name`, `tier`, `factions`, `elements` and `modifier`; `pool` and `opening` are for the battle, not the screen.
- A won mid-run boss gives an offer of kind `midboss`: `relics` (pick 1 first, as for an elite), then `buildings` holds up to `RUN_CFG.midboss.goldChoices` Gold buildings you don't own (fewer if fewer are left, none if you own them all: skip for crowns). `run.stats.midbossWon` counts the win. Its rule is `node.enemy.rule`, set in `makeMap` from its own enemy seed (no new random draw).
- `offer.upgrades` is always present (`[]` unless `kind` is `win`). `offer.rerolls = { buildings, upgrades }` counts rerolls. Win, elite and loss offers carry `gained: { crowns, relic }` (what the battle just gave). An elite offer also carries `relics` (up to `RUN_CFG.eliteRelicChoices` ids, a placeholder 3): `pick(run, 'relic', i)` takes one and clears it, and until then the offer's buildings can't be taken or skipped.
- `Run.reroll` returns `false` when no different choice exists. `Run.skip` works only in phase `reward`.
- `Run.eventChoose` and `Run.upgradeNode` finish the node and go straight back to `map`. `Run.leave` is for leaving them without choosing, and for leaving a shop.
- Event fields: `keys` (pool keys that may be chosen) and, for `retag`, `tags` (the 12 tags). A retag tag must differ from the building's current one.
- Shop tower items: `{ kind: 'tower', id: 'hp'|'dmg', amount, price, sold }`; buying one raises the price of the other.
- `Run.battleSetup` returns `null` for a bad loadout (empty, more than 6, a duplicate or unknown key, or not in phase `loadout`). It registers any variants it needs, so it works after a reload.
- `Run.finishBattle` sets phase `over` and `result` on a boss fight or the last life; otherwise phase `reward` with the offer.
- Variant definitions (tag changes): id `base#-#Faction#Element` (e.g. `h_fire#-#Orcs#Fire`), `base` = original id. Ids from before head starts (`base#A#...`, `base#B#...`) still resolve, to the same building with no upgrade; an old save's pool entry with `up` loads and the `up` is ignored.
- Pool entries: `{ key, id, head, faction, element }`; `head` is the head start in levels. `Run.battleSetup` passes `opts.player.head = { battle id: levels }` and `Game.place` adds it to the arrival level.
- Extra exports: `Run.RUN_CFG`, `Run.NAMES` (shown names), `Run.upgradable(run)` -> pool keys that can take a head start (all of them while `headStack` is on), `Run.entry(run, key)`, `Run.tagBonus(run)`.

**sim.js hooks** (defaults leave the single battle exactly as before):
- `Game.newBattle(playerIds, enemy, { ai, player, enemy })`: `player` and `enemy` each take optional `{ tagBonus: { Humans: 1, ... }, gold, income, towerHp, towerDmg }` (extra starting gold, extra income every round shown as "Bonus income", extra tower life and damage).
- `recount` adds `tagBonus` to the faction/element counts. The enemy opening check uses `def.base || def.id`.
- Upgrade paths: `Game.upgrade(st, side, uid, path)` needs `'A'` or `'B'` for the level that reaches `CFG.pathLevel` (4); `Game.choosePath(st, side, uid, path)` picks for a building that arrived that high; `Game.needsPath(b, level)`, `Game.pathVal(b)`, `Game.bestPath(st, side, b)` (the enemy's best fit, also used by the bots). Both actions are logged (`['upgrade', uid, path]`, `['path', uid, path]`) so Echoes and co-op replay them; Echo snapshots carry the path as the 7th field of a building.

## Placeholders (demo only, not decisions)

All in `RUN_CFG` at the top of `src/run.js`.

Difficulty (balance pass 3, 2026-12-19, after Evan's "Ease the ramp"): the enemy numbers below (`stages`, `midboss`, `peakFrom`, `advTowerHp`/`advTowerDmg` and the two boss rules) were set so the harness's smart bot wins 47.5% of whole runs (1,000 runs, seeds 1-1000; it was 19.9%). Battles won by tier: early 76%, mid 90%, late 81%, elite 76%, mid-run boss 77%, boss 70% when reached (reached in 68% of runs; Last Stand 73%, Swarm Lord 68%). A bot that stacks every head start on one spawner wins 57.9%. The first floors stay harder than the mid floors for the bot whatever the early dials (even an enemy that never reads the player's army and errs 90% of the time is beaten only about 71% on the first floor), so the early tier is set as loose as it goes.

| Name | Value | What it does |
|---|---|---|
| `floorPlan` | battle, battle, other, battle, mixed, **camp**, **midboss**, other, battle, battle, mixed, battle, other, battle, battle, **camp**, boss | Map floors bottom to top (17). 8 battle floors + the mid-run boss + the boss + up to 2 mixed floors give 10 to 12 battles on every path. The two extra battle floors in act two are Evan's (2026-12-19, "2 more"). The mid-run boss (now floor 7, index 6) and the camp floor right below the boss are the owner's decision (2026-12-19, "Both"), as is the camp floor before the mid-run boss (2026-12-21, "add a rest site before the mid run boss"); the rest is a placeholder |
| `widthMin`, `widthMax` | 3, 4 | Nodes per floor (the mid-run boss, camp and boss floors have 1) |
| `midboss` | pool 4 (one or two factions), delay 3, mistake 30%, no extra floors of advantage, at most 4 elements, arrives at its stage's level (mid: 1); +30 crowns on a win; prize pick of 3 relics then 3 Gold buildings | The mid-run boss's strength and prize (demo choices, tier word "mid-boss"). Eased in balance pass 3 (Evan, 2026-12-19: "Ease the ramp"; was pool 8, delay 1, mistake 5%, +2 floors), placeholders. A pool of 5 can't be used: a one-faction pick only fills 4 |
| `campLife` | 1 | Lives the camp gives back (never above `lives`) |
| camp floors and enemy strength | not counted | An enemy's floor number for its tower bonus, strongest-spawner level and stage skips camp floors, so the boss (floor index 15) is built as on floor 14: tower +1,700 life and +8.5 damage (14 + 3 steps), strongest spawner at level 3 (balance pass 3 numbers) |
| `eliteFrom`, `eliteChance` | floor 3, 25% | First floor that can hold elites; chance a battle node is an elite (about 5 elites per map) |
| `mixedBattleChance` | 50% | Chance a node on a mixed floor is a battle |
| `otherWeights` | shop 4, event 3, upgrade 3 | Mix of non-battle nodes |
| `stages` | floors 0-3 early (pool 4, delay 5, mistake 50%); 4-10 mid (pool 6, delay 2, mistake 25%); 11+ late (pool 6, delay 2, mistake 20%) | Normal enemies by floor (pool sizes are decided; the floors and dials are not). Balance pass 3 (Evan, 2026-12-19: "Ease the ramp"): mid enemies stay at level 1 to floor 10 (was 7); early and late dials looser (were 3 / 35% and 1 / 15%) |
| `elite` | pool 8, delay 1, mistake 5%, advantage +2 floors | Elite enemies |
| `boss` | pool 8, delay 1, mistake 0%, advantage +3 floors | The boss |
| `advTowerHp`, `advTowerDmg` | 100, 0.5 per floor (were 150, 1; balance pass 3, "Ease the ramp") | Tougher enemy tower: extra tower life and tower damage, times the floor number. The extra gold and income were removed by the owner after the seventh playtest. |
| enemy factions | 1 or 2 for pool 4, 2 for pool 6 and 8; at most 1 aura | How an enemy pool is rolled (spirit of `Game.rollEnemy`) |
| `startCrowns`, `startStock`, `startRerolls` | 160, 8, 1 | The starting shop: crowns to spend (leftovers are lost when the run begins), buildings in stock, free rerolls |
| `winCrowns`, `eliteCrowns`, `lossCrowns` | 25, +30, 10 | Crowns for a normal win, extra for an elite win, for a loss |
| `skipValue` | 15 | Crowns for skipping a 1 of 3 |
| `rerollBase`, `rerollStep` | 10, +5 | First reroll of an offer, and the rise for each later reroll of it |
| `stages[].startLevel`, `boss.startLevel` | 1 early, 1 mid, 2 late, 2 boss | Level each enemy building arrives at (owner's decision: later enemies' buildings arrive upgraded; the levels are placeholders) |
| `peakFrom` | 14 (the boss's floor; was 10) | First floor (camp floors not counted) where the enemy's strongest spawner gains its first extra level (owner's decision: +1 level every 2 floors, `peakEvery` 2; the start floor is a placeholder). Since balance pass 3 (Evan, 2026-12-19: "Ease the ramp": it starts levelling later) only the boss's strongest spawner is one level up |
| `firstShopCheap` | 20 | Price of each cheap Bronze building in the first market of a run (owner's decision after the ninth playtest) |
| `CFG.loneN`, `CFG.loneEvery` (data.js) | 1, 3 | Rule relics: Lone Banner extra units and how often (every 3rd round) (owner's decision; the numbers are placeholders) |
| `CFG.pennantStep` (data.js) | 0.04 | Mixed Ranks Pennant: extra damage per kind of spawner placed (owner's decision: "Mixed Ranks Pennant"; placeholder) |
| `CFG.swarmN`, `CFG.swarmHp`, `CFG.lastStandAt`, `CFG.lastStandDmg` (data.js) | 1, 0.45, 0.4, 1.8 (were 1, 0.6, 0.5, 2; balance pass 3, "Ease the ramp": both hit softer) | Boss rules: Swarm Lord's extra units and their health, Last Stand's tower-life line and damage (owner's decision: Swarm Lord and Last Stand, one rolled per run; the numbers are placeholders) |
| `CFG.gridW`, `CFG.gridH`, `CFG.gridStart`, `CFG.unlockPerRound` (data.js) | 7, 7, 5, 2 | Build board size, the centred square open at the start, and tiles opened each round, ring by ring (owner's decision 2026-12-18: bigger bases; was 5, 5, 3, 2; the sizes are placeholders; 3 a round lowered smart-bot run wins from 46% to 42%, so it stays at 2) |
| `firstShopDeals`, `firstShopRelic` | 2, 40 | Number of cheap buildings and the cheap relic's price in the first market |
| `firstShopOneDeal` | false | Owner's decision: all three deals can be bought. `true` would make taking one return the others to full price |
| `elite.maxElements` | 4 | Most elements an elite's buildings use (owner's decision: few elements; the number is a placeholder) |
| `weights` | Bronze 6, Silver 3, Gold 1 | Rarity weights for start picks, normal wins and shops |
| `eliteWeights` | Bronze 1, Silver 3, Gold 3 | Rarity weights for elite wins (rarer buildings) |
| `shopBuildings`, `shopRelics` | 3, 2 | Items per shop (plus 2 tower upgrades) |
| `price` | Bronze 40, Silver 60, Gold 90 | Shop building prices |
| `relicPrice` | 80 | Shop relic price |
| `sellPct` | 50% | Buy-back pays this share of the building's shop price |
| `towerPrice`, `towerPriceStep` | 50, +25 | Tower upgrade price, rising with each one bought in the run |
| `towerHp`, `towerDmg` | +400, +5 | Permanent tower starting life / damage per purchase |
| `eventUpgradeChance` | 50% | Share of events that are head-start events (else tag change; always tag change if nothing can take one) |
| `headStep`, `headStack` | 1 level, on | A head start adds 1 level; picking the same building again stacks (undecided, placeholder) |
| `CFG.pathLevel`, `CFG.pathGrow` | level 4, +25% | The level that picks the path; after it, each level adds 25% of the path's number (paths with no number don't grow) |
| offers exclude owned buildings | | A 1 of 3 or shop never shows a building already in the pool (one entry per building) |

Run screens (`src/run-ui.js`, `src/ui.js`), demo only:

- Only one run is saved (`localStorage`, key `tugofwar.run.v1`); starting a new run while one is saved needs a second tap. A finished run is deleted from the save.
- The loadout preselects the buildings you brought last time (key `tugofwar.loadout.v1`), if they are still in the pool.
- A head start shows as a "Head start +N" chip on the pool and a "Lv N" chip on the loadout shelf; a head-start card shows the level it will arrive at and both upgrade paths.
- Two acts on the screens (demo choices): the map shows the mid-run boss's rule and the boss's rule from the start (full text in each scout) until you pass the mid-run boss; its scout also says its prize. The mid-run boss is a dark keep with its name over it; the camp is two tents round a fire (flat map: a keep and a tent with a flame). The camp screen has three cards (Rest, Temper, Trade); Rest is greyed out with full lives, Temper when no building can take a head start; you can also leave without choosing. Echoes never stand on the mid-run boss (always the AI, like the boss). Run history counts mid-run bosses beaten.
- Map look (Godot): the War Map, picked by Evan from three prototypes (2026-12-21, "War Map"): the whole run on one flat inked parchment, left to right, nothing scrolling and nothing moving by itself. `godot/ui/core/war_map.gd` draws it and finds the spot where a stop's pop-up hides the least of the road ahead; `godot/ui/screens/map.gd` is the screen; `godot/ui/core/stop_card.gd` is the pop-up. The painted sheet, keeps, trees and banner in `godot/ui/map/` come from `godot/ui/tools/map_sprites.gd` (renders the game's models) and then `godot/ui/tools/paint_map.py`. Roads: red walked, gold next, dashed ahead, faint out of reach. The browser demo still draws the older 3D map in `src/screens3d.js`, without the moving arrows, until a Godot web build replaces it.
- Scouting shows the enemy's threat as `run.js`'s tier word (early, mid, late, elite, boss), the enemy tower's life, how many kinds of building it brings and the level of its strongest spawner (owner's decisions); battlefield modifier shows "none yet (not built)".
- The run end screen says account experience and unlocks are not built.

## Co-op in the demo (`src/coop.js`, `src/net.js`)

The co-op decisions are in `docs/design-decisions.md` ("Co-op"). Everything below is how the demo fills the gaps: placeholders and defaults Claude chose, not decisions.

| Placeholder or default | Value | What it does |
|---|---|---|
| `COOP_CFG.laneWiden` (`src/data.js`) | 0.5 | Each extra player widens the lane by half its solo width (2 players 1.5×, 4 players 2.5×) |
| Starting a round | Everyone taps Ready | The host's page starts the round when every player still in the room is ready |
| Ties in the vote | Host's pick, else the lowest stop | When the host's stop is not among the tied ones, the first tied stop on the map wins |
| A player who leaves | Plays on by itself | Their base keeps its buildings and units; at run steps they take the first reward, leave shops and events, vote with the host and bring their first six buildings |
| Rejoining | Not possible | A player who leaves can't come back into that run |
| Saving | None | A co-op run lives on the host's page: closing it ends the run for everyone; nothing is saved |
| Quitting a co-op battle | Leaves the room | There is no "counts as a loss" quit in co-op |
| Fast speed | Off | The x2 button is hidden in co-op battles |
| Extra enemy bases | One per extra player | Each gets its own enemy from the same stop's floor (`Run.makeEnemy`), all pushing the one enemy tower |
| Echoes | Off | Co-op stops never get an Echo, and co-op battles aren't recorded as Echoes |
| The mid-run boss | A battle like any other | One enemy base per player; its rule is on every base, as the boss's is |
| The camp | Each player's own choice | Like a shop or the Tempering Anvil. A life back is the team's shared life: each player may take one while the team is below 3. A player who left takes nothing (leaves the camp) |
| Battle speed setting | Ignored | Every player sees the battle at the host's normal speed |
| Connection | PeerJS, free public server | It only introduces the browsers; the game then runs host to players directly. A player silent for 15 seconds counts as gone |

### Co-op in the Godot port (`godot/run/coop.gd`, `godot/net/`)

The co-op run is a line-by-line port of `src/coop.js` (checked by `tests/parity/coop-compare.sh`). Where the port
differs from the demo, or had to fill a gap, it chose (defaults, not decisions):

| Default | Value | What it does |
|---|---|---|
| Connection | Steam lobby with a room code, or Direct IP | Steam friends join by invite, the friends list or the 4-letter code; Direct IP (UDP port 24642) is for LAN and when Steam is off |
| Lobby | Guests tap I'm ready | The host's Start the run needs 2 to 4 players and every guest ready (the demo let the host start at once) |
| Battles | Lockstep | Every copy fights the same battle on its own battle screen; the host orders every building action and round start (the demo streams unit positions to the guests instead). Each guest sends a fingerprint of every round; the host's result is the one the run uses |
| Battle speed | One speed | No ×2/×4 and the Battle speed setting is ignored in co-op, as in the demo; the pause menu doesn't hold a co-op battle |
| The vote | "on the map" | A player who hasn't voted yet reads as on the map during the vote (the demo said "at their stop") |
| Player colours in battle | The decided ones | Gold, Teal, Violet, Rose (Colourblind-safe: Yellow, Green, Pink, White) under each player's units |

## Names Claude made up

Owner's standing rule: Claude names things and tells him.

- Run currency: **Crowns**.
- Tag relics: Lion Banner (Humans), Anvil Sigil (Dwarves), Silverleaf Circlet (Elves), Bloodtusk Totem (Orcs), Gravebound Phylactery (Undead), Infernal Brand (Demons), Primal Fang (Beastkin), Clockwork Heart (Automata), Ember Heart (Fire), Rime Shard (Frost), Thunder Horn (Storm), Stone Idol (Earth), Veil Mask (Shadow), Dawn Prism (Light).
- Boss encounter: **The Ashen Warlord**.
- Shop: **Wayfarer's Market**. Upgrade node: **Tempering Anvil**.
- Events: tag change "Banner of Many Colours", "The Turncoat's Oath"; upgrade "The Wandering Smith", "Shrine of Tempering".
- Normal enemies (by first faction): Border Militia, Crown Levy (Humans); Deepdelve Clan, Ironbeard Hold (Dwarves); Glade Wardens, Moonshade Hunters (Elves); Bloodtusk Raiders, Skullcrag Horde (Orcs); Restless Barrow, Ashen Host (Undead); Brimstone Cult, Pit Legion (Demons); Thornhide Pack, Moonrun Herd (Beastkin); Rustwake Column, Brasswork Legion (Automata).
- Elites: Order of the Silver Lance (Humans), Runelord's Vanguard (Dwarves), Thornqueen's Court (Elves), Warchief Gorrak's Champions (Orcs), Lich-Captain's Guard (Undead), Archfiend's Chosen (Demons), Greatmane's Hunt (Beastkin), The Overseer's Guard (Automata).
- Co-op player colours (the colour rings): **Gold**, **Teal**, **Violet**, **Rose** for players 1 to 4. With the Colourblind-safe team colours they become **Yellow**, **Green**, **Pink** and **White** (Okabe-Ito colours, apart from the blue and orange teams), on that player's device only. The room screen is **Co-op**; codes are 4 letters with no I, L or O.
- Two acts (2026-12-19): the mid-run boss is **The Iron Regent**; the camp before the boss is **Vigil Fire** (its three choices read Rest, Temper and Trade).
- Run screens: the start marker on the map is **Your camp**; the two tower shop upgrades are **Tower walls** (starting life) and **Tower arrows** (starting damage); the run end's log heading is **The road**. Everything else on the run screens reuses the names above from `run.js`.

## Questions held for the owner

1. Answered 2026-12-17, replaced 2026-12-19: the stand-in A/B run versions are gone; run upgrades now give head starts and the A/B choice moved into battle as upgrade paths (Evan: "Pick in battle", "Head start").
2. Answered 2026-12-17: losses pay a little (the owner's decision; 10 Crowns is a placeholder).
3. Answered 2026-12-17: the pool can be sold down to 1 building (the owner's decision, now in design-decisions.md).

Run screens:

- Answered 2026-12-17: reloading the page during a battle counts as a loss, like leaving (the owner's decision). Built: `battleSetup` marks `run.inBattle`; `Run.settleReload(run)` turns an unfinished battle in a saved run into a loss when the run is continued.
- Answered 2026-12-17: the whole map is visible from the start (the owner's decision, now in design-decisions.md).
