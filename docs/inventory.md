# The inventory

A grid that holds every building copy you own, each in its real shape (Evan, 2026-12-21: "I want you to build a new
inventory that is a grid itself"). It starts small ("Limited space") and more room is bought at markets ("Buy it at
markets", 2026-12-22). Everything in it comes to every battle ("No limit").

## Rules (`godot/run/bag.gd`)

- The grid is 10 by 6. A 6 by 5 block is open when a run begins; the rest is boarded up. Tiles open in one fixed order, ring
  after ring around that block.
- A building joins the deck only when it has a place. It goes to the snuggest free one by itself. With none, it waits until
  the player has moved, turned or sold something; then Take or Buy takes it, where the player put it.
- On difficulty tier 2 and up, rubble covers 8 tiles of the first block (4 before 2026-12-23) (`run.bag.rubble`). It never moves or clears, and `open` still
  counts those tiles.
- Selling pays half the price, any time between battles (not in the starting shop, nor while a battle is set up). Never the
  last building, and never the last one that sends units.
- The Wayfarer's Market sells Extra room: tiles open at once, the price rises with every purchase.
- Never stuck: every reward can be skipped, full or not. In the starting shop, a building that sends no units can only be
  bought first while a unit building would still fit and still be affordable.

| Setting (`RUN.BAG` in `godot/data/game_data.json`) | Value | |
|---|---|---|
| `w`, `h`, `start` | 10, 6, [6, 5] | the grid and the block that is open first |
| `tiles` | 6 | tiles one purchase opens |
| `price`, `priceStep` | 40, 15 | crowns for the first purchase, and how much more each later one costs |
| `perShop` | 2 | purchases at one market |

Until 2026-12-23 the grid was 8 by 6 with 5 by 4 open. Evan: "Make the inventory bigger". The sizes were tried with
`godot/bots/sims.gd` on the same runs (300 for the first two, 150 for the last), before shots began to strike on arrival:

| Grid, open at first | Runs won | Buildings owned at the end | Rewards left for lack of room | Buildings seen that no packing holds | Lots of room bought |
|---|---|---|---|---|---|
| 8 by 6, 20 tiles (before) | 45.0% | 7.4 | 5.9 a run | 17.4 of 29.0 | 1.5 |
| 10 by 6, 30 tiles | 43.0% | 9.0 | 1.7 a run | 12.6 of 30.4 | 1.3 |
| 10 by 6, 35 tiles | 46.7% | 9.4 | 1.2 a run | 10.2 of 29.7 | 1.0 |

Again at c5a851e, with battles that offer only buildings and market rerolls, 200 of the same runs each:

| Grid, open at first | Runs won | Buildings owned at the end | Rewards left for lack of room | Buildings seen that no packing holds | Sold to make room | Lots of room bought |
|---|---|---|---|---|---|---|
| 8 by 6, 20 tiles | 40.5% | 8.2 | 2.1 a run | 29.6 of 48.2 | 3.2 | 1.8 |
| 10 by 6, 30 tiles | 42.5% | 9.4 | 1.4 a run | 21.8 of 49.1 | 2.8 | 1.5 |

- The runs won differ by less than chance does (5.6 points either way over 300 runs).
- It is wide instead of tall: a seventh row would have needed smaller tiles in both shops, and this way its tiles are as large as before on every screen.
- 7 by 5 open lets little more in and leaves less reason to buy room.
- Rubble (Dead Weight) covers 8 tiles, of 30 (it was 4 of 20, then 4 of 30, which hardly mattered).
- The numbers sit outside `RUN_CFG`, so changing them doesn't retire recorded Echoes. To try others:
  `sims.gd -- 'patch={"BAG": {"w": 9, "h": 7}}'`.
- A run saved with the smaller grid gets the bigger start on top of the room it bought (`run.bag.first` says how many tiles were open
  when it began). Every building keeps its place, since the old order of opening tiles is the start of the new one.

## Data

- `run.bag = { open, bought, first }`; every pool entry has `at: [x, y, r]`, the top-left tile of its shape turned `r` quarter turns
  clockwise.
- A *layout* is `{ pool key: [x, y, r] }` for the whole pool, plus `new` for a building being taken. The rules only ever take a
  whole, legal layout: `Run.arrange(run, layout)`, `Run.pick(run, 'building', i, layout)`, `Run.shopBuy(run, i, layout)`.
- `Run.buyBlock` can say `'room'`; `Run.needsRoom(run)`, `Run.canSell(run, key?)`. Bots can lay out a deck with
  `Bag.pack(defs, openTiles)`. Saves from before the grid get their places in `Run.upgradeSave`.

## On screen (`godot/ui/core/bag_view.gd`, `bag_piece.gd`, `inventory.gd`)

- The top bar's Inventory button opens it. Both shops show it under their wares, so the button is not there.
- The faction and element counts stand under the grid, and the chosen building's sheet runs down beside both, so all of it
  shows with nothing to scroll, the two level 4 paths included, at every text size (`sheet_checks`). It scrolls only while a
  tray under it holds pieces set aside or a building with no room.
- A piece is the building's tiles in its faction's colour, rimmed in its rarity's metal and, inside that, lined in its roll's
  colour, with the building on it. Its roll's pips are at the top left, its level at the top right, its element at the bottom
  left and what it sells for at the bottom right. The colours and pips are the shared roll mark (`docs/cards.md`).
  An Aether building has a starry sky over its tiles and a sea-green line round them.
- Mouse: drag; the right button, the wheel or R turns. Touch: drag; a second finger's tap turns. Controller: see
  `docs/controls.md`.
- Dropping a piece on others sets those aside on a tray. The tray only shows while something waits on it or is carried. Nothing
  is saved until everything has a place; leaving half way puts it all back.
- A building with no room: Make room opens the inventory with it on the tray. Skip, the Sell stall and Take stay in view.
- Selling asks once (Sell?), by button or by clicking the stall; dropping a piece on the stall sells it at once.

Tests: `godot/tests/bag_test.gd` (rules), `run_test.gd` and `coop_test.gd` beside it, `bag_checks` and `sheet_checks` in `godot/ui/tests/ui_run_test.gd`. Pictures: `godot/ui/tools/bag_shots.gd`.
