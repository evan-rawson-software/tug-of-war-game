# Run layer in the demo

The demo grows from one battle into a whole run. This file is the build plan, the list of placeholders, the names Claude made up, and the design questions still open. Nothing here is a design decision: the decisions are in `docs/design-decisions.md`.

## What the run does (from `docs/design-decisions.md`)

- Start: 6 buildings offered at once, keep 4 (owner's decision after the seventh playtest). The first market has two cheap Bronze buildings and one cheap relic (owner's decision after the eighth playtest); you can buy all three deals (owner's decision: "All three").
- Branching node map, one act, ending in a single boss. 8 to 10 battles per run, elites and the boss included.
- Before each battle: choose up to 6 buildings from your pool to bring. Base resets every battle; only the pool carries over.
- Normal battle win: ONE pick, from either a 1 of 3 building offer or a 1 of 3 head-start offer for buildings you own. No relics.
- Elite win: a relic, a 1 of 3 building offer with rarer buildings, extra run currency.
- Any 1 of 3 reward can be skipped for run currency; any offer can be rerolled for run currency, each reroll of the same offer costing more than the last. The starting draft has one free reroll per run.
- Lives: 3, never regained. Losing a normal or elite battle costs a life and gives a 1 of 3 pick limited to Bronze buildings. Losing the boss ends the run whatever the lives.
- Boss win ends the run (account experience; no in-run reward).
- Shops: run currency. Sell buildings, relics and tower upgrades (permanent tower starting stats), not building upgrades. Buy buildings from your pool for run currency (shops are the only removal).
- Head starts (Evan, 2026-12-19, "Head start"; they replaced the run's versions A and B): upgrade picks on reward screens, upgrade events and the dedicated upgrade node (the Tempering Anvil, one per visit) make a pool building arrive one level higher in every battle for the rest of the run, as enemy buildings arrive upgraded. Picking the same building again stacks (placeholder, undecided). A building that arrives at level 4 or higher asks for its upgrade path when placed.
- Upgrade paths (Evan, 2026-12-19, "Pick in battle"): a building's 4th level in a battle picks path A or B for that battle; later levels also grow the path. The enemy picks the path that best fits its base. The paths are in `src/data.js` (`PATHS`) and `docs/building-roster.md`.
- Tag relics: twelve, one per faction and element, each counting as +1 building of its tag. Relics come only from elites and shops; no limit held.
- Tag-change events: pick one building and change its faction or its element to a tag you choose.
- Scouting: every visible battle node shows its battlefield modifier and the enemy's factions and elements (not its buildings).
- Enemies: preset themed pool per encounter; pool of 4 buildings early, 6 mid-run, 8 for elites and the boss. Harder through the run by smarter AI (reaction delay 2 to 3 rounds early, last round late; mistake rate falling), a stronger pool and a tougher enemy tower (no extra enemy gold or income: owner's decision after the seventh playtest). Elites and the boss use the sharpest dials.
- Tower between battles: life and in-battle upgrades reset; shop upgrades raise its starting stats.

## Not built (undecided in detail; questions for the owner)

- Commanders (passive, unique building, tower change) and choosing one before a run.
- Difficulty tiers and their modifiers; account experience and unlocks.
- Battlefield modifiers (scouting shows "none yet").
- The boss's unique mechanics (the boss is an 8-building enemy with the sharpest dials and nothing else).
- Relics other than the twelve tag relics. Five rule-changing relics were approved on 2026-12-18 and are being built (see `docs/design-decisions.md`).

## Code plan

- `src/run.js`: run rules, no DOM, works in node and the browser (global `Run`). Map, offers, rewards, shop, events, upgrade node, lives, run currency, enemy for each node, battle setup.
- `src/sim.js`: only small hooks through `newBattle(playerIds, enemy, opts)` (relic tag counts, tower starting stats, enemy advantages). Another branch changes this file, so keep the diff small.
- `src/run-ui.js` and `src/index.html`: run screens (title, draft, map, reward, shop, event, upgrade node, run end). `src/ui.js` keeps the battle screen and gains a run mode (loadout limited to the pool, report leads back to the run).
- `tests/run.js`: headless bot runs through whole runs.


### `Run` API (contract between `run.js` and the screens)

The run is one plain object, safe to `JSON.stringify` (the screens save it to `localStorage` after every step). Every function below mutates it in place and returns `true`/`false` (or the value named).

```
run = {
  v, seed, rng,                       // rng: a number state, not a closure
  phase,                              // 'start-pick' | 'map' | 'loadout' | 'reward' | 'shop' | 'event' | 'upgrade' | 'over'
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
node  = { id, floor, col, type: 'battle'|'elite'|'shop'|'event'|'upgrade'|'boss', next: [nodeId],
          enemy?: { name, factions, elements, pool, opening, seed, poolSize, modifier: null, tier } }
offer = { kind: 'start'|'win'|'elite'|'loss', step?, steps?,           // start: step 1..3 of 3
          buildings: [id], upgrades: [poolKey] (win only),
          rerollCost: { buildings, upgrades }, skipValue, canSkip }
```

Functions (global `Run` in the browser, `module.exports` in node):
- `Run.newRun(seed)` -> run in phase `start-pick`.
- `Run.pick(run, 'building', i)`; `Run.pick(run, 'upgrade', i)` (a head start for that pool building).
- `Run.skip(run)`; `Run.reroll(run, 'buildings'|'upgrades')`.
- `Run.reachable(run)` -> [nodeId]; `Run.node(run, id)` -> node; `Run.travel(run, nodeId)` (battle nodes go to `loadout`).
- `Run.battleSetup(run, poolKeys)` -> `{ playerIds, enemy, opts }` for `Game.newBattle(playerIds, enemy, opts)` (up to 6 keys).
- `Run.finishBattle(run, won)` -> sets the next phase (`reward` or `over`).
- `Run.shopBuy(run, i)`, `Run.shopSell(run, poolKey)`, `Run.sellValue(run, poolKey)`.
- `Run.eventChoose(run, choice)` (retag: `{ key, tag }`; upgrade: `{ key }`, a head start).
- `Run.upgradeNode(run, poolKey)` (a head start).
- `Run.leave(run)`: leave a shop, event or upgrade node back to `map`.
- `Run.defFor(poolEntry)` -> the building definition used in battle (variants for tag changes are registered in `Game.DEF`).
- `Run.RELICS`, `Run.describeRelic(id)`, `Run.describeHeadStart(poolEntry, extra)` -> short text for cards; `Run.headOf(poolEntry)` -> its head start in levels.

**As built (`src/run.js`), additions and clarifications to the contract above:**
- Load order in the page: `data.js`, `sim.js`, then `run.js`.
- Node ids are numbers. `Run.reachable` gives floor 0 before the first move and `[]` once the run is over.
- Extra run fields: `nextKey` (key counter), `stats.crownsEarned`.
- `node.enemy` also holds `ai` (`{ delay, mistake }`) and `adv` (`{ gold, income, towerHp, towerDmg }`). Scouting shows only `name`, `tier`, `factions`, `elements` and `modifier`; `pool` and `opening` are for the battle, not the screen.
- `offer.upgrades` is always present (`[]` unless `kind` is `win`). `offer.rerolls = { buildings, upgrades }` counts rerolls. Win, elite and loss offers carry `gained: { crowns, relic }` (what the battle just gave). An elite offer also carries `relics` (up to `RUN_CFG.eliteRelicChoices` ids, a placeholder 3): `pick(run, 'relic', i)` takes one and clears it, and until then the offer's buildings can't be taken or skipped.
- `Run.reroll` works on the start draft once per run for free (owner's decision: "Free reroll"); the start offer's `rerollCost.buildings` is 0, then `null` once used. It returns `false` when no different choice exists. `Run.skip` works only in phase `reward`.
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

| Name | Value | What it does |
|---|---|---|
| `floorPlan` | battle, battle, other, battle, mixed, battle, other, battle, mixed, battle, other, battle, boss | Map floors bottom to top. 7 battle floors + boss + up to 2 mixed floors give 8 to 10 battles on every path |
| `widthMin`, `widthMax` | 3, 4 | Nodes per floor (boss floor has 1) |
| `eliteFrom`, `eliteChance` | floor 3, 25% | First floor that can hold elites; chance a battle node is an elite (about 5 elites per map) |
| `mixedBattleChance` | 50% | Chance a node on a mixed floor is a battle |
| `otherWeights` | shop 4, event 3, upgrade 3 | Mix of non-battle nodes |
| `stages` | floors 0-3 early (pool 4, delay 3, mistake 35%); 4-7 mid (pool 6, delay 2, mistake 25%); 8+ late (pool 6, delay 1, mistake 15%) | Normal enemies by floor (pool sizes are decided; the floors and dials are not) |
| `elite` | pool 8, delay 1, mistake 5%, advantage +2 floors | Elite enemies |
| `boss` | pool 8, delay 1, mistake 0%, advantage +3 floors | The boss |
| `advTowerHp`, `advTowerDmg` | 150, 1 per floor | Tougher enemy tower: extra tower life and tower damage, times the floor number. The extra gold and income were removed by the owner after the seventh playtest. |
| enemy factions | 1 or 2 for pool 4, 2 for pool 6 and 8; at most 1 aura | How an enemy pool is rolled (spirit of `Game.rollEnemy`) |
| `startCrowns` | 0 | Crowns at the start |
| `winCrowns`, `eliteCrowns`, `lossCrowns` | 25, +30, 10 | Crowns for a normal win, extra for an elite win, for a loss |
| `skipValue` | 15 | Crowns for skipping a 1 of 3 |
| `rerollBase`, `rerollStep` | 10, +5 | First reroll of an offer, and the rise for each later reroll of it |
| `stages[].startLevel`, `boss.startLevel` | 1 early, 1 mid, 2 late, 2 boss | Level each enemy building arrives at (owner's decision: later enemies' buildings arrive upgraded; the levels are placeholders) |
| `peakFrom` | 10 (floor 11) | First floor where the enemy's strongest spawner gains its first extra level (owner's decision: +1 level every 2 floors, `peakEvery` 2; the start floor is a placeholder) |
| `firstShopCheap` | 20 | Price of each cheap Bronze building in the first market of a run (owner's decision after the ninth playtest) |
| `CFG.loneN`, `CFG.loneEvery` (data.js) | 1, 3 | Rule relics: Lone Banner extra units and how often (every 3rd round) (owner's decision: build the five rule relics; the numbers are placeholders) |
| `CFG.pennantStep` (data.js) | 0.04 | Mixed Ranks Pennant: extra damage per kind of spawner placed (owner's decision: "Mixed Ranks Pennant"; placeholder) |
| `CFG.swarmN`, `CFG.swarmHp`, `CFG.lastStandAt`, `CFG.lastStandDmg` (data.js) | 1, 0.6, 0.5, 2 | Boss rules: Swarm Lord's extra units and their health, Last Stand's tower-life line and damage (owner's decision: Swarm Lord and Last Stand, one rolled per run; the numbers are placeholders) |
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
- Map look: the run map is the 3D Campaign Diorama in `src/screens3d.js` (hand-painted look, a walking warband, pinch zoom), with fewer roads between stops (owner's decision, 2026-12-18). The flat fallback keeps simple drawn icons (crossed swords, skull, crown, coin bag, question mark, anvil). Its road numbers are placeholders.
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
| Battle speed setting | Ignored | Every player sees the battle at the host's normal speed |
| Connection | PeerJS, free public server | It only introduces the browsers; the game then runs host to players directly. A player silent for 15 seconds counts as gone |

## Names Claude made up

Owner's standing rule: Claude names things and tells him.

- Run currency: **Crowns**.
- Tag relics: Lion Banner (Humans), Anvil Sigil (Dwarves), Silverleaf Circlet (Elves), Bloodtusk Totem (Orcs), Gravebound Phylactery (Undead), Infernal Brand (Demons), Ember Heart (Fire), Rime Shard (Frost), Thunder Horn (Storm), Stone Idol (Earth), Veil Mask (Shadow), Dawn Prism (Light).
- Boss encounter: **The Ashen Warlord**.
- Shop: **Wayfarer's Market**. Upgrade node: **Tempering Anvil**.
- Events: tag change "Banner of Many Colours", "The Turncoat's Oath"; upgrade "The Wandering Smith", "Shrine of Tempering".
- Normal enemies (by first faction): Border Militia, Crown Levy (Humans); Deepdelve Clan, Ironbeard Hold (Dwarves); Glade Wardens, Moonshade Hunters (Elves); Bloodtusk Raiders, Skullcrag Horde (Orcs); Restless Barrow, Ashen Host (Undead); Brimstone Cult, Pit Legion (Demons).
- Elites: Order of the Silver Lance (Humans), Runelord's Vanguard (Dwarves), Thornqueen's Court (Elves), Warchief Gorrak's Champions (Orcs), Lich-Captain's Guard (Undead), Archfiend's Chosen (Demons).
- Co-op player colours (the colour rings): **Gold**, **Teal**, **Violet**, **Rose** for players 1 to 4. With the Colourblind-safe team colours they become **Yellow**, **Green**, **Pink** and **White** (Okabe-Ito colours, apart from the blue and orange teams), on that player's device only. The room screen is **Co-op**; codes are 4 letters with no I, L or O.
- Run screens: the start marker on the map is **Your camp**; the two tower shop upgrades are **Tower walls** (starting life) and **Tower arrows** (starting damage); the run end's log heading is **The road**. Everything else on the run screens reuses the names above from `run.js`.

## Questions held for the owner

1. Answered 2026-12-17, replaced 2026-12-19: the stand-in A/B run versions are gone; run upgrades now give head starts and the A/B choice moved into battle as upgrade paths (Evan: "Pick in battle", "Head start").
2. Answered 2026-12-17: losses pay a little (the owner's decision; 10 Crowns is a placeholder).
3. Answered 2026-12-17: the pool can be sold down to 1 building (the owner's decision, now in design-decisions.md).

Run screens:

- Answered 2026-12-17: reloading the page during a battle counts as a loss, like leaving (the owner's decision). Built: `battleSetup` marks `run.inBattle`; `Run.settleReload(run)` turns an unfinished battle in a saved run into a loss when the run is continued.
- Answered 2026-12-17: the whole map is visible from the start (the owner's decision, now in design-decisions.md).
