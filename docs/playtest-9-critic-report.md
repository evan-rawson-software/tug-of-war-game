# Ninth playtest: critic agent report (2026-12-18)

Played the GitHub Pages build (3080d75) with the owner's game-critic taste. In the browser I played 1 run at phone size (500x844) and looked at the loadout, battle, market and run-end screens wide (1280x800). I also ran whole runs headless in Node with copies of the game's own run.js, sim.js and data.js and the eighth playtest's harness: 100 to 200 runs per setting. Those are marked "sim". Nothing in the repo was changed. Anything I worked out rather than saw is marked "inferred".

**Verdict: Would try a few runs.** The scout and the battle report now tell the truth, and they taught me why I lost. But the new 3D lane never showed up for me, the 2D lane still reads as dots, and the run got harder without getting a climax: the overtime push mostly hurts the player.

## What I played
- Browser run, phone (500x844): the start offer was Ember Range, Rimefiend Gallery, Pale Sanctum, Brimstone Altar, Spymaster's Lodge and Nightblade Den. I kept Rimefiend Gallery, then used the free reroll. It redrew all 5 other cards (Pikeyard, Frostbreaker Hall, Grunt Warrens, Bonehurler, Barrow of Wights). I kept Frostbreaker Hall, Bonehurler and Pikeyard.
- Floor 1 (Border Militia): played to the end. Lost in round 17.
- Floor 2 (Deepdelve Clan): played 4 rounds wide, then quit (counted as a loss).
- Floor 3 market: sold Ember Range to afford the cheap Gargoyle Perch.
- Floor 4 (Ashen Host): quit in round 1 on my last life to reach the run-end screen.
- Honest caveat: I quit 2 of 3 battles. Only floor 1 was played out. 0 wins, 3 losses, 4 of 13 floors.
- Wide (1280x800): looked at the floor 2 loadout, the floor 2 battle (build phase and combat), the floor 2 reward screen and the run-end screen.
- **The 3D lane never appeared, at either size.** Only the 2D lane drew. See "The 3D lane" below.
- Not seen live: the Tempering Anvil, events, elites and the boss. I scouted a floor 8 and a floor 10 elite from the map.
- Sim: smart 200, test 100, smartElite 200 (seeds from 1). Then 11 placeholder tests of 200 runs each.
  - "test" bot: the repo's own test bot. It spreads gold and rarely upgrades.
  - "smart" bot: picks by a rating table and puts most gold into its best spawner.
  - "smartElite": smart, and it routes into elites when it can.
  - None of the bots use the free start reroll.

## Battles and runs
- Floor 1 (Border Militia, Humans): Rimefiend Gallery plus 4 Frostbreaker Halls touching it (partner "Active (Frostbreaker Hall, Frostbreaker Hall, Frostbreaker Hall)"), and 2 Pikeyards. Bonehurler (2x2) never fit: "No room for Bonehurler (2×2)" for all 17 rounds. Both towers were untouched until round 10. Then overtime ramped from +25% to +200%, and my tower went 4,000 to 3,246 to 2,466 to 1,491 to 1,150 to 76 to 0. The enemy tower ended at 4,000 of 4,000. A shutout.
- The report showed why at once: "Damage taken by type: Piercing 30,837". The enemy had 5 Ember Ranges at Lv 3 (Piercing, strong vs Light) against my Light-armored Rimefiends. "Enemy base revealed" listed "Gold mine Lv 6 · Tower Lv 0". My Rimefiend Gallery did 22,446 of my 30,636 damage (73%).
- Floor 1 reward: I took Cinder Crypt because its units wear Medium armor ("resists Piercing"). That was a real lesson from the report.
- Floor 2: Bonehurler first this time, then Cinder Crypt (Undead pair, "Reanimation Undead 2"), Pikeyard under the Bonehurler (Earth partner), Rimefiend. Quit at round 5 with both towers full.
- Floor 3 market: I had 20 crowns (two loss rewards of 10). Every item cost 25 or more. I sold Ember Range for 20 to buy Gargoyle Perch for 25.
- Floor 4: quit on the last life. Run-end: "Battles won 0, Battles lost 3, Crowns earned in the run: 50. Floors climbed: 4 of 13."
- Sim, whole runs (seeds from 1):

| Bot | Runs | Run wins | Battle wins | Reach overtime | Losses in overtime | Shutout losses | First battle won | Reached boss |
|---|---|---|---|---|---|---|---|---|
| test, 8th | 100 | 3% | 46% | 87% | n/a | n/a | 54% | 11% |
| test, 9th | 100 | 2% | 48% | 85% | 93% | 62% | 52% | 11% |
| smart, 8th | 200 | 75% | 83% | 71% | 93% | 49% | 69% | 78% |
| smart, 9th | 200 | 62% | 78% | 76% | 89% | 42% | 62% | 70% |
| smart, routes into elites, 8th | 200 | 78% | (elites 78%) | 71% | n/a | n/a | 69% | 80% |
| smart, routes into elites, 9th | 200 | 63% | (elites 68%) | 75% | 88% | 40% | 62% | 70% |

"Shutout loss" means none of my units hit the enemy tower in that battle.

## Scorecard (eighth to ninth)
- Choice depth 3 to 3: the free reroll is a real tool and the first market now has three things to want. But the reroll throws away every card you didn't keep, the first market is out of reach after two losses (20 crowns, cheapest item 25), the map twice gave me exactly one reachable node, and the loadout is still "take everything".
- Compounding and synergy 4 to 4: partners, auras and faction pairs still stack and show on the cards. Still one building does most of the work (carry share, the share of damage from your top building, is 0.67 early to 0.79 at the boss; my Rimefiend did 73%).
- Readability 3 to 3: before and after the fight is now good (real tower life, "4 kinds of building", "Its buildings arrive at level 2", tower hits in "Damage taken"). During the fight it is still poor: 8 px dots, enemy units filled with their faction colour (Humans are blue, the same as my side), one triangle for every enemy unit, and nothing on the lane says overtime is on. The 3D lane that should fix this did not load.
- Run shape and pacing 3 to 3: the curve is flatter but still upward (early 75%, mid 81%, late 83%, boss 89%). Battles average 12 rounds and 76% reach overtime (71% before). My floor 1 battle ran 17 rounds, and nothing happened to either tower for the first 10.
- Challenge and mastery 3 to 3: harder overall (smart 75% to 62% run wins) and shutouts are down (49% to 42%). But 96% of wins end with my tower above half life, so battles are still blowouts. One enemy level is a cliff (boss Lv 3 drops boss wins from 89% to 31%). No difficulty tiers yet.
- Replay pull 4 to 4: the free reroll and three cheap market items make run 2 start differently. Unlocks are not built, and the run-end screen says so.

## Difficulty findings (sim)
- Headline: smart run wins fell from 75% to 62%. Battle wins by tier: early 75%, mid 81%, late 83%, elite 66%, boss 89% (eighth: 78, 82, 93, 73, 96).
- What did it: "arrive upgraded" (enemy levels 1/1/2/2) costs 9 run-win points (lv 1/1/1 test: 71%). Almost all of it lands on late (91% to 83%), boss (95% to 89%) and elites (73% to 66%). Early and mid are unchanged.
- The overtime push costs another 7 points (push off: 69%). It hurts the player more than the enemy (inferred: the smart bot is usually ahead on board, so a bigger damage multiplier mostly speeds up the side that is already winning, and the bot loses more of the battles it would have stalled to a draw).
- The early wall is still there. Early battles take 140 of 339 lives lost (41%). The first battle is won only 62% (test bot 52%). Shrinking the early enemy pool from 4 to 3 moves early wins only from 75% to 77%, so the early wall is not about enemy variety (inferred).
- Run deaths (smart, 76 lost runs): mid 26, late 21, boss 16, elite 12, early 1. Early takes lives; mid and late end runs. The boss now ends 16 runs (8%), up from 6.
- The enemy still does not grow where it counts. The enemy's best building averages level 3.8 to 4.1 on every tier; the player's best averages 6.4 to 7.1. Arrive-upgraded raises the floor of the enemy's buildings, not its peak.
- Overtime: 76% of battles reach it, 89% of losses happen in it. Average battle 12.0 rounds (13.1 with the push off). Shutout losses 42% (50% with the push off). So the push does cut shutouts by 8 points. That is the one thing it fixes.
- Blowouts: only 4% of smart wins end with my tower below half life. In 43% of wins the enemy never hit my tower.

## Placeholder findings (sim, smart bot, 200 runs each)
Placeholders tested: enemy start levels (L), overtimePush, overtimeFrom, boss startLevel, boss mistake and pool, early poolSize. These numbers are evidence only.

| Setting | Run wins | Reach OT | Losses in OT | Shutout losses | Early / mid / late / elite / boss wins |
|---|---|---|---|---|---|
| Current (levels 1/1/2/2, push +25% a round from round 10) | 62% | 76% | 89% | 42% | 75 / 81 / 83 / 66 / 89% |
| Levels 1/1/1 (no arrive upgraded) | 71% | 71% | 93% | 42% | 75 / 81 / 91 / 73 / 95% |
| Levels 2/2/2 (mid also level 2) | 59% | 78% | 84% | 44% | 75 / 67 / 87 / 65 / 90% |
| Boss level 3 | 22% | 72% | 72% | 49% | 75 / 81 / 83 / 66 / 31% |
| Boss level 3, boss mistakes 30% | 22% | 73% | 74% | 49% | 75 / 81 / 83 / 66 / 31% |
| Boss level 3, boss pool 6 | 30% | 73% | 74% | 50% | 75 / 81 / 83 / 66 / 42% |
| Push off | 69% | 77% | 89% | 50% | 77 / 84 / 87 / 73 / 89% |
| Push +10% a round | 66% | 75% | 88% | 45% | 75 / 85 / 87 / 67 / 88% |
| Push +50% a round | 59% | 74% | 87% | 44% | 73 / 81 / 82 / 64 / 89% |
| Overtime from round 8 | 63% | 94% | 95% | 41% | 75 / 80 / 83 / 66 / 92% |
| Overtime from round 12 | 64% | 49% | 81% | 46% | 75 / 83 / 85 / 67 / 88% |
| Early enemy pool 3 | 61% | 74% | 86% | 47% | 77 / 82 / 83 / 63 / 85% |

- A whole enemy level is too coarse a dial. Moving one tier up by one level swings that tier by 8 to 58 points (mid 81% to 67%, boss 89% to 31%). The boss AI's mistakes don't matter at level 3; its pool size does a little.
- The push trades about 1 round per battle (13.1 to 12.0) for 7 run-win points and 8 fewer shutout points. Doubling it shortens battles by only half a round more.
- Starting overtime earlier (round 8) just puts 94% of battles into overtime. Later (round 12) halves overtime battles and barely changes wins.

## Phone layout findings (500x844)
- Solid run bar on phones: works. Lives, crowns, relics and pool sit in a clean top bar.
- The battle lane at phone size is about 380 px tall in combat with about 340 px of empty dark space under it. In the build phase the lane shrinks to about 150 px and units become specks.
- The build menu scrolls sideways and cuts the first and last card in half ("imefiend ery"). It works, but a 5th or 6th building is off screen by default.
- Reward and market screens: no overlap seen this time. The Skip button sits in the bottom bar.
- Wide (1280x800): three-column loadout cards, a one-line footer, a wide lane with the same small dots. The "Start round" button jumps from the right to beside Quit when the footer hint goes away. Small, but it moves under your thumb.

## Fix check
Changes:
- Tower hits counted in "Damage taken": works. Floor 1 "Other (tower, burn, reflect) 570" taken, and the Piercing row (30,837) included what hit my tower.
- Building size in the info card: works. After Turn, the detail card said "Humans · Earth · Spawner · Bronze · 2×1".
- Quit lapse message: not seen (I always confirmed at once).
- Two-tap windows 6 s: the market's "Tap again to sell" worked. I did not time it.
- No unusable reroll: works. The start draft offers "Free reroll (once)" and then hides it.
- Solid run bar on phones: works.
- Enemy buildings arrive upgraded: works. The floor 10 elite scout said "Its buildings arrive at level 2". The floor 8 elite (shown floor 8 is the mid stage, because floors count from 0 in run.js) did not, which matches the stage table.
- Overtime pushes armies: works. "Overtime starts next round", then "Overtime: every unit on both sides deals +25% damage this round, more each round", up to +200% in round 17. Nothing shows it during combat.
- Scout shows enemy tower life and kinds: works ("Enemy tower: 4,000 life", "it brings 4 kinds of building and may place more than one of each").
- Free start reroll: works, but it replaces all 5 unkept cards.
- First market 2 Bronze at 25 and 1 relic at 40, all buyable: works ("First market deal: 25 crowns instead of 40", "First market deal: 40 crowns instead of 80"). A player who lost both early battles arrives with 20 and can buy nothing without selling.
- 3D lane: not seen. See below.

## The 3D lane
- What I saw: no 3D lane at 500x844 or 1280x800. The 2D lane drew every time: flat trees as circles, a flat lane, two grey towers. The 2D/3D toggle button was not on the page.
- Why (inferred from code): ui.js line 264 hides the toggle when `window.Lane3D` is missing or the 3D view broke on start. Both happen silently. Two likely causes: the test browser has no WebGL (lane3d.js line 765, `webglOk()`, then `create` returns null), or the three.js module from cdn.jsdelivr.net did not load (index.html line 295). The page console had errors or warnings that the browser tool withheld from me, and I may only open the game's own address, so I can't say which. I could not render it another way (no local browser, no packages allowed).
- So I cannot judge whether 3D lets you tell units, sides and damage apart. Everything below about the lane is about the 2D fallback.
- 2D fallback, sides: my units are circles with a blue ring, enemy units are triangles with an orange ring. The fill is the faction colour, so an enemy Humans army is blue inside, the same blue as my tower flag and my HP bar.
- 2D fallback, unit types: every enemy unit is the same triangle. Ember Archer, Pikeman and Winterguard Knight look identical. I could only tell what was there from the "Enemy units seen" list below the grid.
- 2D fallback, damage: tiny health bars above some units, no damage numbers, no hit flashes I could see at speed x4. Tower damage shows only in the top bars.
- What the 3D lane must answer when it does load: can I tell my side from theirs without colour? Can I tell an archer from a knight at phone size? Can I see which unit is hitting my tower?
- Suggestions: ship three.js with the game instead of a CDN, so the only failure left is "no WebGL". When 3D can't start, say so once in the menu ("3D view off: this browser has no WebGL"). Ask the next playtest to include one screenshot of the 3D lane from the owner's phone, so the critic can judge it.

## What worked
- The battle report is now a teacher. "Damage taken by type: Piercing 30,837" plus "Enemy base revealed: 5 Ember Ranges Lv 3" told me exactly why floor 1 died, and the next reward offered a Medium-armor answer. That is the loop I want: die, read, adapt.
- The scout tells the truth before the fight: "Enemy tower: 4,000 life", "4 kinds of building and may place more than one of each", "Its buildings arrive at level 2".
- The unit card is a full build sheet: "Spawns 3 Rimefiends", "Abilities: Slow on hit, Sunder", "Partner ... Active (Frostbreaker Hall, Frostbreaker Hall, Frostbreaker Hall)", "Next, Lv 7: HP 374, DMG 88.4. Every 3rd level adds a unit."
- Overtime is announced clearly between rounds, with the exact number.
- The run-end "road" log still reads as one story: "Lost a life to Border Militia (+10 Crowns)", "Sold Ember Range for 20 Crowns", "Bought Gargoyle Perch".

## Top 3 problems, ranked
1. **The run got harder, not more climactic.**
   - What happens: smart run wins fell from 75% to 62%. The curve is still upward: early 75%, mid 81%, late 83%, boss 89%. Early battles take 41% of lost lives and the first battle is won only 62%. The enemy's best building stays near level 3.8 all run while mine sits near 6.5. The only new dial, a whole enemy level, is a cliff: boss level 3 means boss wins 31%.
   - Why it bothers me: a run should end on its hardest fight. Slay the Spire's Act 3 boss is the wall. Here the first floor is the wall and the boss is still the easiest fight in the run.
   - Fix to try: ramp the enemy's peak, not its floor, in finer steps: for example its best spawner gains +1 level every 2 floors, or only half its buildings arrive upgraded. Make floor 1 gentler on its own (a slower first AI or a 3,500 tower). Give the boss one rule to answer (the doc plans this). Test: smart near 85% early, 80% late, 60 to 70% boss, run wins near 60%.
2. **The overtime push ends stalls by rewarding whoever is already ahead.**
   - What happens: 76% of battles still reach overtime and 89% of losses happen there. Battles are only about 1 round shorter (13.1 to 12.0). Push off: 69% run wins; push on: 62%. Shutout losses fell 50% to 42%, which is good, but 96% of wins still end with my tower above half. On floor 1 nothing touched either tower for 10 rounds, then the enemy's archer stack melted my tower at +125% to +200% while its own tower never lost a point.
   - Why it bothers me: fair hard is fine. But ten quiet rounds and then a multiplier on the side that's already winning feels like a timer, not a fight I can read or answer.
   - Fix to try: make the push a catch-up instead of a multiplier for both: push only the side whose tower has lost more life, or push move speed and spawn rate instead of damage. Start the clock earlier but smaller (from round 8 at +10% a round). Show "Overtime +125%" on the lane during combat. Test: average battle near 9 rounds, shutout losses under 35%, run wins not lower than with the push off.
3. **The battle lane is still the weakest read, and the 3D lane did not arrive.**
   - What happens: 3D never loaded and the page gave no reason. The 2D units are 8 px dots; enemy fill uses the faction colour, so Humans enemies are blue like my side; every enemy unit is the same triangle; no damage numbers; about 340 px of empty space under the lane on phones.
   - Why it bothers me: I play for the numbers, and the numbers before and after the fight are now good. But the fight is the one part of the game I watch for minutes, and I can't see who is beating whom or why until the report.
   - Fix to try: bundle three.js and say why when 3D is off. In 2D, fill units with the team colour and show the faction as a thin ring; give each role a shape (melee, ranged, flyer, siege); flash hits on the tower; use the empty phone space for a live "your tower took X from Y this round" line.

## Bugs
1. Your tower's own shots never count in "Damage dealt by type". Steps: play floor 1 to a loss with the tower upgraded twice while enemies sit at your tower for 6 rounds. The report says "Other (tower, burn, reflect) 0" under Damage dealt, while Damage taken shows "Other 570" from the enemy tower. Cause: sim.js line 470 calls `dealDamage(st, null, best, ...)` for tower shots, and line 283 only adds to `dealt` when there is an attacker.
2. The 3D lane fails silently. Steps: open the build in a browser where 3D can't start (here, the cloud test browser). No 3D, no 2D/3D toggle, no message. ui.js line 264 hides the toggle for both "never loaded" and "broke on start".
3. Enemy units use their faction colour as fill. Steps: fight Border Militia (Humans). Enemy triangles are blue inside, the same blue as your own side's flag and life bar. Only the thin ring and the shape tell sides apart.
4. After a successful placement, the placing hint turns into an error for the same building. Steps: place Bonehurler, or place Pikeyard with little gold left. The hint at once says "No room for Bonehurler (2×2)..." or "Pikeyard costs 63, you have 15...". It reads as if the placement failed.
5. The run-end screen keeps "Back to the title screen (the run is saved)" in the top bar after the run is over. Small wording issue.
6. Quitting a battle skips the battle report and goes straight to the reward. If that is meant, fine; it means a quit teaches nothing.

## Ways to raise each score
These are suggestions, not decisions. Each one aims at one point. Ranked by likely impact. Cost: small (a number or a line of UI), medium (a new rule or screen part), large (a new system).

**Choice depth (3 to 4)**
1. Let the free reroll replace only the cards you mark, so a good card is not lost with the bad ones. Small to medium: run-ui.js start draft, run.js draw.
2. Make sure the first market has one item a two-loss player can buy: loss reward 13 instead of 10, or one cheap item at 20. Small: run.js RUN_CFG (crowns on a loss, firstShopCheap).
3. Make every floor offer at least 2 reachable nodes. I had exactly one reachable node after floor 1 and after the floor 3 market. Small to medium: run.js map links.

**Compounding and synergy (4 to 5)**
1. A second-carry reward: a bonus that grows with the number of buildings at level 3 or more, so spreading upgrades competes with one carry (carry share 0.67 to 0.79 today). Medium: sim.js bonus code, data.js.
2. Relics that change a rule, not a number (for example "auras also touch diagonally"). Medium: run.js relic list, sim.js adjacency.
3. Warn in the loadout when a 2x2 building is in the loadout ("place it first"), or let the first 2x2 always fit. Bonehurler never fit in my 17-round floor 1. Small: ui.js build hint.

**Readability (3 to 4)**
1. Team colour as the unit fill, faction colour as a ring, and one shape per role. Small: ui.js 2D lane drawing (and the same rule in lane3d.js).
2. An overtime banner on the lane during combat ("Overtime +125%"), and a tower hit flash with the attacker's name in the empty space under the lane. Small: ui.js.
3. Count your tower's shots in "Damage dealt" (bug 1), and add a small per-round tower life line to the report so the round-10 collapse is visible. Small to medium: sim.js tower shot, ui.js report.

**Run shape and pacing (3 to 4)**
1. Ramp the enemy's best building in finer steps than a whole level (+1 to its top spawner every 2 floors, or upgraded arrival on half its buildings). Medium: run.js stages, sim.js line 100. Target boss near 65%.
2. A boss rule the player must answer (planned in the doc). Medium to large: sim.js, run.js boss node.
3. A gentler floor 1 only: first battle 62% today. Try floor 1 AI delay 4 or a 3,500 tower. Small: run.js early stage.

**Challenge and mastery (3 to 4)**
1. Turn the push into a catch-up: push only the side that has lost more tower life, or push speed and spawns instead of damage. Medium: sim.js overtimePush (line 226).
2. Difficulty tiers (the doc's plan). Large: run.js, sim.js AI, title screen.
3. One in-battle answer per round, like a cheap one-round tower volley or a one-round shield. Medium: sim.js, ui.js battle footer.

**Replay pull (4 to 5)**
1. Unlock new buildings through account level, as planned. Large: new save data, title screen, data.js flags.
2. A daily seed with a shared score (floors, crowns, rounds). Medium: run.js seed, run-end screen.
3. Make the 3D lane load everywhere it can (bundled three.js, a clear "off" reason). A lane people want to watch is a reason to start run 20. Small to medium: index.html, lane3d.js, ui.js.

## Critic's open questions
- Is the 3D lane meant to replace the 2D lane on phones, and what should players without WebGL see?
- Should overtime decide a stall for whoever is ahead, or give the side that is behind a way back? Today it does the first.
