# Run layer in the demo (branch `run-layer`)

The demo grows from one battle into a whole run. This file is the build plan, the list of placeholders, the names Claude made up, and the design questions still open. Nothing here is a design decision: the decisions are in `docs/design-decisions.md`.

## What the run does (from `docs/design-decisions.md`)

- Start: 3 starting picks, each a 1 of 3 building choice.
- Branching node map, one act, ending in a single boss. 8 to 10 battles per run, elites and the boss included.
- Before each battle: choose up to 6 buildings from your pool to bring. Base resets every battle; only the pool carries over.
- Normal battle win: ONE pick, from either a 1 of 3 building offer or a 1 of 3 upgrade offer for buildings you own. No relics.
- Elite win: a relic, a 1 of 3 building offer with rarer buildings, extra run currency.
- Any 1 of 3 reward can be skipped for run currency; any offer can be rerolled for run currency, each reroll of the same offer costing more than the last.
- Lives: 3, never regained. Losing a normal or elite battle costs a life and gives a 1 of 3 pick limited to Bronze buildings. Losing the boss ends the run whatever the lives.
- Boss win ends the run (account experience; no in-run reward).
- Shops: run currency. Sell buildings, relics and tower upgrades (permanent tower starting stats), not building upgrades. Buy buildings from your pool for run currency (shops are the only removal).
- Permanent building upgrades: random events and the dedicated upgrade node (one free upgrade per visit). An upgrade is version A or B of a building, locked for the run.
- Tag relics: twelve, one per faction and element, each counting as +1 building of its tag. Relics come only from elites and shops; no limit held.
- Tag-change events: pick one building and change its faction or its element to a tag you choose.
- Scouting: every visible battle node shows its battlefield modifier and the enemy's factions and elements (not its buildings).
- Enemies: preset themed pool per encounter; pool of 4 buildings early, 6 mid-run, 8 for elites and the boss. Harder through the run by smarter AI (reaction delay 2 to 3 rounds early, last round late; mistake rate falling), a stronger pool, an enemy economy advantage and a tougher enemy tower. Elites and the boss use the sharpest dials.
- Tower between battles: life and in-battle upgrades reset; shop upgrades raise its starting stats.

## Not built (undecided in detail; questions for the owner)

- Commanders (passive, unique building, tower change) and choosing one before a run.
- Difficulty tiers and their modifiers; account experience and unlocks.
- Battlefield modifiers (scouting shows "none yet").
- The boss's unique mechanics (the boss is an 8-building enemy with the sharpest dials and nothing else).
- Run-upgrade versions A and B for 30 of 36 buildings (Humans have drafted text only).
- Relics other than the twelve tag relics.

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
- `Run.pick(run, 'building', i)`; `Run.pick(run, 'upgrade', i, 'A'|'B')`.
- `Run.skip(run)`; `Run.reroll(run, 'buildings'|'upgrades')`.
- `Run.reachable(run)` -> [nodeId]; `Run.node(run, id)` -> node; `Run.travel(run, nodeId)` (battle nodes go to `loadout`).
- `Run.battleSetup(run, poolKeys)` -> `{ playerIds, enemy, opts }` for `Game.newBattle(playerIds, enemy, opts)` (up to 6 keys).
- `Run.finishBattle(run, won)` -> sets the next phase (`reward` or `over`).
- `Run.shopBuy(run, i)`, `Run.shopSell(run, poolKey)`, `Run.sellValue(run, poolKey)`.
- `Run.eventChoose(run, choice)` (retag: `{ key, tag }`; upgrade: `{ key, path }`).
- `Run.upgradeNode(run, poolKey, path)`.
- `Run.leave(run)`: leave a shop, event or upgrade node back to `map`.
- `Run.defFor(poolEntry)` -> the building definition used in battle (variants for upgrades and tag changes are registered in `Game.DEF`).
- `Run.RELICS`, `Run.describeRelic(id)`, `Run.describeUpgrade(poolEntry, path)` -> short text for cards.

## Placeholders (demo only, not decisions)

Filled in as they are built.

## Names Claude made up

Filled in as they are made up (owner's standing rule: Claude names things and tells him).

## Questions held for the owner

Filled in as they come up.
