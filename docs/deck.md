# The deck

A plain set of the building copies you own, with a size limit (Evan, 2026-12-24, passing on a friend's question, "why am I having to
fit pieces in my inventory and again in the battle screen?": "I suggest keeping it for the battle but changing the inventory back to
just a set of pieces to be brought into battle and not in a grid. We should bring back the deck size limitation now"). Shapes are
fitted in battle and nowhere else. All of the deck comes to every battle. It replaced a grid you packed your buildings into
(2026-12-21 to 24; the decisions are in `docs/design-decisions.md`).

## Rules (`godot/run/run.gd`)

- The deck holds `Run.deckSize(run)` buildings: 10 when a run begins (Evan, 2026-12-27: "Make the default deck size bigger by 2"; 8 before), plus the places bought at markets, less one from difficulty tier 2
  up (Dead Weight; in an Endless run from the loop that brings that rule).
- With a full deck a new building from a reward or a market means selling one or skipping it (Evan: "Sell or skip"). One step does both: `Run.pick` and
  `Run.shopBuy` take the key of the building to sell (`out`), pay its sale and take the new one, or change nothing at all.
  `Run.canSwap(run, key, id)` says which may go.
- Selling pays half the price, any time between battles (not in the starting shop, nor while a battle is set up). Never the last
  building that sends units, unless the one coming in sends some.
- Every market sells one more place ("Bigger deck") until a run has bought all it may.
- Never stuck: every reward can be skipped, full or not.

| Setting (`RUN.DECK` in `godot/data/game_data.json`) | Value | |
|---|---|---|
| `size` | 10 | buildings the deck holds when a run begins |
| `most` | 4 | places one run can buy |
| `price`, `priceStep` | 60, 30 | crowns for the first place, and how much more each later one costs |

Changing them retires recorded Echoes (hidden for now), like any number of the run (`docs/numbers.md`). To try others: `sims.gd -- 'patch={"DECK": {"size": 12}}'`.

Sizes tried with `godot/bots/sims.gd` on 2026-12-24, the same runs each, a fifth with no
commander and a fifth with each of the four there were then:

| Deck | Runs | Runs won | Buildings owned at the end | Offers left at a full deck | Sold | Places bought |
|---|---|---|---|---|---|---|
| the grid it replaced | 200 | 47.0% | 9.4 | 1.3 a run | 2.9 | |
| 6 | 200 | 37.5% | 7.0 | 2.6 a run | 4.0 | 1.0 |
| **8** | 400 | 49.8% | 8.6 | 1.5 a run | 3.6 | 0.7 |
| 10 | 400 | 48.8% | 10.3 | 0.8 a run | 2.8 | 0.5 |

- 8 and 10 were the same within chance (5 points either way over 400 runs). 8 went in because the limit is felt: nearly twice as many offers mean
  a choice between selling and skipping. At 8 the four commanders and no commander all won 48 to 52% of 80 runs.
- 6 is too few: a run can't both answer the enemy and reach its faction and element bonuses.
- At 8 with no commander, the same day: tier 1 won 41% of 100 runs, and tier 2, where Dead Weight takes a place, 35% of the same 100.
- Teams of two at 8 won 65% of 100 runs (63% of 84 with the grid), before enemies got stronger for them.

From 8 to 10 (2026-12-27, on b182cafc, the same seeds with both sizes, played before the change went in):

| Test player | Runs at each size | Won with 8 | Won with 10 |
|---|---|---|---|
| Alone on Normal, nobody and the eight commanders evenly | 405 | 28.9% | 35.6% |
| Two players, nobody leading | 48 | 21% | 31% |
| Builds tall, four buildings at most | 120 | 26% | 30% |
| Builds wide, everything it owns | 120 | 30% | 42% |

- Alone the gain is 6.7 points, within 4.5; the aim is 25% (Evan: "Keep it at 25%"). Two players is too few runs to be sure of a gain.
- A run ends with 9.9 buildings (8.2), 6.9 offers come at a full deck (14.4), 1.2 buildings are sold for a better one (2.2), 0.24 places are bought (0.35).
  One building does half the damage in as many battles as before (75%).
- To bring it back to 25%, the units of every enemy but the last boss are 8% stronger (Evan, 2026-12-27: "8% stronger"; `units` in `RUN_CFG`): 26.9% of
  the same 405 runs won alone (within 4), 22% of 96 by two players (within 8), on e7ffe150. 5% stronger gave 30% of 405 alone, 10% stronger 22% of 150. Taken back later that day, for the single path without Camps (`docs/design-decisions.md`).
- The White Stag grows with up to three empty places, so a deck of 7 now has it at its best; with 8 it took a deck of 5.
- Tall and wide are the planning bots of the tall and wide study (2026-12-24), with their gold numbers times ten.

## Data

- `run.slots` is how many places the run has bought. A run's `pool` is the deck, in the order it was won.
- `Run.buyBlock` says `"full"` when only a sale stands in the way.
- A run saved with the grid keeps every building: `RunSave.upgradeSave` gives it a place for each lot of room it bought, and more if it owns
  more than that.

## On screen (`godot/ui/core/deck_view.gd`, `deck_window.gd`)

- The top bar's button says how full it is (`Deck 7/10`) and opens it. Both shops show the deck under their wares.
- A card for each building, an empty place for each one it could still hold, and stones in the place Dead Weight takes. A small drawing
  of the building's footprint sits in the corner of its picture, since that matters in battle. The chosen one's sheet stands beside them
  with its Sell button, which asks first. Its health, damage, attack time and units count your relics and boons, as in the Forge and on its
  card in battle (Evan, 2026-12-27, asked whether the deck screen should include them: "Yes, include them"): `UpgradeView.sent`, which
  `Kit.sheet` asks (`mine`). A building on offer, in a reward, a market or a swap, shows what it would have once it's yours, the same way
  (Evan, 2026-12-27: "Yes, show that").
- A full deck turns Take and Buy into "Swap one out": a window with the new building and your deck. Choose one of yours and Swap; on a
  reward, Skip is there too. Nothing marks which sale is wise (Evan, 2026-12-23: "No, leave it").
- In battle the hand shows ten cards side by side, and a deck of more comes in pages of nine with More (`HAND` in
  `godot/battle_ui/battle_controller.gd`).
- Controller: `docs/controls.md`.

Tests: `godot/tests/deck_test.gd` (rules, old saves, never stuck), `run_test.gd`, `tiers_test.gd` and `coop_test.gd` beside it,
`deck_checks` and `sheet_checks` in `godot/ui/tests/ui_run_test.gd`. Pictures: `godot/ui/tools/deck_shots.gd`.
