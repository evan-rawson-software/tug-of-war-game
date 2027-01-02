# UI and wording pass (2026-12-17)

> The words in force since 2026-12-24 are in `docs/word-list.md`. A dated record of wording changes in the browser demo (removed 2026-12-22, with the `src/` files named here), with later notes added: words, numbers and file names are those of their day. Several lines were cut again since; `docs/screen-rules.md` has the rules in force.

A UI/UX pass on the battle demo: layout only, no rule or number changes. Display code only (`src/ui.js`, `src/index.html`).

## Layout changes

- Loadout: the faction and element filters are now one labelled, swipeable row each instead of two wrapping blocks of buttons, so the cards start higher on a phone.
- Loadout cards: an "+ Add" / "✓ Added" tag on every card, the price always shown with a coin, rarity coloured (Bronze, Silver, Gold), and stats on one line with standard abbreviations.
- Loadout full: when 6 are chosen, the other cards dim and say "Loadout full", and the bottom bar says "Full: remove one to swap" (before, a 7th tap did nothing, silently).
- Battle HUD: tower health numbers sit inside thicker health bars; the centre shows "Round N" over "Build phase" or a "Combat · 0:12" countdown, and "Victory" or "Defeat" at the end.
- Combat controls (Quit, round timer, speed) moved into a bar docked at the bottom, like the build-phase bar, so the thumb finds them in the same place.
- Build menu: unaffordable buildings dim, and each shows how many you own.
- Action strip: Upgrade is the gold primary button; a ✕ cancels placing or deselects; the placing hint now says when you can't afford the building.
- Bonuses: each shows its 2 / 4 / 6 steps as pips, lit as reached (the trait tracker used in autobattlers).
- What a relic or a boon does stands once, in large letters in the panel beside the cards, not on its card (Evan, 2026-12-26: "Yes, move it"; from 2026-12-25 it was a small line on the card), wherever you choose one: after an elite or a boss and in the market. It is the full sentence every other screen has too (the run bar, the map, run history): `text` in game_data.json, or "Counts as 1 Fire building." (`Run.relicRule`), 110 characters at most. The card has the picture, the name, the price and the count (`2 → 3`). The panel follows the mouse, the arrow keys and the controller at once, without a click, and its button takes the card it shows (`docs/cards.md`, Choosing a tile). Under the rule only what it leaves out: the count and what that bonus does, or what your boons come to. `short` and `more` in game_data.json are the old line and its rest; no screen shows them. `godot/ui/tests/relic_cards_test.gd` checks that every rule shows whole.
- A relic that adds to a faction or element says in one line what that bonus does (Evan, 2026-12-23: "When choosing relics, if they affect a bonus, say what the bonus does"): the step it brings you to ("**Evasion**, whole army: units dodge 45% of attacks."), else the next one ("**At 4: ...**"), and nothing past 6. The same line stands at the Turncoat's Oath and under a relic you own. `TagCounts.bonus_line` makes it from `BONUS_INFO`, so change the words there.
- "Your bonuses" and "Enemy units seen" panels can be collapsed.
- Unit inspector: an Ally or Enemy tag, and a ✕ close button.
- End report: a big Victory or Defeat with both towers side by side; then one list a side: the tower and every building, a row each (2026-12-23), under "Your base" and "Enemy base" with a picture of each (2026-12-26). What things mean is in their tooltips.
- Levels read "Lv 3" everywhere, with a small badge.

## Wording, before and after

| Where | Before | After |
|---|---|---|
| Loadout title | Tug of War: battle demo | Choose your loadout (+ "Prototype" tag) |
| Loadout note | Test build of one battle. Every number is a placeholder, and the buildings are unreviewed first drafts. | All numbers are placeholders and every building is a first draft. |
| Instruction | Choose up to 6 buildings to bring. | Pick up to 6 buildings. |
| Scout panel | Enemy scouted | Scouting report |
| Scout note | Its buildings stay hidden; it brings 6. Battlefield modifier: none in this demo. | Brings 6 buildings, all hidden. Battlefield modifier: none. |
| Scout button | Scout a different enemy | Reroll enemy |
| Card tag | Chosen / 50 gold | ✓ Added / + Add / Loadout full |
| Bottom bar | 3 of 6 chosen: … | Loadout 3/6 |
| Empty filter | No building has that faction and element filter together. | No building matches both filters. |
| Unit stats | Health 70, damage 7 every 1.2s, range 16, speed 6 | HP 70 · DMG 7 every 1.2s · Range 16 · Speed 6 |
| Counter hint | Piercing: strong against Light, weak against Medium. | Piercing: strong vs Light, weak vs Medium |
| Size | 1×2 tiles | 1×2 (drawn since 2026-12-22) |
| Partner line | Partner effect: … (Active: touching X.) / (No partner touching.) | Partner: … Active (X) / Inactive |
| Aura line | Support: every spawner it touches deals 15% more damage, and 10% more for each level of this building. | Aura: touching spawners deal +15% damage (+10% per level). |
| Phase | Round 3 · Build / Combat paused | Round 3 / Build phase |
| Phase | Round 3 · Combat / 12 seconds left | Round 3 / Combat · 0:12 |
| Phase at end | Enemy tower destroyed / Battle over | Victory / Enemy tower destroyed |
| Lane banner | Units frozen | Paused |
| Lane banner at end | Enemy tower destroyed | Victory / Defeat |
| HUD | Your tower / Enemy tower | You / Enemy |
| Gold panel | +45 this round, plus economy buildings | Income +45 (economy buildings removed 2026-12-19) |
| Mine button | Gold mine L2, +15 gold a round, 90 gold | Gold mine Lv 2, +250 income, 1,200. Pointed at: "Pays back in 5 rounds." |
| Tower button | +600 life, +10 damage / At maximum | +600 HP, +15 DMG / Max level |
| Upgrade | Upgrade: 60 gold | Upgrade 600 |
| Sell | Sell: 50 gold (full) / (half) | Sell +500 (full refund) / Sell +250 |
| Placing hint | Placing X (1×2, 50 gold): tap a gold-edged tile. Each copy you own adds 25% to the price. Hatched tiles open 2 per round. | Tap a highlighted tile to place X (1×2). (Copy cost moved to the details panel.) |
| No room | No room for X: your base has no free 1×2 space. Hatched tiles open 2 per round, or sell a building to make room. | No room for X (1×2). 2 tiles unlock each round, or sell to make space. |
| Idle strip | Tap a building above to place it, or one in your base to upgrade or sell it. | Pick a building to place, or tap one in your base to upgrade or sell it. |
| Tile taken | That tile is taken, so X is selected instead. | Tile taken: selected X. |
| No spawner | No spawner placed: nothing will defend your tower. | No spawners yet. Nothing will defend your tower. |
| Details empty | Details of the building you select appear here. | Select a building to see its details. |
| Next level | Level 4: health 300, damage 9 per unit, and 3 units per spawn. Every third level adds a unit. No level cap; each level costs more. | Next, Lv 4: HP 300, DMG 9, 3 units per spawn (milestone). Every 3rd level adds a unit. |
| Economy | Earned 40 gold so far. Level 2: pays 150% of its base gold. | (removed 2026-12-19 with the economy buildings) |
| Path pick (2026-12-19) | | Level 4 picks a path for this battle: two buttons, "A Bristling line / Set spears comes back every 5 seconds." |
| Abilities | Abilities now: … | Abilities: … |
| Aura boosts on a spawner | Supports: 15% from X, 25% from Y, so 44% more damage in all. | Auras: +15% from X, +25% from Y (+44% damage in all) |
| Lonely aura hint | X touches no spawner, so its effect and support do nothing yet. Place a spawner next to it. | X touches no spawner, so it does nothing yet. Place a spawner next to it. |
| Can't afford | X costs 90 gold and you have 40. Upgrade or sell something, or start the round to earn more. | X costs 900, you have 400. Upgrade, sell, or start the round to earn more. |
| Income line | Last round you earned: … Base income grows by 5 every round. | Last round: … Base income rises 5 each round. |
| Overtime | Overtime: both towers lose 100 life when this round starts, and more each round after. | Overtime: both towers lose 100 HP at the start of this round, more each round. |
| Bonus (inactive) | Fire 1 Wildfire needs 2 different Fire buildings: … | Wildfire · Fire 1 · [2][4][6] … |
| Bonus scope | (units and buildings of Fire only) / (your whole army) | (Fire only) / (whole army, 55%): the bonus's number at 4 |
| No bonuses | None yet. Bonuses count different buildings placed in your base. | None yet. Place 2 different buildings of a faction or element. |
| Enemy units | X: ranged. 3 arrived last round, 2 on the lane now. | X · Ranged · 3 last round · 2 on the lane |
| Unit panel | (yours) / (enemy) | Ally / Enemy |
| Unit panel | Health 50 of 70, shield 10 | HP 50/70 · Shield 10 |
| Unit panel | That unit has died. / Close | Unit killed. / ✕ |
| Combat buttons | Fast-forward: off / on | Speed ×1 / ×4 |
| Leave | Leave / Tap again to leave | Quit / Tap to confirm |
| Start round | Start round 3 | (unchanged) |
| Report | The battle ended in round 15. Your tower: 0 of 4000. … | Round 15, then both towers side by side |
| Report tables | Damage your army dealt, by type / took, by type / Your buildings | Damage dealt by type / Damage taken by type / Damage by building |
| Report aura credit | its support added about 1,200 damage to touching spawners | aura added about 1,200 damage |
| Report | Other (tower shots, burns, reflected) | Other (tower, burn, reflect) |
| Report | Buildings sold before the end are not listed. | Sold buildings aren't listed. |
| Report | Gold mine level 2, tower level 3. Its pool: … | Gold mine Lv 2 · Tower Lv 3 · Loadout: … |
| Report buttons | Rematch this enemy / New enemy and loadout | Rematch / New battle |
| Ability labels | Reach (can hit flyers), Cloaked until its first attack, Splash damage, Slows what it hits, First hit stuns, Rises once as a skeleton, Goes for the back line, Regenerates, Arcs to one extra enemy, Its kills rise as skeletons, Each attack stronger than the last, Takes 20% less damage, First attack deals ×3 | Reach (hits flyers), Cloaked until it attacks, Splash, Slow on hit, Stun on first hit, Revives once as a Skeleton, Targets the back line, Regeneration, Chains to 1 extra enemy, Kills rise as Skeletons, Ramping damage, 20% less damage taken, First attack ×3 damage |

## Left alone on purpose (suggestions only)

These are names recorded in `design-decisions.md` or the building drafts, so they need the owner's say:

- "Bonus" for the count bonuses: autobattlers usually call these "traits" or "synergies".
- Ability names in the building drafts: "Life drain" is usually "Lifesteal", "Spiked armor" usually "Thorns".
- Building descriptions in `src/data.js` were not reworded; they are unreviewed drafts and another branch is editing that file.

## Evan's notes, 2026-12-22 (first part)

His general rule: less redundant text. If an icon or the screen itself already says it, leave the words out.

| Where | Before | After |
|---|---|---|
| Splash and title | Pull. Hold. Break their tower. | (removed) |
| Splash | Tap to start (a gold button) | (removed: the main menu opens by itself) |
| Title | Co-op (2 to 4 players) | Online Co-op |
| Title | Single battle (test mode) | Test battle |
| Run bar | Hearts and "Lives", 40 "Crowns" | Hearts, 40 |
| Run bar | "Relics 0" button with a list | One icon per relic under the bar; name and effect on hover, focus or tap; nothing without relics |
| Run bar | Pool | Deck |
| Run bar | A settings cog beside the menu button | One menu button: Settings, and Save and quit to title (or leaving the co-op room) |
| Everywhere players read it | your pool, Final pool | your deck, Final deck |
| Map sheet, run end, run history | floor 3 of 16 | floor 3 |
| Market | You have 40 crowns. Selling is ... | Selling is ... (the bar shows the crowns) |
| Cards | Partner: ... | (removed with the mechanic) |
| Cards | Upgrade paths: pick one at level 4 in battle | Pick one at level 4 |
| Cards and build menu | 2×2 | The footprint, drawn |
| Placing hints | place X (2×2), Leave a 2×2 space for X | place X, Leave room for X |

A few lines in `run.js` still say "your pool" (the run log, the change-a-tag event), and saved runs hold them too;
`deckText` in `run-ui.js` turns them into "deck" where they show. "Pool" stays in code names, save keys and for enemies.

## "What beat you" gives the real reason, 2026-12-22 (after critic pass 15)

The battle report's line gives one reason, the first of these that fits (`_what_beat` in `godot/battle_ui/battle_result.gd`):

| When | The line |
|---|---|
| Flyers did the most damage, or a big part of it, and none or few (at most 15%) of your units could fight flyers | Frostwing Aerie sends flyers. None of your units could hit them. (or "Few of") |
| At least three quarters of your units' damage hit armor that resists it | Most damage to your tower came from X and Y. Enemy Heavy armor halved your Slashing damage. (or "Unarmored enemies halved your Magic damage.") |
| Any other loss, when X and Y deal the same type | Most damage to your tower came from X and Y, mostly Slashing damage. Heavy armor resists it. |
| Any other loss, when their types differ (critic pass 17: the advice could be against Y's type, or a third one's) | X hurt your tower most, mostly Piercing damage. Medium armor resists it. |
| The same two, when at least half of your units in the last round had that armor anyway (critic pass 25) | Most damage to your tower came from X and Y, mostly Piercing damage. |

After the last round (critic pass 22) the line begins with "Time ran out." and gives the same reason, the armor one without its first sentence:
"Time ran out. Enemy Heavy armor halved your Slashing damage." When no enemy building did damage: "Time ran out. The enemy tower had more health left."

X and Y are the buildings that took most of your tower's health, in co-op of all the enemy's bases (critic pass 25: the line counted all damage, and
blamed the Ember Range where a Gargoyle took the whole tower). Only when none of them touched the tower are they those that did most damage at all:
"Most of the damage came from X and Y", "X did the most damage".

"A big part" is half the damage, or a third
when none of your units could hit them. In co-op your partners' units count too. The words are Claude's.

### The end of a run (Evan, 2026-12-23, after critic pass 16: "Yes, one short line")

One line under "Run won" or "Run lost" (a run that was won and went on in Endless has "Run won" in that line, beside its best floor): the difficulty's mark and name and, after a loss, the last battle's reason in a few words.

| The report says | The end screen says |
|---|---|
| ... sends flyers. None (or Few) of your units could hit them. | Beaten by flyers that none (or few) of your units could hit |
| Enemy Heavy armor halved your Slashing damage. | Beaten by Heavy armor that halved your Slashing damage |
| Unarmored enemies halved your Magic damage. | Beaten by unarmored enemies that halved your Magic damage |
| Most damage to your tower came from X and Y, mostly ... | Beaten by X and Y |
| Your tower burned down before you won. | Your tower burned down |
| Time ran out. (and any reason above) | "Out of time against" in place of "Beaten by": Out of time against Heavy armor that halved your Slashing damage |
| Time ran out. The enemy tower had more health left. | Time ran out |
| (you quit, or closed the game in the last battle) | You left the battle |

Co-op has no difficulty to choose, so its line only shows after a loss, with what beat this player.
