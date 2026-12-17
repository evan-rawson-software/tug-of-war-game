# Seventh playtest: critic agent report (2026-12-17)

Played the GitHub Pages build (f56558b) with the owner's game-critic taste. This is the first playtest of the full run layer. In the browser I played 2 runs: one at phone size (500x844) and one wide (1280x800). I also ran whole runs headless in Node with copies of the game's own run.js, sim.js and data.js and a harness of my own: 100 to 300 runs per setting, with several bot strategies. Those are marked "sim". Nothing in the repo was changed. Anything I worked out rather than saw is marked "inferred".

**Verdict: Would try a few runs.** The run layer gives the game a real spine (map, elites, events, a boss, a growing pool), but most battles are still a stall that overtime finishes, and the thing that decides them, the enemy's hidden economy bonus, is never shown.

## What I played
- Browser run 1, phone (500x844): built around Frostbreaker Hall, Headhunter and Heartwood Grove. 6 of 13 floors. 2 battles won, 3 lost, then run over. Visited one event (Banner of Many Colours). 80 crowns at the end.
- Browser run 2, wide (1280x800): drafted Cinder Crypt, Winterguard Keep (a Gold card in the starting draft) and Frostfang Bazaar. Reached the floor 3 Wayfarer's Market with 1 life left, then stopped. I checked the market at both sizes.
- Honest caveat: to see every screen in the time I had, I quit 5 browser battles (counted as losses). The browser runs show the screens and the feel. They say nothing about difficulty. The sim does that.
- Not seen live: the Tempering Anvil (upgrade node) and the boss. I read their code instead.
- Sim: 5 bot strategies x 100 runs (seeds 1 to 100), 300-run repeats of the aura settings (seeds 101 to 400), and 200-run tests of each placeholder and of the enemy advantage.
  - "test" bot: the repo's own test bot. It spreads gold and rarely upgrades.
  - "smart" bot: picks by a rating table, keeps 3 spawners + 2 auras + 1 economy building, and puts most gold into its best spawner.
  - "smartNoAdv": smart, with the enemy's floor advantage removed.
  - "smartElite": smart, and it routes into elites when it can.

## Battles and runs
- Run 1, floor 1 (phone): won in round 8 at 4,000 of 4,000. Frostbreaker did 59% of my damage.
- Run 1, floor 2 (phone): won in round 17, 434 of 4,000 against 0 of 4,150. No unit hit either tower in rounds 1 to 9. Overtime took 3,600 from each tower, so about 87% of the enemy tower fell to overtime, not to my army. I ended with 875 gold and nothing to spend it on. The enemy built 5 Pikeyards, kept its tower at level 0 and its mine at level 1.
- Run 1, event: Banner of Many Colours retagged Headhunter from Shadow to Frost. The 3-step screen was clear.
- Run 1, floor 4 elite, floor 5, floor 6: quit as losses. The run-end screen followed.
- Run 2, floor 1: I started by mistake with only Cinder Crypt placed (my taps went stale), so I quit. Took Lightning Rod as the loss reward.
- Run 2, floor 2 (wide): Winterguard Keep with Frostfang Bazaar and Lightning Rod touching it, plus 2 Cinder Crypts. By round 8 both towers were still full (4,000 of 4,000 against 4,150 of 4,150): the same stall again. I quit. Took Frostbreaker Hall as the loss reward.
- Run 2, floor 3 market: 20 crowns. The cheapest item cost 40. Nothing was affordable.
- Sim, whole runs (100 each, seeds 1 to 100):

| Bot | Run wins | Battle wins | Battles per run |
|---|---|---|---|
| test | 1% | 41% | 5.0 |
| smart | 49% | 74% | 7.5 |
| smart, no enemy advantage | 87% | 87% | 8.3 |
| smart, routes into elites | 46% | (elites 56%) | n/a |

## Scorecard (sixth to seventh)
- Choice depth 3 to 3: the draft, routes and the retag event are real choices. But the opening loadout is no choice, Upgrade B (+25% damage) beats A (+25% HP) almost every time, and the first market had nothing I could buy.
- Compounding and synergy 4 to 4: upgrades, retags and pool growth carry from battle to battle, and the Bazaar rewards a spread of elements. Still, one building does about 70% of the damage (smart bot carry share 0.67 to 0.75).
- Readability 3 to 3: income lines, aura lines and the lonely-aura warning are clear. But the enemy's advantage is never shown, overtime damage is missing from the battle report, and the run-end screen doesn't say why I lost.
- Run shape and pacing 3 to 3: 13 floors and a boss give the run a real arc. But 80% of battles reach overtime, and a typical battle has no tower damage for 9 rounds.
- Challenge and mastery 3 to 3: a strong bot wins 49% of runs and a weak one 1%. Skill matters. But difficulty is front-loaded, it comes from a number the player can't see, and there are no difficulty tiers yet.
- Replay pull 3 to 4: the map, elites, events and a different 3-card opening are the first real reasons to start run 2. Unlocks are not built yet, and the run-end screen says so.

## Difficulty findings (sim)
- Headline: the smart bot wins 49% of runs (43% over 400 seeds). Runs die early and in the middle, not late. For a strong build, late battles are the easiest part of the run.
- Smart bot battle wins by stage: early 73%, mid 74%, late 84%, elite 57%, boss 79%. 62 of 100 runs reached the boss.
- Smart bot lives lost (195 in total): early 76, mid 45, elite 37, late 24, boss 13. The first battle (pool of 3) is won only 68% of the time.
- Where smart runs died (51 runs): boss 13, mid battles 14 (7 on floor 5, 6 on floor 7), elites 12, late battles 9, early battles 3.
- The test bot is the opposite. It wins 55% early, 37% mid, 22% late and 12% of elites. It spreads gold over 8 to 9 buildings, its best building stays at level 4, and its carry share is only 0.4. So "late battles are hard" is true only for a player who doesn't focus.
- What the difficulty comes from (smart bot, 200 runs, seeds 1 to 200, base 49%):
  - No enemy gold or income bonus: 81% run wins (late 95%, boss 95%).
  - No enemy tower HP bonus: 57%.
  - Half the tower HP bonus (75 per step): 52%.
  - No advantage at all (100 runs): 87%.
  - So the enemy's extra gold and income is the main source of difficulty. The extra tower HP is a smaller part.
- How the enemy grows by stage (smart-bot battles):

| Stage | Enemy tower | Enemy bonus income | Enemy mine | Enemy best level | Enemy buildings | Your pool | Your best level |
|---|---|---|---|---|---|---|---|
| Early | 4,179 | +2 | 2.9 | 3.9 | 5.7 | 3.7 | 6.3 |
| Mid | 4,840 | +11 | 3.4 | 4.0 | 7.3 | 5.9 | 6.4 |
| Late | 5,442 | +19 | 3.7 | 4.3 | 7.8 | 7.8 | 6.5 |
| Elite | 5,191 | +16 | 4.1 | 4.1 | 8.3 | 6.0 | 6.5 |
| Boss | 6,250 | +30 | 5.0 | 4.7 | 8.6 | 9.1 | 6.7 |

- With no advantage, the enemy's mine falls from 2.5 to 1.6 by the late stage. With the advantage it rises to 5.0. The enemy turns its bonus gold into a wider base (more buildings) and a bigger mine, not into higher levels. Its best building stays at level 4 to 5. A focused player gets to 6 to 7.
- Is it the bot or the game? Both, in a clear split.
  - The game sets the size of the wall: removing just the enemy's gold and income bonus takes runs from 49% to 81%.
  - The bot decides whether you get over it: the same game gives 1% (test bot) or 49% (smart bot).
  - The late game is not too hard for a focused build. The early game is the risky part, because 3 buildings leave no room to adapt.
- Losses are mostly shutouts: in 94 of 195 smart-bot losses (48%), my units dealt 0 damage to the enemy tower. 163 of 195 losses reached overtime.

## Placeholder findings (sim, smart bot)
Options only, not decisions. Run wins are out of 100 runs (seeds 1 to 100, base 49%) unless I say otherwise. Treat a gap of about ±7 points at 100 runs as noise.

**Overtime (starts round 10, 100 damage then +100 a round, spread across combat)**
- Base: 80% of battles reach overtime, battles average 12.0 rounds, run wins 49%.
- Lower:
  - Overtime off: 53% (13.1 rounds). Battles still end without it.
  - Half the damage: 51%.
  - Start at round 12: 51%. Only 55% of battles reach overtime.
- Higher:
  - Double the damage: 37%.
  - Start at round 8: 38%. 92% of battles reach overtime.
- Why higher hurts the player: the damage is the same flat number for both towers, but the enemy tower has up to 2,250 more HP (boss 6,250 against 4,000). In smart-bot wins, overtime does about 15% of the enemy tower. In losses it does about 45% of mine (estimated from the round counts).
- Option: make overtime a percentage of each tower's maximum life. That would remove the bias toward the bigger tower (inferred).
- Going lower costs little. Going higher mostly turns battles into a race of tower HP.

**Aura supports (+15%, +10% a level, added together, cap +50%)**
- 400 runs (seeds 1 to 400):
  - Aura bonus at zero: 37%.
  - Base: 43%.
  - 25% and +15% a level: 43%.
  - Cap raised to +100%: 43%.
- 100 runs:
  - 10% and +5% a level: 38%.
  - Cap +30%: 42%.
- So the percentage is worth about 6 points of run wins. Raising it adds nothing I can measure. Lowering it to 10% and +5% loses about as much as removing it.
- The cap almost never binds for a bot that loads at most 2 auras and spends its upgrades on the carry (inferred). A human who puts 4 level-1 auras round a carry would reach 60% and be held at 50%.
- The auras' traits do more than their percentage. Moonwell (+0.25) and Lightning Rod (+0.17) top my per-building rating. Heartwood Grove's line in run 1 said it "added about 3,468 damage".
- Options:
  - Leave the percentage alone.
  - Raise the per-level step so that an aura upgrade is worth buying.
  - The cap only matters for players who stack auras.

**Frostfang Bazaar (5 gold a round per different element, plus partner neighbours)**
- In the browser it paid +10, then +15, then +20 a round as I added elements, for 40 gold. That pays back in 2 rounds. Its level 2 cost only 24, for 150%.
- The gold mine costs 60 for +15 a round, so the Bazaar is about 2.7 times better per gold.
- Smart-bot final pools span 4.6 elements on average, so expect about 20 gold a round at level 1 and 30 at level 2 (inferred).
- The smart bot almost never drafts it (14 of 200 runs), so changing the number barely moves its results: 3 gives 48%, 5 gives 49%, 8 gives 50%, 12 gives 45%.
- Forced into every run (150 runs, seeds 1 to 150; the bot's normal picks give 49%):
  - 0 gold (a dead slot): 33%.
  - 5 gold: 40%.
  - 8 gold: 47%.
- At 5, the Bazaar costs about 9 points against a normal pick. It takes a loadout slot to make gold, and gold is not what's short: I ended run 1's floor 2 battle with 875 unspent.
- Options:
  - Raise it to about 8, where it breaks even with a normal pick.
  - Keep 5 and give gold more places to go in battle. Then every economy building gets better, not just this one.

## Phone layout findings (500x844)
- Headline: every screen I saw works at phone size. The problems are overlap and squeeze, not broken screens.
- Screen by screen:
  - Title: fine.
  - Draft: the cards stack cleanly. The label "Buildings · 1 of 3" never changes as you make picks 2 and 3, so it reads like a counter that is stuck.
  - Map: 13 floors scroll well. The "Tap a node" hint pill covers the top nodes when you scroll. The scout panel is readable, but it never shows the enemy's advantage, and an elite's scout lists all 6 elements, which tells you nothing.
  - Loadout:
    - The filter row is cut off on the right.
    - The HUD overlaps the sticky filters.
    - A new run starts at 0 of 6, so with a pool of 3 you tap Add 3 times to make no choice.
  - Battle: the build panel and grid work. In the elite battle the footer squeezed into a narrow column of 4 lines.
  - Reward: 3 buildings and 3 upgrades as full cards make a long scroll. The floating "Skip: +15" button covers card text.
  - Shop (Wayfarer's Market): a clean single column, about 3 screens long. "Leave shop" stays pinned at the bottom. A disabled "Buy" button looks almost the same as an active one.
  - Event: the 3-step retag screen is clear.
  - Upgrade (Tempering Anvil): not seen live.
  - Run end: clean. It shows battles won and lost, crowns, floors climbed (6 of 13), the final pool with the Version B tag, relics and "The road" log. There is no "why you died".
- Wide (1280x800): the draft uses 3 good columns. The map is a narrow centre column with a lot of empty space. The battle lane leaves a big empty area below it.

## Fix check
- Turn button: works. A 1x2 building turns. But its build card still says "1×2" afterwards.
- Cinderburst hits at most 3 enemies: works. The card says "up to 3 enemies", and sim.js line 319 uses the splash cap.
- The enemy never buys tower upgrades: works. In run 1's floor 2 battle the enemy tower stayed at level 0, and only the player's button calls upgradeTower.
- Tower upgrades don't heal: works. The button reads "+600 max HP (no heal), +10 DMG". sim.js line 145 raises the maximum only.
- Siege gets no bonus against Heavy: works. The damage table has Siege against Heavy at 1. Cards read "Siege: weak vs Light, +50% vs towers".
- Overtime spread across combat: works. The towers drained during the round, and the round 9 warning showed. But the end-of-battle report does not list overtime damage.
- Lonely-aura warning: works. "Heartwood Grove touches no spawner, so it does nothing yet" showed both as a hint and on the card.

## What worked
- The Bazaar's income line, "Last round: Base income +40, Frostfang Bazaar +10", rose to +15 and then +20 as I placed Fire and Storm buildings. It is a placement puzzle I could read and feel.
- The retag event (Banner of Many Colours) is a "find the combo" moment: change one building's element to switch on a partner. The 3-step screen is clear.
- Unit detail cards show their sources: "Auras: +15% from Lightning Rod", the abilities, and the next level's numbers ("Lv 4: HP 704, DMG 30.4").
- The run-end screen and "The road" log make a run feel like one story of choices.
- The battle report's aura line ("Heartwood Grove aura added about 3,468 damage") fixes the sixth playtest's bug where every aura claimed the carry's total.

## Top 3 problems, ranked
1. **Battles are stalls that overtime and a hidden economy decide.**
   - What happens: 80% of sim battles reach overtime, and 48% of the smart bot's losses are shutouts. In browser run 1's floor 2 battle, nothing hit a tower for 9 rounds, and overtime did about 87% of the enemy tower. The biggest single cause of losses is the enemy's bonus gold and income: removing it takes run wins from 49% to 81%. The scout shows the enemy's factions and elements, but never that bonus.
   - Why it bothers me: hard is fine if I can see why I died. Here the deciding number is hidden, and the fight itself rarely decides.
   - Fix to try: show the advantage on the scout and in the battle HUD (for example "+20 income, +1,500 tower"). Make overtime a percentage of each tower's maximum life, or have it push the armies rather than tax the towers.
2. **The opening is thin and plays the same way.**
   - What happens: you start with 3 buildings. The loadout is no choice, and it starts at 0 of 6 anyway. The smart bot wins the first battle only 68% of the time, and 76 of its 195 lives are lost in early battles. By the floor 3 market I had 20 crowns, and everything cost 40 or more. Meanwhile gold piles up inside battles (875 unspent).
   - Why it bothers me: the first 20 minutes are the same every time, and the first real decision comes late.
   - Fix to try: start with 4 or 5 buildings (or a draft of 4 from 6). Auto-fill the loadout. Give 20 to 30 more crowns early, or put one cheap item in the first market. Give leftover battle gold a use, or turn some of it into crowns.
3. **The run layer loses information between screens.**
   - What happens:
     - The remembered loadout drops upgraded and retagged buildings.
     - A retagged building keeps its old partner text.
     - The battle report doesn't count overtime.
     - The run end doesn't say why you lost.
     - Upgrade A (+25% HP) vs B (+25% damage) is decided for you before you read it.
   - Why it bothers me: these are exactly the choices that should compound, and the UI forgets or hides them.
   - Fix to try:
     - Key the remembered loadout by pool entry, not by building id.
     - Rebuild card text from the building's current element.
     - Add an overtime row to the battle report.
     - Add a one-line cause of death on the run-end screen.
     - Make upgrade A and B different kinds of change (a new trait against a stat).

## Bugs
- Remembered loadout drops upgraded or retagged buildings. Repro: upgrade Frostbreaker Hall to Version B (or retag Headhunter at Banner of Many Colours), then open the next battle's loadout. That building is no longer selected. The saved loadout ('tugofwar.loadout.v1') stores building ids, and an upgrade or retag gives the building a new id (for example d_frost#B#Dwarves#Frost).
- A retag leaves stale partner text. Repro: at Banner of Many Colours, retag Headhunter from Shadow to Frost. Its card still says "touching Shadow building", although the partner logic now uses Frost.
- The Turn button doesn't update the card. Repro: in a battle, turn a 1x2 building. The build card still shows "1×2".
- The draft's "Buildings · 1 of 3" label stays the same for picks 1, 2 and 3 (it may mean "pick 1 of 3 cards", but it reads like a counter).
- Quit's confirm times out without telling you. Repro: press Quit, wait about 3 seconds, then press "Confirm: counts as a loss". Nothing happens, because the button has already reverted. Pressing Quit and then Enter at once works.
- Taps go stale while adding buildings to the loadout. Several quick Add taps can start a battle with only the first building added (wide run 2, floor 1; my tool tapped fast, so this is inferred for humans).
- The map hint pill covers the top nodes when you scroll (phone).
- Loadout filter row cut off on the right, and the HUD overlaps the sticky filters (phone).
- Battle footer squeezed into a 4-line column in the elite battle (phone).
- The reward screen's floating "Skip: +15" button covers card text (phone).
- The elite scout lists all 6 elements.
- A disabled market "Buy" button looks almost the same as an active one.
- The end-of-battle report leaves out overtime damage.
- New pool buildings are not added to the loadout even when slots are free.
- The console showed errors or warnings whose text the browser withheld. Not investigated.
- Not a game bug: the repo's tests/run.js failed its own assert in a 20-run check (0 run wins). It probably needs more runs to exercise every case (inferred).

## Critic's open questions
- Is the enemy's floor advantage meant to be the difficulty curve? If yes, it needs to be visible. If no, the enemy needs another way to get harder, like smarter levels or counters.
