# Eighth playtest: critic agent report (2026-12-18)

Played the GitHub Pages build (2a314ae) with the owner's game-critic taste. In the browser I played 1 run at phone size (500x844) and looked at the loadout, battle and run-end screens wide (1280x800). I also ran whole runs headless in Node with copies of the game's own run.js, sim.js and data.js and the seventh playtest's harness: 100 to 200 runs per setting. Those are marked "sim". Nothing in the repo was changed. Anything I worked out rather than saw is marked "inferred".

**Verdict: Would try a few runs.** The new opening is a real choice and the enemy no longer wins on a hidden bank account, but the difficulty curve now runs backwards: the first floors are the hardest part of the run and the boss is the easiest.

## What I played
- Browser run, phone (500x844): drafted Sunfire Circle, Barrow of Wights, Lightning Rod and Gargoyle Perch from 6 Bronze cards. Lost floor 1, lost floor 2, skipped a reward, bought the cheap Bronze at the floor 3 market, then quit the floor 4 battle on my last life to reach the run-end screen. 0 wins, 3 losses, 4 of 13 floors.
- Honest caveat: I quit 1 battle (floor 4, counted as a loss). The other two I played to the end.
- Wide (1280x800): looked at the floor 4 loadout, the battle screen and the run-end screen.
- Not seen live: the Tempering Anvil, events (retag) and the boss. I read their code instead.
- Sim: smart 200, test 100, smartElite 100 and 200, smartNoAdv 200, smartGreedyTower 100 (seeds from 1). Then 12 placeholder tests of 200 runs each, and a start-offer count over 2,000 seeds.
  - "test" bot: the repo's own test bot. It spreads gold and rarely upgrades.
  - "smart" bot: picks by a rating table, keeps 3 spawners + 2 auras + 1 economy building, and puts most gold into its best spawner.
  - "smartNoAdv": smart, with the enemy's tower bonus (advTowerHp) removed. It now differs from smart only by that bonus.
  - "smartElite": smart, and it routes into elites when it can.
  - "smartGreedyTower": smart, and it buys tower upgrades in shops.

## Battles and runs
- Floor 1 (Glade Wardens): lost in round 10, 0 of 4,000 against 3,912 of 4,000. My tower took damage from round 1. The enemy tower was untouched until overtime. The report said "Overtime took 88 life from your tower and 88 from the enemy's". The enemy's Stormbow Lodge Lv3 did 9,409 damage. The report explained the loss well. Nothing warned me before it.
- Floor 2 (Glade Wardens again): Sunfire Circle with a Lightning Rod on each side and Ember Range touching it (Fire partner, "Active (Ember Range)"). After round 9 I was well ahead: the enemy tower was at 2,421 of 4,150 and mine was at 3,320 (I raised its max to 4,600 that round; it does not heal). Then I lost in round 13. The enemy's Nightblades rose from 6 a round to 15, and its Gargoyles stacked up to 7 on the lane. My tower fell from 3,169 to 150 in rounds 11 to 13. The enemy had placed 9 buildings: 6 Nightblade Dens, 2 Gargoyle Perches and a Soul Market. The scout had said "it brings 4".
- Floor 3 market: the Nightblade Den cost 25 ("First market deal: 25 crowns instead of 40"). I had 35 only because I skipped the second loss reward. With both rewards taken I would have had 20.
- Floor 4: quit to reach the run end.
- Sim, whole runs (seeds from 1):

| Bot | Runs | Run wins | Battle wins | Reach overtime | First battle won | Reached boss |
|---|---|---|---|---|---|---|
| test | 100 | 3% | 46% | 87% | 54% | 11% |
| smart | 200 | 75% | 83% | 71% | 69% | 78% |
| smart, no tower bonus | 200 | 82% | n/a | 63% | n/a | n/a |
| smart, routes into elites | 100 | 77% | (elites 75%) | n/a | 72% | 99% |
| smart, routes into elites | 200 | 78% | (elites 78%) | 71% | 69% | 80% |
| smart, buys tower upgrades | 100 | 75% | (elites 66%) | n/a | n/a | n/a |

## Scorecard (seventh to eighth)
- Choice depth 3 to 3: keeping 4 of 6 is a real opening choice, and the first market now has something to buy. But the loadout is still "take everything" until the pool passes 6, the start reroll can never be used (it costs 10 and you start at 0), and a fifth pick does not help (sim: picks 5 = 72%, picks 4 = 75%).
- Compounding and synergy 4 to 4: partners, auras and upgrades stack, and the unit card shows it ("Abilities: Burn, Chains to 1 extra enemy, Mark", "+30% damage in all"). Still one building does most of the work (carry share 0.67 early to 0.79 at the boss; my Sunfire Circle did 16,151 damage on floor 2; the next best building did 1,739).
- Readability 3 to 3: the overtime row, the "Overtime starts next round" line and the partner "Active" tag all landed. But the enemy's tower bonus is still not on the scout (4,150 on floor 2, 4,450 on floor 4), "it brings 4" hid 9 placed buildings, and the "Damage taken" table leaves out every hit on your tower (bug below).
- Run shape and pacing 3 to 3: the opening varies more (40% of offers have no aura, 30% no economy). But the curve is upside down: early battles are won 78%, late 93%, the boss 96%. The run has no climax, and 71% of battles still reach overtime.
- Challenge and mastery 3 to 3: the gap between bots is huge (smart 75%, test 3%), so skill matters. But the hard part is the first 3 floors, losses are still half shutouts (49%), and there are no difficulty tiers yet.
- Replay pull 4 to 4: 6-card openings and the cheap first buy make run 2 start differently. Unlocks are not built, and the run-end screen says so.

## Difficulty findings (sim)
- Headline: with the enemy's gold and income gone, the smart bot wins 75% of runs (49% in the seventh playtest). It matches the owner's baseline: 75% run wins, 71% of battles in overtime, first battle 69%, elites 73%, test bot 3%.
- The curve is inverted. Smart battle wins by tier: early 78%, mid 82%, late 93%, elite 73%, boss 96%.
- Lives lost by tier (smart 200): early 126, mid 67, elite 50, late 22. Run deaths: mid 21, late 10, elite 10, boss 6, early 3. Early battles take lives; mid battles end runs.
- Why (inferred from the tier table): the enemy's best building stays at level 3.5 to 3.9 from floor 1 to the boss, and its mine falls from 2.6 to 1.8. The player's best building sits at about 6.4, and the pool grows from 4.6 to 9.9. The only thing that ramps for the enemy is the tower bonus (+150 per floor step, 6,250 at the boss).
- Overtime: 71% of battles reach it. 93% of losses happen in overtime. 49% of losses are shutouts (no unit hit the enemy tower). In 51% of wins the enemy hit my tower 0 times. In wins, units did a median 99% of the enemy tower's lost life; in losses, a median 0%. Battles are snowballs: whoever breaks through deals everything, the other side deals nothing.
- The first battle: won 69%. Of 63 first-battle losses, 34 were shutouts and 57 reached overtime. The enemy tower ended at 1,673 on average.
- First battle by spawners in the 6-card offer: 3 or fewer 60% (43 runs), 4 69% (68), 5 69% (64), 6 80% (25). Run wins barely move (74% to 80%). A thin offer costs a life, not the run.
- Start offer (2,000 seeds): fewer than 2 spawners 0.6%, fewer than 3 5.5%. No aura 39.8%. No economy 29.9%. A Gold card 22.9%. No ranged, flying or reach spawner 4.2%.

## Placeholder findings (sim, smart bot, 200 runs each)
Placeholders tested: overtime (overtimeFrom, overtimeBase, overtimeStep), firstShopCheap, elite maxElements, advTowerHp, startPicks. These numbers are evidence only.

| Setting | Run wins | Reach OT | Losses in OT | Shutout losses | Early / late / boss wins |
|---|---|---|---|---|---|
| Current (OT from 10, 100 + 100/round) | 75% | 71% | 93% | 49% | 78 / 93 / 96% |
| Overtime off | 82% | 0% | 0% | 49% | 77 / 96 / 98% |
| Overtime from round 12 | 77% | 43% | 87% | 52% | 78 / 95 / 96% |
| Overtime half (50 + 50) | 79% | 71% | 92% | 52% | 78 / 95 / 97% |
| Overtime double (200 + 200) | 72% | 72% | 95% | 51% | 77 / 93 / 96% |
| First market cheap at 10 | 76% | 71% | 93% | 49% | 78 / 94 / 96% |
| First market cheap at 40 | 75% | 71% | 93% | 49% | 77 / 94 / 96% |
| Tower bonus 300 per step | 72% | 74% | 93% | 46% | 77 / 93 / 93% |
| Tower bonus 0 (smartNoAdv) | 82% | 63% | n/a | n/a | n/a / 97 / 96% |
| Keep 3 of 6 | 68% | 70% | 91% | 47% | 73 / 94 / 94% |
| Keep 5 of 6 | 72% | 72% | 94% | 53% | 74 / 93 / 94% |

- Overtime is a clock, not a fix. Turning it off raises run wins (75% to 82%) and leaves shutouts the same (49%). It hurts the player more than the enemy, because the player is usually ahead on board but behind on the clock (inferred).
- The cheap first-market price does nothing to run wins at 10, 25 or 40 (75% to 76%). Its value is feel, not power.
- Doubling the tower bonus only moves the boss from 96% to 93%. The tower bonus can't make a climax on its own.
- Picks: 4 of 6 is the sweet spot (3: 68%, 4: 75%, 5: 72%). A fifth pick dilutes the pool (inferred).
- Elite element cap (smartElite, 200 runs each): cap 3 = elites 83% (run wins 80%), cap 4 = 78% (78%), no cap = 82% (78%). The cap-4 picker keeps the set "with plenty of spawners" from 12 tries, so it makes elites a little harder than no cap (inferred from run.js line 179). Elites (73% to 78%) are now about as hard as early battles (78%).

## Phone layout findings (500x844)
- Map hint now sits under the map. Good.
- Loadout filters wrap onto two lines. Good.
- The battle footer hint ("No spawners yet. Nothing will defend your tower.") has its own line above Quit and Start. Good.
- The market's last card clears the bottom bar. Good.
- Still broken: the floating "Skip: +15 crowns" button covers card text on the reward screen (seventh playtest bug, not in the fix list).
- Wide (1280x800): three-column loadout cards and a one-line footer. No problems seen.

## Fix check
Changes:
- The enemy gets no extra gold or income: works. Code in 57240c6. Live enemy mines were Lv 2 and Lv 3 at the end of battles. Enemy towers were 4,150 (floor 2) and 4,450 (floor 4): only the tower bonus is left.
- Start with 6 offered, keep 4: works. Six Bronze cards, label "Pick 1 of 4: keep 4 of the 6 buildings offered", stepping to "Pick 2 of 4" and on.
- First market has one Bronze at 25: works. "First market deal: 25 crowns instead of 40." But a player who lost twice and took both rewards arrives with 20 crowns.
- Elites use at most 4 elements: works. The floor 4 elite scout (Thornqueen's Court) listed Fire, Frost, Earth, Shadow.

Bug fixes:
1. Remembered loadout keeps upgraded and retagged buildings: not seen live (no anvil or event reached). The code now keys it by pool entry (run-ui.js line 17).
2. Auto-adds new pool buildings: works, twice. Ember Range filled slot 5 and Nightblade Den slot 6.
3. Retag partner text: not seen live.
4. Turn size on the build card: works ("Fire · 2×1"). The detail card under the grid still says "1×2".
5. Draft labels: works.
6. Quit confirm lasts 6 s with a notice: works. "Confirm: counts as a loss", then after about 6 s "Quit cancelled: tap Quit again to leave." (ui.js line 390 uses 6000 ms). The notice only redraws in the build phase, so a Quit pressed during combat may revert silently (inferred from code).
7. Stale Add taps: not tested. Auto-fill meant I never had to tap Add.
8. Overtime in the battle report: works ("Overtime took 750 life from your tower and 750 from the enemy's").
9. Disabled Buy look: works. Unaffordable buttons are dashed and dim. "Sold" looks different again.
10. Map hint under the map: works.
11. Loadout filters wrap: works.
12. Battle footer hint on its own line on phones: works.
13. Run screens leave room above the bottom bar: works on the market. The Skip button overlap remains.

## What worked
- The 6-card draft. I had to choose between an aura (Lightning Rod) and a fourth spawner, and between Gargoyle Perch and Nightblade Den. That is the first real decision in the run, and it comes in the first 30 seconds.
- The unit card is now a full build sheet: "Abilities: Burn, Chains to 1 extra enemy, Mark", "Auras: +15% from Lightning Rod, +15% from Lightning Rod (+30% damage in all)", "Partner: ... Active (Ember Range)". I could see my machine get better.
- Overtime is now readable: "Overtime starts next round", then "Overtime: both towers lose 100 HP over this round's combat", then the report row.
- The end-of-battle "Enemy base revealed" panel. It showed exactly why I lost floor 2: 6 Nightblade Dens and 2 Gargoyle Perches.
- The run-end "road" log still makes the run read as one story.

## Top 3 problems, ranked
1. **The difficulty curve runs backwards.**
   - What happens: smart battle wins are early 78%, mid 82%, late 93%, boss 96%. Early battles take 126 of 265 lives. The enemy's best building stays at about level 3.7 all run while mine reaches 6.4 and my pool doubles. The only enemy ramp is tower life, and doubling it moves the boss just 3 points.
   - Why it bothers me: a run should end on a climax. Slay the Spire's Act 3 boss is the hardest fight; here the boss is a formality and the first floor is the wall.
   - Fix to try: ramp the enemy where the player can see it, by tier: more buildings, higher levels and smarter spending on later floors (the doc already plans pools of 4, 6 and 8, and "smarter AI"). Give the boss one rule the player must answer. Test: smart bot near 85% early, 80% late, 60 to 70% at the boss.
2. **Battles are still snowballs that a clock finishes.**
   - What happens: 71% of battles reach overtime and 93% of losses end there. Half of all losses are shutouts, and in half of all wins the enemy never touched my tower. Turning overtime off raises run wins to 82% and leaves shutouts at 49%. On floor 2 I was well ahead after round 9 and still lost, because the enemy's spawns kept growing and I had no tool to answer in time.
   - Why it bothers me: I'll lose a hundred times if I can see why. Here the fight is decided by who breaks through first, and the late swing came with no warning and no counter.
   - Fix to try: make overtime push the armies (both sides' units gain damage or speed) instead of taxing the towers. Show the enemy's spawn count per round in the HUD so a ramp is visible. Give one in-battle answer per round, like a cheap one-round tower volley or a sell-and-rebuild discount.
3. **Numbers that decide fights are still hidden or misreported.**
   - What happens: the scout never shows the enemy tower's bonus life (4,150, 4,450, 6,250 at the boss). "It brings 4" means 4 kinds, but it placed 9 buildings. The "Damage taken by type" table leaves out every hit on your tower: on floor 2 the enemy's Gargoyles did 3,251 damage and the table said Siege 0.
   - Why it bothers me: hidden numbers and wrong tooltips are the thing I hate most. A report that lies about what killed me teaches the wrong lesson.
   - Fix to try: add tower life to the scout ("Tower 4,450"). Say "4 kinds of building" on the scout. Count tower hits in "Damage taken", or add a "Hits on your tower" row by unit type.

## Bugs
- "Damage taken by type" leaves out damage to your tower. Repro: lose a battle to Gargoyles. The enemy table shows Gargoyle Perch damage (3,251 on floor 2), and "Damage taken" shows Siege 0. Cause: in sim.js attack(), the tower branch adds to the attacker's dealt but never to the defender's taken.
- The start draft's Reroll shows "10 crowns" but you start at 0, so it can never be used.
- The floating "Skip: +15 crowns" button covers card text on the reward screen (phone). Seventh playtest bug, still there.
- After Turn, the detail card under the grid still says "1×2" (the build card is fixed).
- The Quit-cancelled notice only redraws in the build phase. A Quit pressed in combat may revert with no notice (inferred from ui.js line 390).
- Run screens' two-tap confirms still time out after 3 s, while Quit now waits 6 s (run-ui.js lines 41 and 454). Small, but inconsistent.

## Ways to raise each score
These are suggestions, not decisions. Each one aims at one point. Ranked by likely impact. Cost: small (a number or a line of UI), medium (a new rule or screen part), large (a new system).

**Choice depth (3 to 4)**
1. Make the loadout a real cut: cap it at 5, or let a battle node's modifier ban one element. Medium: run-ui.js loadout, run.js node data.
2. Make the first start reroll free, or start with 10 crowns. Small: run.js newRun.
3. Give the cheap first-market item a rival: two cheap cards (a building and a relic), pick one. Small: run.js drawBuildings and the shop list.

**Compounding and synergy (4 to 5)**
1. Add a second-carry reward: a bonus that grows with the number of buildings at level 3 or more, so spreading upgrades competes with one carry. Medium: sim.js bonus code, data.js.
2. Rare buildings that turn a partner into a chain ("partners also count for the building behind"), so placement grids become the combo. Medium: data.js, sim.js partner check.
3. Relics that change a rule, not a number (for example "auras also touch diagonally"). Medium: run.js relic list, sim.js adjacency.

**Readability (3 to 4)**
1. Put enemy tower life and "4 kinds of building" on the scout. Small: run-ui.js scout panel.
2. Fix "Damage taken" to count tower hits, and add a "Hits on your tower" row by enemy building. Small: sim.js attack(), ui.js report.
3. Show the enemy's spawns per round in the HUD ("Enemy: 15 units last round, up from 6"), so a late ramp is visible before it kills you. Small: ui.js, data already in "Enemy units seen".

**Run shape and pacing (3 to 4)**
1. Ramp the enemy by tier: more buildings and higher levels from floor 6 on, and a boss rule (for example its tower gains a shield every 3 rounds). Medium: run.js enemy dials, sim.js AI spend. Target boss win near 65%.
2. Make the early floors gentler: floor 1 enemies with 3 kinds instead of 4, or a smaller enemy tower on floor 1. Small: run.js early dials.
3. Shorten battles: overtime from round 8 but as an army push (see Challenge 1), aiming for 8 to 9 rounds on average. Medium: sim.js overtime.

**Challenge and mastery (3 to 4)**
1. Replace the tower tax with an army push in overtime (both sides' units gain +15% damage a round). Sim says the tax changes nothing about shutouts. Medium: sim.js overtime.
2. Build difficulty tiers (the doc's plan): tier 1 = today, tier 2 = the AI sees your base. Large: run.js, sim.js AI, title screen.
3. Give one in-battle counterplay button per round (a cheap tower volley or a one-round shield). Medium: sim.js, ui.js battle footer.

**Replay pull (4 to 5)**
1. Unlock new buildings through account level, as planned. Large: new save data, title screen, data.js flags.
2. A daily seed with a shared score (floors, crowns, rounds). Medium: run.js seed, run-end screen.
3. Starting commanders that bend the draft (for example "start with 2 auras offered"). Medium: run.js newRun, title screen.

## Critic's open questions
- With the enemy's gold gone, what should make floor 10 harder than floor 1? The doc names smarter AI, a stronger pool and a tougher tower. Only the tower is built, and the sim says it isn't enough for a climax.
- Is overtime meant to end stalls or to decide them? Today it decides them and changes nothing about shutouts.
