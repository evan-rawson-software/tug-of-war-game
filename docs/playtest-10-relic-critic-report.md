# Rule relics: do they matter if you build around them? (critic, 2026-12-18)

Code: main 4df2846, copied to /home/claude/pt10b/src. The only change in the copy is counters in sim.js (side.rstat) so the sims can say how often each relic fired; no rule changed.

## What was run

- `harness10r.js`: a copy of the smart bot that builds around the relic it holds (start relic or one taken later).
  - Kinship: drafts and loads out the main faction; a spawner that touches a same-faction partner scores higher; partners may touch the carry.
  - Lattice: values auras more, up to 3 auras in the loadout, scores aura spots by how many spawners they reach diagonally too.
  - Ferryman: sells the opener when the carry becomes affordable, moves auras next to the carry, sells a weak spawner to make room, sells economy at overtime (round 8). Takes 2 economy buildings.
  - Chalk: never pays rubble price by accident; uses rubble only when no normal tile works (carry, an aura touching the carry, an early spawner); favours big buildings.
  - Lone: avoids copies, 4 spawners in the loadout, more spawner variety in the draft.
  - With no relic it plays like harness10.
- 300 runs each, seeds 1 to 300. Results are ±6 points (95%).
- Controls: the same draft and placement habits with no relic (STYLE=lone, STYLE=kinship), and the old bot with each relic.
- Pick of three: no start relic; on an elite win the bot takes the rule relic that fits its pool best (RELICPICK=aware), or the first relic offered (as the old bot does).

## Results

| Relic | Built around | Old bot (ignores it) | Baseline (no relic) | Stages early/mid/late/elite/boss (built around) | How often it fired |
|---|---|---|---|---|---|
| Lone Banner | **63%** | 50% | 46% | 78/92/87/79/79 | every battle, 9.1 extra units a battle |
| Kinship Rune | 49% | 48% | 46% | 77/87/85/76/65 | 81% of battles; 28 touch effects a battle that only Kinship switched on |
| Lattice Compass | 44% | 46% | 46% | 76/81/79/72/65 | 40% of battles; 4 diagonal aura hits a battle |
| Ferryman's Coin | 45% | 46% | 46% | 73/85/84/74/64 | 82% of battles; 0.9 sells and 20 extra gold a battle |
| Pathfinder's Chalk | 43% | 42% | 46% | 74/85/80/74/62 | never (0 rubble tiles built in 300 runs) |
| Baseline | 46% | 44% | | 74/87/84/72/64 | |

- Controls: Lone's habits with no relic 45%, Kinship's habits with no relic 44%. So Lone's +17 points comes from the relic together with the habits, not from the habits.
- Chalk never fires because space never runs short. Over 40 traced runs (about 330 battles), every build phase had 3 or more open tiles left after building; the median was 8 in round 1 and 17 in round 4. Gold is what runs out, and Chalk makes the scarce thing cost more.
- The old bot's Chalk number (42%) comes from the bot, not the relic: over 40 runs it put 97 of 1,664 buildings on rubble by accident and paid 4,170 extra gold. The Chalk line in design-decisions.md measures that mistake.
- Pick of three: run wins 46% with the aware pick and 46% when it takes the first relic offered, the same as the baseline. 42% of runs ever take a rule relic, and the median first battle with one is battle 6 of about 8. Runs that took one won 61%, but those are runs strong enough to win an elite (survivor bias), so this does not show the relic helped.

## My two runs (my choices for draft, path, shop, relics and openers; the smart bot finished each battle)

1. **Kinship start, seed 4242: won, 1 life lost.** Kinship changed what I drafted. I took Rune Forge, Motherlode and Frostbreaker Hall over stronger non-Dwarf buildings, bought Anvil Sigil, and placed Dawn Cannon touching Runecaster's Vault so each passed its touch effect to the other. Elites gave me Lattice, then Lone. Boss replays from the same save: with all three rule relics I won in round 11. With none I lost 0 to 6,250. With one or two of them, all five replays lost. That is one battle and noisy, but here the relics together decided the boss. It was fun: drafting by faction felt like building a deck in Slay the Spire.
2. **Ferryman start, seed 777: won with 3 lives.** Ferryman changed one habit. I placed economy and filler in round 1 and sold the economy at round 8 for a full refund, worth +40 gold a battle. Half my battles ended before round 8, so the coin did nothing in them, and the boss replay won with or without it. It felt like bookkeeping: the right play is the same every battle. At an elite I took Dawn Prism (Light tag) over Chalk without thinking. A tag relic that matches your pool beats a weak rule relic.
- In both runs Dawn Cannon did 70% to 85% of the damage. The rule relics did not pull either run away from one carry, which is what they were meant to do (inferred from 2 runs plus the bot's damage shares).

## Verdicts

- Lone Banner: **matters**, maybe too much. +17 points when built around, and it is the obvious pick.
- Kinship Rune: **barely** on win rate (+3, inside the noise), but it changes the most decisions and it is the most fun.
- Lattice Compass: **doesn't**. It fires in 40% of battles for a few hits.
- Ferryman's Coin: **doesn't**. About 20 gold a battle, and selling in the same round already gives a full refund.
- Pathfinder's Chalk: **doesn't**. It never fires for a player who reads the price.

## Top 3 problems

1. **Rule relics arrive too late to build around.** The first one shows up around battle 6 of 8, and one pick doesn't change run wins (46% vs 46%).
   - Fix: offer 1 of 3 rule relics at run start, before the draft, so the draft is built around it.
   - Alternative: always put an elite on floor 3 or 4 of every path, or make the first market's cheap relic a rule relic.
2. **Chalk and Ferryman fix problems the game doesn't have.** Tiles never run out, and same-round sells already refund in full.
   - Fix: make the outer ring (or the corners) permanent rubble that only Chalk can open, at normal price. Make Ferryman "selling refunds full price +10% for each round the building stood".
   - Alternative: replace both. For example, Chalk becomes "a building on a rubble tile gets +1 level", and Ferryman becomes "selling a building gives its gold to the building it touched".
3. **Lone is the only strong one, and none of them show when they fire.** Lone is +17, the rest are within ±3, and nothing in battle shows which spawners are lone, which links are diagonal or what Ferryman refunded.
   - Fix: bring Lone down (every 4th round, or only spawners below level 4) and lift Lattice (diagonals pass touch effects too, not only auras). Add a small "Lone +1 / Kin / Diagonal" marker on buildings, and a log line when one fires.
   - Alternative: keep the numbers and just show the effect (markers and log), then retest with players.

## Bugs

- **Lone Banner fires twice on War Drums rounds** (found by reading the code, not tested). War Drums (6 Orcs) triggers every spawner twice on every 3rd round, and Lone also fires every 3rd round, so a lone spawner gets +2 instead of +1. A Moonwell retrigger also adds +1 again. Steps: hold Lone Banner and 6 Orcs (or put a Moonwell touching a spawner you have one copy of), then watch round 3 or 6: that spawner sends n+2 units. The rule text says 1 extra unit, so the double count is likely unintended.
- **Sell button label with Ferryman** (minor). Steps: hold Ferryman's Coin, place a building, end the round, then tap the building. The Sell button shows the full amount but has no "(full refund)" tag, which the same-round sell gets (ui.js line 144).
- **Tuning note, not the game:** the Chalk line in design-decisions.md (42% at double price) measures the old bot paying rubble prices by accident (see Results).

## Live demo (part C)

I opened ?v=4df2846 and looked at the saved run's map. The nearest elite is on floor 6, 3 full battles away by tapping, so I skipped the "Take one relic" screen and didn't replace the saved run. The page reported console errors or warnings that the browser tool withheld, so I couldn't read them. I opened no other site and closed the window.

## Files

All in /home/claude/pt10b: `harness10r.js` (the relic-aware bot; env RELIC, RELICPICK=aware, STYLE, NOFERRY), `rsum.js` (summary), `cli2.js` (hand play: PLAN and CARRY env), `chalkcheck.js`, `exp/*.json`, and the run saves `run_kin*.json` and `run_fer*.json`.
