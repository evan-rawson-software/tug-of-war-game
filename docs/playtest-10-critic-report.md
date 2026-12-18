# Tenth playtest: critic agent report (2026-12-18)

First pass: I opened the live GitHub Pages build (commit 1d7eb22) at phone size (500x900) with the owner's game-critic taste. That build did not start a run (a stray brace in `src/ui.js`), so I played 2 whole runs headless in Node with the game's own run.js, sim.js and data.js and ran smart-bot sims. Everything from Node is marked "sim".

Second pass, after the fix (commit 5f3292d, loaded with `?v=5f3292d`): the live build works. I started a New run at 500x900, drafted, won the floor-1 battle, took a reward, scouted floor 2 and the boss, started the floor-2 battle and played its first round, and looked at four screens at 1280x800. Everything from this pass is marked "live". Nothing in the repo was changed. Anything I worked out rather than saw is marked "inferred".

**Verdict: Would try a few runs.** The build starts, and the battle report is now the best screen in the game: it tells me exactly why I won. But my first live battle was 17 rounds against a recorded base that never reached my tower, the map gave me one road, the board stayed two-thirds empty, and I never got far enough to see a market or a relic. On paper (sim) the run ends on its hardest fight. Live, the first 15 minutes have no fight at all.

## What I played
Live (500x900, then 1280x800):
- Splash ("Tap to start", with a tip), title, New run. New run asks for a second tap ("Tap again: replaces the saved run"). No tutorial appeared; the browser is shared, so it may have been seen before (inferred).
- Starting draft, "keep 4 of the 6": first six had no Gold. I kept Spymaster's Lodge, used the free reroll (it redraws the other five), and took Bonehurler (Silver, 2x2 siege), Barrow of Wights (Bronze, 2x1 melee) and Crossroads Market (economy). No Gold or 3x3 building was offered in either draw, so I never placed a 3x3.
- Map: 13 floors, boss rule line pinned at the bottom ("Boss rule: Swarm Lord. Its spawners send 1 extra unit, each with 60% health."). Both floor-1 battles I scouted were training Echoes ("recorded by a test bot ... does not react to you"), labelled Prototype.
- Floor 1, Vesper Lark (Echo): won in round 17 (details below). Battle report, then the reward screen: I took Bonehurler version B (+25% damage, permanent).
- Map again: exactly one reachable floor-2 node, also an Echo (Quill Marshal). Boss scout: The Ashen Warlord, tower 6,250, Swarm Lord, "strongest spawner arrives at level 4".
- Floor 2 loadout and round 1 at 1280x800, then I stopped. The run is saved at floor 2, round 2, with 3 of 3 lives. I did not press Quit. I stopped for time: the first markets are on floor 5, three battles away, so I never saw a market, the relic shelf or a rule relic live.
- 3D did not load: "Flat view: 3D couldn't start on this device" at both sizes. All combat was the 2D lane at speed x4.

Sim (first pass, unchanged):
- Headless run A (seed 1010): Wraithspire (Gold, 3x3), Runecaster's Vault, Soul Market, Ironhide Stockade. Boss rule: Last Stand.
- Headless run B (seed 2020): first six all Bronze with no aura; rerolled and took Dawn Cannon, Spymaster's Lodge, Nightblade Den, Frostfang Bazaar. Boss rule: Swarm Lord.
- Smart-bot sims: 300 runs each on 7x7, 7x7 with the bot centred, and 5x5; 200 runs each for every rule relic; traced runs; one smaller-start 7x7 variant.

## Battles and runs
Floors are counted from 1 here (run.js counts from 0).

Live run (my choices, 500x900): 1 win, 0 losses so far, stopped at floor 2 round 2.
- Floor 1, Vesper Lark (Echo, 4,000 tower): won in round 17. My tower stayed at 4,000 / 4,000 the whole battle. The enemy tower went 4,000 (rounds 1 to 5), 3,705 (after 6), 3,299 (7), 3,284 (8 to 10, three rounds with no damage at all), 3,230 (11), 2,238 (12), 2,126 (13), 1,883 (14), 1,522 (15), 1,088 (16), 0 (17).
- What it looked like: every round the Echo's units bunched at its own tower and my units met them there. Not one enemy unit reached my tower in 17 rounds. Its Frostwings (flyers) were safe from my Bonehurler (can't hit flyers) and didn't matter.
- What broke it open: Bonehurler to level 5 and a second Bonehurler in round 11, then 3 units per spawn at levels 3 and 6. Overtime (from round 8, +10% a round, +100% by round 17) only helped me, because the Echo never attacked.
- Report: Bonehurler Lv 6 did 40,339 of about 59,700 damage (carry share 0.68). Spymaster's Lodge auras "added about 6,221" and "about 1,068". Crossroads Market earned 225 gold. The Echo's base was revealed: 11 buildings at level 1 to 3 (Grunt Warrens, Cinder Crypt, Frostwing Aerie, Spymaster's Lodge), gold mine Lv 1.
- My board at the end: 15 of 49 tiles used, 34 empty.
- Floor 2, Quill Marshal (Echo): round 1 only. It sent nothing in round 1.

Echoes and the sims (inferred from the code, not changed): Echoes are put on map nodes by run-ui.js (`Echo.assign` when the map shows), not by run.js. So the Node sims below fight the AI on every node, while a live player meets Echoes on any normal battle that has a match. The sim's early-tier numbers don't describe what a live player fights on floors 1 and 2.

Run A (sim, my choices, bot inside battles): 1 win, 3 losses, ended on floor 6.
- Floor 1, Border Militia: won in round 15. Neither tower moved until round 10. Wraithspire went down only in round 8. 29 empty tiles at the end.
- Floor 2, Bloodtusk Raiders: lost in round 17. Three Doomflinger Pits (3x3 Gold); my tower went from 3,889 to 0 in one round. Its tower was never touched.
- Floor 4: the only road led into an elite (Runelord's Vanguard) on 2 lives. Lost in round 19, 4,000 to 3,436 to 0 in two rounds.
- Floor 6, Border Militia (mid): lost in round 24. Run over with 55 crowns unspent: my path never reached a market.
- After floor 1, the map gave me exactly one reachable stop four times in a row.

Run B (sim, my choices): 5 wins, 3 losses, ended on floor 12 of 13.
- Won floors 1, 2, 4 and 5 in rounds 9 to 10. First market (50 crowns): bought both 20-crown buildings.
- Floor 5 reward: Doomflinger Pit (3x3). The bot never saved the 110 gold to place it.
- Floor 6 elite: won; the relic was handed out at random (Lone Banner). Second market: Ferryman's Coin on the shelf at 80; I bought other things.
- Floors 8, 10 and 12: lost, two of them without touching the enemy tower. On floor 12 the scout named Grunt Warrens as the strongest spawner (level 3); the enemy actually pumped Dawn Cannon to level 8. Out of lives one floor before the boss.

Smart-bot sims (300 runs each, seeds from 1):

| Build | Run wins | 1st battle | Rounds | Reach OT | Losses in OT | Shutout losses | Wins with my tower above half | Early / mid / late / elite / boss |
|---|---|---|---|---|---|---|---|---|
| Ninth playtest report, 5x5 (reference; a later rerun gave 65%) | 62% | 62% | 12.0 | 76% | 89% | 42% | 96% | 75 / 81 / 83 / 66 / 89 |
| Ninth plus strongest spawner and new OT (reference) | 50% | n/a | n/a | n/a | n/a | n/a | n/a | 72 / 85 / 80 / 71 / 74 (68 with a boss rule) |
| Live, 7x7 (main) | 46% | 64% | 12.2 | 90% | 83% | 53% | 95% | 73 / 85 / 81 / 68 / 67 |
| Live, 7x7, bot centred for 7x7 | 46% | 65% | 12.1 | 91% | 83% | 53% | 95% | 73 / 85 / 81 / 68 / 67 |
| Today's rules on 5x5 (Gold 2x2) | 46% | 63% | 12.4 | 91% | n/a | 48% | 96% | 72 / 85 / 80 / 71 / 68 |

"Shutout loss" means none of my units hit the enemy tower in that battle. All rows are AI enemies only (no Echoes).

## Scorecard (ninth to tenth)
- Choice depth 3 to 3: live, the reward screen is a real choice (one of three buildings with a 10-crown reroll, or a permanent A/B upgrade for a building I own, or +15 crowns to skip). But the map gave me one road again (live and sim), placement had no pressure (34 of 49 tiles empty, live), and the elite relic is still random (sim).
- Compounding and synergy 4 to 4: live, the +25% damage upgrade showed up in the next battle's card (Bonehurler 45 to 56.3 damage), and Spymaster auras stacking on the carry were visible in the report. The carry did 68% of the damage (live), in line with 0.65 to 0.82 in the sims. Rule relics: unseen live, noise-sized in the sims.
- Readability 3 to 4: judged live this time. The battle report answers "why did I win": damage and kills by building, what each aura added, what the economy earned, damage dealt and taken by type, tower shots counted, and the enemy's base revealed. Building cards show every number, the next level and the next milestone. Held back from 5: overtime is shown only in build-phase text, never on the lane; units are 8 to 10 px dots; "Partner: Inactive" doesn't say what's missing; and the player sees dev text ("Placeholder", "Drafted version, not in the demo yet", "Battlefield modifier: none yet (not built)").
- Run shape and pacing 3 to 2: live, my first battle was 17 rounds with my tower never touched and three rounds where nobody's tower moved. That's the dead stretch I hate, and it's the first thing a new player meets. The sim's climax (boss 67%, the hardest fight) still stands, but I couldn't reach it live. One live battle is a small sample (inferred), but both floor-1 nodes I scouted were Echoes.
- Challenge and mastery 3 to 3: the sims are harder (46% run wins) with blowout losses (53% shutouts). Live, floor 1 offered no challenge at all, so it doesn't move the score either way.
- Replay pull 4 to 4: the build starts now. A boss rule rolled per run, five rule relics (sim) and Echoes of other players' runs are all good reasons for run 20. The training Echoes I met were too passive to pull me back on their own.

## Difficulty findings (sim)
- Headline: the 7x7 board moved nothing. 46% run wins on 7x7 and 46% on 5x5 with the same rules, every tier within 3 points. Against 50% for the ninth-round reference, the 4-point gap is the rule relics, the 20-crown deals and the boss rules together, about the size of the noise (inferred).
- Why the board didn't matter: the smart bot is gold-bound, not space-bound. On 7x7 it ends a battle with 33 empty tiles on average and never fewer than about 23 (on 5x5: 14 and 8). In 0 of about 1,500 traced battles did the board fill up. Live agrees: 34 empty tiles at the end of a 17-round battle.
- 3x3 Gold buildings: placed 73% of the time when loaded, median round 8; those battles were won 84% against 73% without one (part selection, inferred).
- Smaller start on 7x7 (centre 3x3, 3 tiles a round, placeholder test): 48% run wins, about 9 empty tiles at the tightest, but 3x3 Golds placed only 45% of the time (median round 11).
- The curve now ends on its hardest fights: early 73, mid 85, late 81, elite 68, boss 67. The ninth playtest's "the boss is the easiest fight" is fixed.
- Boss rules: Last Stand 71% (100 boss fights), Swarm Lord 64% (105); within noise (inferred).
- Strongest spawner: floors 11 and 12 81%, elites 66%, boss 67%. The enemy's best building still averages level 3.8 to 4.3 on every tier, against the player's 6.1 to 6.8.
- Early wall: first battle won 65%; early battles cause 222 of 559 lost battles (40%). These are AI battles; live floors 1 and 2 were Echoes instead.
- Run deaths (162 lost runs): boss 67, normal battles 62, elites 33.
- Overtime from round 8 at +10%: 90% of battles reach it (76% before); 83% of losses happen in it. Half of all battles have no tower below 90% until round 7. Losses take a median 4 rounds from 90% tower life to dead; 29% take 2 rounds or fewer.
- Carry share: early 0.65, mid 0.73, late 0.78, elite 0.70, boss 0.82 (live floor 1: 0.68).
- Rule relics owned from the start (200 runs each, baseline 45%):

| Relic | Run wins | Note |
|---|---|---|
| Lone Banner | 49% | the only one above noise, just; battles 1 round shorter |
| Lattice Compass | 44% | on 7x7 there's room to touch the carry without diagonals |
| Ferryman's Coin | 43% | the bot never sells, so this is noise (about ±3 points) |
| Kinship Rune | 42% | |
| Pathfinder's Chalk | 42% | the bot never needs rubble on 7x7 |

- Bot limits: the smart bot never sells, never plans around rubble and never places for partners, so the relic numbers are a floor (inferred). A good relic should still show in a simple bot; only Lone Banner does.

## Phone layout findings (500 wide)
Seen live:
- Fine: splash, title, Settings, Run history, the starting draft (cards with icons, tap for a full detail card), the map (13 floors scroll; boss rule line pinned at the bottom), the scout panel, the loadout, the battle report (tables fit, no sideways scroll), the reward screen.
- Build phase: the whole 7x7 grid fits at 500 wide, with locked tiles drawn as stone. The detail card sits under the grid, so after tapping a building you scroll to read it.
- Still there from the ninth playtest: the build menu scrolls sideways and cuts the 4th card at the edge; during combat about 390 px of empty dark space sits under the lane.
- 2D units are 8 to 10 px. Mine are blue circles, the enemy's orange-red triangles with a faction-colour dot; cloaked units are drawn faded. All enemy unit types are the same triangle, so a Frostwing looks like a Grunt.

At 1280x800 (live): map, scout and loadout are centred and fine (the scout panel covers the lower map and the boss line while it's open). Build phase shows all four build cards in a row and the detail card beside the grid, but the grid's bottom rows sit under the footer at 800 tall, so you scroll. "Start round" stays bottom right in the footer in both phases (the ninth playtest's jumping button is gone). Combat leaves about 290 px empty under the lane.

## Fix check
Seen live unless marked.

The dead build (first-pass bug 1): fixed by 5f3292d. New run, the draft, the map, battles, the report and rewards all work.

Changes in this round:
- Bigger bases (7x7, centre 5x5, 2 tiles a round): works. Every tile was open by round 13. Space never mattered (34 of 49 empty at the end).
- Gold 3x3: not seen live (no Gold offered in my draft or reward). Works in sim.
- Build hint for an unplaced big building: works for 2x2 ("Leave a 2×2 space for Bonehurler"). The 3x3 wording was not seen.
- Overtime from round 8 at +10%: works. "Overtime starts next round" in round 7, then +10% a round in the build-phase text, up to +100% in round 17. Not shown during combat.
- Boss rules: works. The map line and the boss scout both show Swarm Lord.
- Strongest spawner ramp: the boss scout says "Its strongest spawner arrives at level 4". The floor 11 and 12 lines were not seen live; works in sim.
- First market at 20 crowns: not seen live (no market reached). Works in sim.
- Five rule relics: not seen live (no market or elite reached; Relics 0). Work in sim, effects small.
- Echoes (training Echoes, "Prototype"): work as described. Both floor-1 nodes I scouted and the floor-2 node were Echoes, and the report reveals the Echo's base.

Playtest-9 bugs:
1. Tower shots count in "Damage dealt": fixed (the report's "Other (tower, burn, reflect)" row showed 690).
2. 3D failing silently: fixed ("Flat view: 3D couldn't start on this device" on the lane).
3. Enemy units in faction colour: fixed (side colour fill, faction as a centre dot).
4. Placing hint reading as an error: fixed ("Placed Bonehurler. Another costs 94, you have 75.").
5. Run-end "the run is saved" label: not seen (no run end). Mid-run it correctly says "Back to the title screen (the run is saved)".
6. Quit skipping the report: not tested (I didn't quit a battle).

## The 3D lane
Did not load at 500x900 or at 1280x800. The note says so on the lane, so it no longer fails silently. Nothing to judge.

## What worked
- The battle report. "Spymaster's Lodge: aura added about 6,221 damage" next to "Bonehurler Lv 6: 40,339" is exactly the math I want: I know what my support pieces earned, not just my carry. Revealing the Echo's real base after the fight is a good reward for reading it.
- The reward screen. One of three buildings, or a permanent A/B upgrade on a building I own, or +15 crowns. Taking +25% damage on my carry and seeing 45 become 56.3 on the next battle's card is a small "my build got better" moment.
- The scout and boss line. The boss rule sits on the map from the first screen, and the boss scout tells me its tower life and the level of its best spawner.
- Small honest hints: "Leave a 2×2 space for Bonehurler", "Placed Bonehurler. Another costs 94, you have 75", "No spawners yet. Nothing will defend your tower."

## Top 3 problems, ranked
The ninth-to-tenth first pass ranked "the live build doesn't start" as problem 1. **It is fixed** (5f3292d), and it changes the ranking: with the build running, the first live battle showed a new top problem.

1. **Early Echo battles are a dead stretch.**
   - What happens (live): both floor-1 nodes I scouted were training Echoes. Mine never got a unit to my tower in 17 rounds, three rounds in a row nobody's tower moved, and overtime only helped me. The Echo "does not react", so there's nothing to out-think. The sims can't see this, because Echoes are assigned only in run-ui.js (inferred from the code).
   - Why it bothers me: the first 20 minutes decide whether I start run 2. A long fight I can't lose is the opposite of "fair but hard".
   - Recommended fix: serve an Echo only if its recording shows pressure (for example it damaged the enemy tower by round 8, or its strength is at least yours), and add Echo nodes to the Node sim so tier numbers include them. Cost: small to medium (echo.js match, tools/make-echoes.js, the sim harness).
   - Alternative: keep floor 1 on the AI and show Echo nodes on the map with their own icon, so an Echo is a road you choose, not the default. Cost: small to medium (echo.js assign, run-ui.js map).
2. **The bigger board added space nobody needs.**
   - What happens: 7x7 and 5x5 give the same run wins (46%, sim). The bot ends battles with about 33 empty tiles; live I ended with 34 of 49 empty. Placement is "put the auras next to the carry", which always fits. Lattice Compass and Pathfinder's Chalk, two of the five new relics, are about space and do nothing (44% and 42%, sim).
   - Why it bothers me: placement is the base-builder half of the game. A choice with no pressure isn't a choice.
   - Recommended fix: build the planned battlefield modifiers (rubble islands, a narrow or split board on some floors), so the big board is the relief and space bites where it's blocked. The boss scout already says "Battlefield modifier: none yet (not built)". Cost: medium (run.js, data.js grid shapes, sim.js canPlace, run-ui.js scout).
   - Alternative: tune the placeholder start (centre 3x3, 3 tiles a round). The squeeze comes back (about 9 empty tiles at the tightest, sim), but 3x3 Golds get placed only 45% of the time instead of 73%. Cost: small (data.js CFG).
3. **The rule relics don't change runs** (sim only; not seen live).
   - What happens: owned from the start, they score 42% to 49% against 45% (sim). The elite relic is picked at random, so you can't aim for one. Carry share is unchanged.
   - Why it bothers me: a relic that changes a rule should bend my build (Snecko Eye, a Path of Exile keystone). Today it's a footnote, and live I couldn't even reach one in 20 rounds of play.
   - Recommended fix: make the elite relic a 1-of-3 pick (two rule relics, one tag relic), and raise each rule relic's placeholder number until a build around it beats the baseline by 5+ points in the sim. Cost: small to medium (run.js finishBattle and offer, run-ui.js reward screen, data.js CFG).
   - Alternative: keep the numbers and add a line on each rule relic in the market that says what it would do for your pool ("2 of your auras would touch Dawn Cannon diagonally"). Cost: medium (run-ui.js shop cards).

## Bugs
1. **Fixed: the live demo couldn't start a run.** Was: src/ui.js line 178 had an extra `}` (from f259dfc), so ui.js failed to parse and no title button worked. Commit 5f3292d removed it; New run, the draft, battles and rewards work live.
2. **The scout names a "strongest spawner" the enemy doesn't lean on** (sim; may be intended). Steps: run seed 2020 to floor 12 (Bloodtusk Raiders). The scout says Grunt Warrens arrives at level 3; in the fight the AI's Dawn Cannon reached level 8 and did the work. "Strongest" is units times health and damage at level 1 (run.js spawnerPower), not the building the AI invests in. If intended, it's a design note.

No new bugs were found in live play. Two things that look wrong but are working as coded (readability, not bugs): a Barrow of Wights touching Crossroads Market (both Storm, other factions) says "Partner: Inactive", because its partner gift needs a touching spawner, while the Market does count the Barrow as its partner (+5 gold); and dev text ("Placeholder", "Drafted version, not in the demo yet", "not built") is shown to the player.

## Ways to raise each score
These are suggestions, not decisions. Each one aims at one point. Ranked by likely impact. Cost: small (a number or a line of UI), medium (a new rule or screen part), large (a new system).

**Choice depth (3 to 4)**
1. Elite relic as a 1-of-3 pick instead of random. Small to medium: run.js finishBattle and offer, run-ui.js reward screen.
2. Battlefield modifiers that change the board's shape on some floors (already in the design, "none yet"). Medium: run.js, data.js, sim.js canPlace, run-ui.js scout.
3. Give floor 1 at least two reachable floor-2 nodes, so the first road choice comes right after the first battle (live and sim both gave one road). Small: run.js map generation.

**Compounding and synergy (4 to 5)**
1. Tune each rule relic until a build around it is worth 5+ points in the sim (Lone Banner every 2nd round, Chalk 1.5x). Small: data.js CFG.
2. Give each rule relic one building it loves (an aura that grows per diagonal neighbour for Lattice, a cheap spawner that refunds itself when sold for Ferryman). Medium: data.js buildings, sim.js.
3. Add a row for an active rule relic to the battle report ("Lone Banner: 6 extra units, 1,240 damage"). The report already does this for auras, so it's a proven pattern. Small to medium: sim.js counters, ui.js report.

**Readability (4 to 5)**
1. Show overtime on the lane during combat ("Overtime +60%"), not only in build-phase text. Small: ui.js.
2. Say what a partner needs when it's inactive ("needs a touching Storm spawner from another faction"). Small: ui.js partner line.
3. Hide dev labels from players ("Placeholder", "Drafted version, not in the demo yet", "none yet (not built)"), or move them behind a debug setting. Small: run-ui.js, cards.js.

**Run shape and pacing (2 to 3)**
1. Fix the dead early stretch: serve only Echoes that pushed, or keep floor 1 on the AI (problem 1). Small to medium: echo.js, tools/make-echoes.js.
2. Soften the AI's floor 1 only (65% first-battle wins, 40% of lost battles are early, sim): a slower floor-1 AI or a 3,500-life floor-1 tower. Small: run.js stages[0].
3. Shorten the quiet opening: half of all battles have no tower below 90% until round 7 (sim), and live rounds 8 to 10 moved nothing. Try a lower early enemy tower or faster base income in rounds 1 to 4 only (placeholder numbers). Small: data.js CFG, run.js.

**Challenge and mastery (3 to 4)**
1. Cap the overtime push (for example at +80%) so losses stop collapsing in 1 to 2 rounds (29% today, sim). Keeps the owner's "earlier and smaller" push; only limits its top. Small: data.js CFG, sim.js.
2. Start the strongest-spawner ramp a little earlier (floor 8). The enemy's best building is still level 4 against the player's 6.5 (sim). Small: run.js peakFrom.
3. Make the scout's strongest spawner the one the enemy will actually invest in, so the player can counter what comes. Small to medium: run.js makeEnemy, run-ui.js scout.

**Replay pull (4 to 5)**
1. Let the player choose the boss rule at the start of the run (two cards, each with a small crown bonus). Small to medium: run.js newRun, run-ui.js map.
2. Add a "Relics found" and "Echoes beaten" list to Run history, so relics and Echoes become things to collect. Small to medium: chronicle.js.
3. Make training Echoes from the strongest bot runs per floor, so an Echo feels like a rival, not a recording. Small to medium: tools/make-echoes.js.

## Critic's open questions
- Should Echoes be the default on early floors, or a road the player picks? Live, both floor-1 nodes I scouted were Echoes, and the one I fought couldn't threaten me.
- Is the 7x7 board meant to give freedom (space never binds) or to keep placement a puzzle? Sims and live play both say it no longer binds.
