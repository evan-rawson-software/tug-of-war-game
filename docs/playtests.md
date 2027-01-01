# Critic-agent playtests (since 2026-12-16)

A separate agent plays the game through its interface using the owner's game-critic taste: 28 rounds so far, each followed by owner decisions and fixes. These are dated records of the game as it was then. The first eleven played the browser demo, which is gone (Playwright, mostly phone size, fast-forward on): names, numbers and rules in them may have changed since (partners, economy buildings, milestone levels, the starting draft and 2×2 boxes are all gone). The first four full reports are in the Claude Project "Tug Of War Game" (`claude/playtest-critic-agent-2026-12-16*.md`).

The verdict was "Would try a few runs" until the seventeenth, "Would finish and recommend, just" from the eighteenth and "Would finish and recommend" since the twenty-first. The fifth to tenth reports are in `docs/playtest-5-critic-report.md` to `docs/playtest-10-critic-report.md`, the later ones in `docs/critic-pass-11-report.md` and up.

## Scores (1 to 5)

| Area | First | Second | Third | Fourth | Fifth | Sixth | Seventh | Eighth | Ninth | Tenth | Eleventh |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Choice depth | 2 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| Compounding and synergy | 2 | 3 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Readability | 2 | 3 | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 4 | 4 |
| Run shape and pacing | 2 | 2 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 2 |
| Challenge and mastery | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 3 |
| Replay pull | 2 | 3 | 3 | 3 | 3 | 3 | 4 | 4 | 4 | 4 | 3 |

The critic passes since (full reports in `docs/critic-pass-12-report.md` to `docs/critic-pass-28-report.md`):

| Area | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Choice depth | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | 4 |
| Compounding and synergy | 3 | 3 | 4 | 4 | 4 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| Readability | 4 | 4 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Run shape and pacing | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Challenge and mastery | 3 | 3 | 3 | 3 | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 4 | 4 | 4 | 4 |
| Replay pull | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Co-op | - | - | - | - | - | - | 2 | 2 | 2 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 3 |

## First playtest: 8 battles (7 wins, 1 loss)

Problems:
1. Siege that outranges the tower decides the game (Doomflinger Pit plus one Ironhide Stockade won in round 4, twice).
2. Most build phases are empty (income 40, cheapest building 50).
3. The numbers are not visible.

Decided by the owner: the tower outranges every unit; base income rises each round; tower upgrades have diminishing returns for both sides; unit stats on cards, exact upgrade effects on buttons, tap a unit to see its stats.

Fixed: Rune Forge unlimited gold loop; "Pikemans"; phone layout; "enemy units seen" lists everything that arrived last round; grid tile labels; compact loadout with element filters; report delay; spawner warning.

Placeholder retune (not an owner decision): Doomflinger Pit cut to one unit that drops a goblin every second shot.

## Second playtest: 8 battles (4 wins, 2 losses, 2 stalemates at round 35)

Problems:
1. Siege or stall: without siege, armies could not bring a tower down.
2. Gold stops being a decision around round 12.
3. Counters can't be worked out in play.

Decided by the owner: towers take 100% from non-Siege and 150% from Siege; base income grows by 5 a round; building levels are uncapped with a steady cost climb; each copy of a building already in the base adds 25% to its price; the Dwarves perk Masterwork becomes "every building you place arrives at level 2"; counters are taught by hints in words, with no table.

Fixed: unit panel rounding; Moonwell double trigger shown; report credits aura and economy buildings; Leave button; partner effects always visible; wider lane spread and stepping through stacked units.

## Third playtest: 13 battles (11 wins, 2 losses)

Problems:
1. Every battle is a shutout carried by one area-damage building (top building 51% to 92% of damage).
2. Tall is a trap: a second copy beat a level every time.
3. Long nothing, then a cliff: tower bars don't move until the lane breaks.

Decided by the owner: units take up space on the lane; every third building level adds one unit per spawn; no indicator of who is winning (left alone by choice).

Fixed: Thunderhead bolts counted in damage dealt; building outlines and element underline; hint when tapping an occupied tile.

Placeholder retune that follows from spacing: splash radii cut to about 3, Wildfire to 2.4, death bursts to 3.

## Eighth playtest: after the three changes (browser at phone size, plus 100 to 200 simulated runs per setting) (2026-12-18)
- Changes tested (owner's decisions after the seventh playtest): no enemy bonus gold or income; draft 4 of 6 at the start, with one Bronze building at 25 crowns (placeholder) in the first market; elites use at most 4 elements (placeholder).
- Before the playtest (smart bot, 200 runs): removing the bonus gold and income took run wins from 49% to 81% and battles reaching overtime from 80% to 69%. With all three changes: 75% run wins, 71% reach overtime, first battle won 69%, elites 73%. Test bot 3%.
- Verdict: "Would try a few runs". No score moved. The 6-card draft is a real opening choice, but the difficulty curve runs backwards: early battles 78%, late 93%, boss 96%.
- Top problems: the curve is inverted; battles snowball and overtime finishes them (93% of losses end in overtime, 49% are shutouts); numbers that decide fights are hidden or wrong (no enemy tower life on the scout, "brings 4" means 4 kinds).
- New section: ways to raise each score, 2 or 3 per score with build costs (suggestions only, nothing decided).
- Bugs fixed (2026-12-18): tower hits now count in "Damage taken by type"; the start draft has no Reroll (a run starts with 0 crowns); the details card shows the turned size; a Quit that lapses in combat says "Quit cancelled"; every two-tap confirm waits 6 seconds; the run screens' bottom bar is solid, so cards no longer show through under Skip.

## Seventh playtest: first full runs (browser at phone and wide size, plus 100 to 400 simulated runs per setting) (2026-12-17)
First playtest of the whole run (draft, map, elites, shops, events, boss). Full report: `docs/playtest-7-critic-report.md`.
- Verdict: "Would try a few runs". The run gives the game a spine, but most battles are still a stall that overtime finishes, decided by the enemy's hidden economy bonus.
- Difficulty: a smart sim bot wins 43 to 49% of runs (the weak test bot 1%). Runs die early and mid, not late. Removing the enemy's bonus gold and income takes run wins to 81%.
- Placeholder numbers (evidence only, nothing decided): overtime higher hurts the player more than the enemy; the aura bonus is worth about 6 points of run wins and raising it adds nothing; Frostfang Bazaar at 5 gold per element costs a slot for gold you don't need (about 8 breaks even).
- Phone (500 wide): every screen works; overlaps on the map hint, loadout filters, elite footer and reward Skip button.
- Recent changes all work in play: Turn button, Cinderburst cap, enemy never buys tower upgrades, no-heal tower upgrades, siege vs Heavy, overtime spread out, lonely-aura warning.
- Top problems: battles are stalls decided by overtime and a hidden enemy economy; the opening is thin and plays the same way; the run loses information between screens.


### Bugs fixed after the seventh playtest

All 14 bugs were fixed except the elite scout listing all 6 elements, which is accurate and left for a design call. Fixed: remembered loadout keeps upgraded and retagged buildings and adds new pool buildings; retagged partner text names the new element; the build card shows the turned size; draft labels read "Take one building"; Quit waits 6 seconds and says when it cancels; stale Add taps are ignored; the battle report shows overtime damage; disabled Buy buttons look disabled; the map hint sits under the map instead of over the top nodes; the loadout filters wrap so none are cut off; the battle footer puts its hint on its own line on phones; run screens leave room above the bottom bar so Skip no longer covers cards.

## Sixth playtest: 3 browser battles (1 win, 2 losses) plus sim battles, 30 seeds per plan (2026-12-17)
Checked the smarter enemy, overtime and aura supports. Full report: `docs/playtest-6-critic-report.md`.
- Verdict: "Would try a few runs". The enemy now fights back and stalls end, but one carry still wins, and supports make it stronger.
- Smarter enemy works: random upgrading loadouts win 65 of 100 in the sim (was 84). The enemy countered builds in the browser.
- Overtime ends stalls, but 25% of sim battles end on its first tick of a round, and tower upgrades heal during it.
- Supports multiply with no cap: four level-1 auras make Dawn Cannon 2.36x stronger. Upgrading auras is a trap (0 of 30 wins).
- Top problems: one carry plus stacked supports; overtime ends with a tax, not a fight; melee, all-Humans and cheap swarms still lose (all Humans 17 to 9 of 30).
- Bugs fixed (2026-12-17): build hints and the selected card clear when a round starts; a card you can't afford says so instead of "tap a gold-edged tile"; placing an aura that touches no spawner warns you; each aura's end-of-battle row shows the damage its support added; a spawner's details list each support's bonus; partner effects that only work on spawners no longer show "Active" next to an aura or economy building; fast-forward stays on between battles.
- Left as they are, because they follow decisions or need one: Gargoyle waits for the army before diving (owner's rule); 1×2 buildings can't rotate (since decided, see below); the diagonal lane (owner's rule).
- Problem 1 decided by the owner on 2026-12-17: support bonuses add up, capped (+50% per spawner as a placeholder). Built.
- Problem 2 decided by the owner on 2026-12-17: keep the overtime life loss but spread it out during combat. Built.
- Problem 3 decided by the owner on 2026-12-17: soften siege against heavy armor (Siege now deals normal damage to Heavy). Built.
- Also decided on 2026-12-17: tower upgrades no longer heal; they raise maximum life and damage only. Built.
- Also decided on 2026-12-17: a Turn button rotates a non-square building 90 degrees while placing it. Built. The enemy still places buildings unturned.
- Also decided on 2026-12-17: Cinderburst follows the splash cap and hits at most 3 enemies. Built.
- Also decided on 2026-12-17: with no ground units on their side, diving flyers fly ahead instead of waiting (already how the demo worked; now the owner's rule).
- Also decided on 2026-12-17: the enemy never buys tower upgrades; all its gold goes to buildings and the mine. Built.
- Also decided on 2026-12-17: keep the placeholder numbers (overtime, auras, Frostfang Bazaar) until the next playtest, then tune them. Every held question from the sixth playtest is now answered.

## Fifth playtest: 4 browser battles (2 wins, 1 stalemate, 1 left early) plus 160 simulated (2026-12-17): BEING ACTED ON

Decided by the owner on 2026-12-17: problem 1, supports multiply the carry (details undecided); problem 2, the enemy upgrades smartly (weighs an upgrade against a new building and takes milestone levels first); problem 3, overtime; supports are the aura buildings.

Played on the GitHub Pages site. The browser's narrowest width is 500, so phone size was 500x844. The simulated battles ran the game's own rules in Node.

Fix check: splash cap, milestone prices and Frostfang Bazaar work. Frostwings and Gargoyles work only with a ground army (flyers alone do nothing). Wide screens draw battles 1.6x but not the build phase. The tower draw bug was not reproduced.

Problems:
1. One building does all the work: Dawn Cannon 92% of damage in one win, Doomflinger 62% in another. Critic's suggested fix: make levels past 4 worth less, or have support buildings multiply the carry.
2. No resistance: the enemy buys copies instead of upgrades and never builds its gold mine; random loadouts that upgrade won 83 of 100 simulated battles. Critic's suggested fix: enemy upgrades at milestone levels and buys its gold mine; difficulty tiers.
3. Melee and all-Humans stall: no tower moved for 3 rounds; Tithe Chapel paid 0. Critic's suggested fix: overtime damage to both towers after round 10; Tithe pays for units that reach midfield.

Problem 2 done in the demo: the enemy takes an affordable milestone level first, then compares a new building with a spawner upgrade by value per gold (strength gained per gold). In the critic's own check (30 battles each), a player who upgrades won 56 of 90, down from 73 of 90, and a player who buys copies won 37 of 90, down from 51. `tests/battles.js` (40 battles, scripted player): player 8, enemy 32 (was 12 and 28).

Problem 3 done in the demo: overtime from round 10, 100 life from each tower at round 10 and 100 more each round after (placeholders); the build screen says when it starts and how much. `tests/battles.js`: longest battle 18 rounds (was 38), average 13.

Problem 1 done in the demo: every aura building multiplies the damage of each spawner it touches, 15% at level 1 and 10% more per level (placeholders), shown on its card. After overtime and this, `tests/carry-stats.js` (60 battles): winner's top building type still averages 58% of damage; the winner's tower is untouched in 7 battles (was 44), mostly because of overtime.

Bugs fixed in the demo (2026-12-17): flyers no longer wait when their side has no ground units (a Frostwing and Gargoyle-only loadout went from 0 to 4 wins in 30, Gargoyles from 0 to 279 damage per copy); the "tile is taken" hint no longer tells you to pick a gold-edged tile and clears when you upgrade or sell; the build bar says when your base has no free space for the selected building's shape; the filter rows wrap instead of scrolling sideways; tower-shot lines clear when the build phase starts; Tempest Throne's card says it splashes up to 3 enemies. The enemy tower's life rising when it upgrades is how upgrades are coded (+life to both current and maximum), so it was left as is.

Bugs as reported: flyers hold forever with no ground units on their side; the "tile is taken" hint stays up wrongly; a 2x2 building can have no legal slot with no warning; faction filter row overflows at 500 wide; a frozen tower-shot line shows in the build phase; the enemy tower's current health rises when it upgrades; Tempest Throne's card text still says it hits all enemies around the target.

## Fourth playtest: 14 battles (9 wins, 5 losses)

Decided by the owner on 2026-12-17: splash hits at most three enemies; milestone levels get no Dwarf or Rune Forge upgrade discount or refund; melee holds the line (no rule change); Frostwings dive only once the front lines meet; Gargoyles fly for the tower only once your front line reaches it; Plunder Camp is replaced, for players too, by Frostfang Bazaar (Orc Frost economy: gold per different element, and a touching Frost building of another faction counts as an extra element).

Done in the demo: all of the above, with 5 gold per element as a placeholder for Frostfang Bazaar. Lane, units and towers now draw up to 1.6 times larger on wide screens. The "units draw over the player's tower" report was not reproduced: the code draws the player's tower after every unit.

What worked: bodies read on a phone; tall is real now (one Frostbreaker Hall at level 7 won in round 8 with 85% of damage); the enemy punishes loadout holes (no answer to flyers lost in round 22); one contested battle.

Problems:
1. One building still carries and wins are still shutouts. Doomflinger Pit 86% of damage; Dawn Cannon 73 to 83%; Stormbow Lodge 78 and 81%. All eight of those wins ended with the player's tower at 3,882 or more of 4,000. Losses came to a single level-1 enemy Dawn Cannon, Bonehurler or Headhunter Camp. Critic's suggested fix (repeated from the third round): cap splash at three targets.
2. Dawn Cannon plus Frostbreaker Hall wins five from five, in rounds 6, 6, 6, 6 and 8 against four enemies. Two Dwarf buildings give 30% off upgrades, so the level-3 milestone cost 83 gold. Critic's suggested fix: exclude milestone levels from the Dwarf discount.
3. Melee as a damage plan is a trap and several buildings are dead picks. All-melee dealt 5,253 and lost in round 10; all-ranged against the same enemy dealt 20,360 and lasted to round 16. Three Frostwing Aeries did 74 damage in total; four Gargoyle Perches did 0. Critic's suggested fix: let the second melee rank strike at half damage.

New bugs and interface problems:
- Units draw over the player's tower when a crowd surrounds it.
- At 1280x800 units are tiny against the wider lane; a 30-unit fight is unreadable without tapping.
- The enemy AI wastes gold on trap buildings (three Plunder Camps in one battle, two Gargoyle Perches in another); both of those enemies lost in six rounds.

The critic's open questions: should the enemy's pool be able to roll trap buildings, and is melee meant to deal damage or only hold the line?

Not tested: live motion and jitter, the level-9 milestone, stacked Crossroads Markets. Each opening met only two enemies.

## Automated checks after the fourth-playtest changes (2026-12-17)

- `tests/battles.js`: 40 battles, no errors, player 15 and enemy 25, rounds 7 to 30 (average 16).
- `tests/carry-stats.js`: 59 battles, winner's top building type averaged 58% of damage, above 70% in 9 (was 14), winner's tower untouched in 34 (was 28).
- A Frostwing and Gargoyle loadout over 30 battles: Frostwing Aerie about the same damage per copy (850, was 900); Gargoyle Perch up from 255 to 327.
- `tests/e2e.py` was not run: no Chromium could be installed in this session.

## What the automated checks said before those changes

- `tests/battles.js`: 40 battles, no errors, player 12 and enemy 28, rounds 7 to 25 (typical 15).
- `tests/pit-opening.js`: the mostly-Pit opening won 2 of 12.
- `tests/carry-stats.js`: over 60 battles the winner's top building type averaged 57% of damage, above 70% in 14, and the winner's tower was untouched in 28. This was about the same before units took up space (54%, 10 and 33 of 58), so this check does not show the "one building carries" problem improving.

## Ninth playtest (2026-12-18): 1 run at phone size, sims of 200 runs

Played build 3080d75. Verdict "Would try a few runs" again; no score moved. Report: `docs/playtest-9-critic-report.md`.

Problems:
1. Harder, but the curve still climbs: early 75%, mid 81%, late 83%, boss 89% (smart bot). One more enemy level is a cliff (a level 3 boss: 31%).
2. The overtime push helps whoever is already ahead: run wins 62% with it, 69% without. It cut shutout losses from 49% to 42%.
3. The battle lane is hard to read: the 3D lane never loaded in the test browser, and in 2D units are small dots and enemy Humans are blue like your side.

Bugs found: your tower's own shots missing from "Damage dealt"; the 3D lane fails silently with no toggle; enemy units filled with faction colour; placement hint shows an error right after a successful placement; run-end bar says the run is saved; quitting skips the battle report.

What was done (2026-12-18):
- Bugs: all six fixed and live.
- Problem 1 (Evan: "Strongest spawner"): the enemy's strongest spawner gains 1 level every 2 floors, counted from floor 11 as a placeholder. Smart bot over 300 runs: early 77%, mid 82%, late 81%, boss 66% (was 91%); whole runs 46% (was 65%).
- Floor 1 (Evan: "Overtime next"): left alone. The critic's fixes only moved the first fight from 65% to 67%, and 81% of first fights are decided in overtime.
- Problem 2 (Evan: "Earlier and smaller"): overtime starts at round 8 and adds +10% damage a round for both sides. Runs 51%, boss 73%, 91% of battles reach overtime. Chosen over a catch-up push for the side that is behind.
- Problem 3: mostly covered by the new 3D models, team colours, painted tower bars and a message when 3D can't start. The live "what is hurting your tower" line was skipped (Evan: "Skip it").
- The critic's ways to raise each score, one at a time: the free reroll still replaces every card on offer (Evan: "Keep it as is"); the first market's two cheap buildings cost 20 crowns, so a player who lost both first fights can buy one (Evan: "Cheaper first market"); five rule-changing relics, being built (Evan: "Rule-changing relics", "Build all five"). Left out because they clash with his decisions: more map roads, and a second-carry reward close to the build-variety ideas he said "not yet" to.

## Tenth playtest (2026-12-18): 1 live run to floor 2 at phone size, 2 headless runs, sims of 300 runs

Played builds 1d7eb22 (would not start) and 5f3292d. Verdict "Would try a few runs" again. Readability went up (3 to 4), run shape and pacing went down (3 to 2). Report: `docs/playtest-10-critic-report.md`.

Problems:
1. The early Echo battles have no fight: the floor-1 Echo never reached the critic's tower in 17 rounds. The sims never meet Echoes, because only run-ui.js puts them on the map.
2. The 7x7 board adds space nobody needs: run wins are 46% on both 7x7 and 5x5, and 34 of 49 tiles were empty at the end of the live battle.
3. The rule relics don't change runs: 42% to 49% run wins against a 45% baseline in the sims.

Bugs found: a stray brace in ui.js after the bigger-bases merge left New run, Co-op and Single battle dead (fixed in 5f3292d, and `tests/syntax.js` now catches this). Possibly by design: the boss scout's "strongest spawner" can name a building the enemy barely upgrades.


What was done (2026-12-18):
- Bugs: the dead title screen was fixed and is live; no new bugs in live play.
- Problem 1 (Evan: "AI first floor"): floor 1 is always the enemy AI, and Echo battles have their own teal ring icon on the map, so taking one is the player's choice.
- Problem 2 (Evan: "Smaller start"): a battle opens only the centre 3×3, then 3 tiles a round (placeholders). Smart bot over 300 runs: run wins 49% (was 46%); 3×3 Gold buildings placed in 41% of the battles that bring one (was 73%). Chosen over battlefield modifiers.
- Problem 3 (Evan: "Pick of three"): an elite win offers 3 relics and you take 1. Relic numbers were checked in the sims (see `docs/design-decisions.md`); only Lone Banner moves run wins by itself, and Pathfinder's Chalk changes nothing even at the normal price, so no number was changed.
- Follow-up critic pass on the rule relics (Evan: "Run the critic pass"), with a bot that builds around each relic, 300 runs each: Lone Banner 63% (no relic 46%), Kinship Rune 49%, Lattice Compass 44%, Ferryman's Coin 45%, Pathfinder's Chalk 43% (it never fired: tiles never run out). Pick of three: 46% either way. Report: `docs/playtest-10-relic-critic-report.md`. Bugs fixed: Lone Banner's extra unit came twice on War Drums or Moonwell rounds; the sell button didn't say "(full refund)" with Ferryman's Coin.
- Rule relics too late (Evan: "Market relic"): the first market's cheap relic is always a rule relic. Sims, 300 runs, relic-aware bot that buys it: 70% of runs hold a rule relic (was 23%); run wins 48% (was 47%).
- Skyhook Charm replaced Pathfinder's Chalk (Evan: "Replace it", then "Skyhook"): your melee units can hit flyers. Held from the start, 300 runs each: 53% of runs won with both bots, against 49% with no relic, so it sits with Kinship Rune and Lattice Compass rather than Lone Banner.
- The starting draft shows the buildings drafted so far and a count of each faction and element among them (Evan: "In the draft, you should be able to see what you've already drafted", "And a count of the themes you've drafted").
- Fewer roads on the map (Evan: "Fewer crossings"): about 1.13 roads per stop (was 1.23), about 23 routes to the boss (was 59).
- Bug fixed: Pikemen, Winterguard Knights and Frostbreakers used the ogre body, because the 3D body was picked from heavy armour alone. Only heavy Orc and Demon melee use it now.
- Mixed Ranks Pennant replaced Ferryman's Coin (Evan: "Replace it", then "Mixed Ranks Pennant"). Sims, 300 runs each, Pennant from the start: the usual bot won 57% of runs (49% without it); a bot that drafts for spawner variety won 52% (50% without it).
- The base now sits behind your tower on the battlefield (Evan: "One battlefield"); Evan checked the 3D view on his phone: "Tiles are fine".
- Bug fixed: Fallen Lancer still used the ogre body (heavy Demon melee). Every unit now has its own model (Evan: "Can we get distinct models for each unit?"); the Lancer is a dark knight with black wings, a broken halo and a lance.
- Bug fixed: when the Dawn Cannon was destroyed, its barrel swung straight up (it used the catapult arm's fall). Its barrel now sags nose-down.

## Eleventh playtest (critic pass 11, 2026-12-18): 1 live battle, 2,000 runs from the smart-bot study

Played build 3c7e961. Verdict "Would try a few runs" again. Replay pull went down (4 to 3). Report: `docs/critic-pass-11-report.md`.

Problems, and what Evan decided on 2026-12-19 (details in `docs/design-decisions.md`):
1. Battles stall, then snap: intended, left alone ("leave the snaps", "I don't mind the pacing currently").
2. One building does the work: Fallen Bastion's charge was softened again ("Softer charge"), and other strong buildings were toned down after it.
3. The first fight can be lost in the draft: it stays blind ("Keep it blind"), and a loss reward now always offers a counter to the armour that beat you.
4. Early runs on rails: "More forks" on the map, and the loadout screen is skipped while the pool fits ("Skip it while it fits").
5. Big Gold buildings came too late: the centre 5×5 is open from the start ("Have more of the grid open from the start").
6. Uneven rule relics: Lattice Compass reaches 2 tiles ("Reach 2 tiles"); Surveyor's Stakes replaced Kinship Rune on 2026-12-21.

Also added: overtime over the battlefield, gold costs and the 2, 4 and 6 marks on cards ("Add all three"), and two acts with a mid-run boss and a camp ("Both"). The dev labels and the partner line it reported are gone.

## Thirteenth playtest (critic pass 13, 2026-12-22): 2 live runs, 600 test runs plus 100 to 400 for each question

Played f177611, right after balance pass 4. Verdict "Would try a few runs" again, the closest yet to the next step up. Choice depth went up (3 to 4) and so did replay pull (3 to 4); the rest held. Report: `docs/critic-pass-13-report.md` (the twelfth is `docs/critic-pass-12-report.md`).

Problems:
1. The run is hardest at the start and easiest at the end: the bot wins its first battle 52% of the time and its ninth 88%. Tried in test runs: lighter first-act enemies and late enemies that level up sooner give 67% and 80%, with 42% of runs won. Evan: "Yes, change it"; tuned to about half of runs won (see `docs/design-decisions.md`).
2. Collecting a faction or element loses runs: 49% won ignoring the bonuses, 34% going all in, because 4 only spreads the same bonus wider. Evan: "Yes, make it stronger"; leaning towards a faction now costs about 1 point of runs won (was 4).
3. The base is still two thirds empty (18 of 47 open tiles used), so late rounds are only upgrades. Evan: "Leave it".

Bugs found: the deck's faction and element counts leave out relics and count copies with different rolls twice; battle command buttons are never freed. These three and the twelfth playtest's four are fixed.

## Fourteenth playtest (critic pass 14, 2026-12-22): 3 live runs, 300 test runs plus 145 to 200 for each question

Played 93e3b53, with the stronger bonuses at 4 and three-building early enemies. Verdict "Would try a few runs" again. Compounding went up (3 to 4), readability went down (4 to 3, for the bug below), the rest held. Live runs: one lost with 0 wins and 3 losses, two won 10 to 0. Report: `docs/critic-pass-14-report.md`.

Problems:
1. Echo stops are far harder than the balance runs count, because `sims.gd` never met an Echo: on the same 150 seeds the bot wins 45% of runs without Echoes and 25% with them. Tried in test runs: Echoes at most 80% as strong as the player, 46%. Evan: "No, keep them", and later that day "Hide echos for now", so the game has none until they come back (see `docs/design-decisions.md`).
2. Once a deck clicks, the end is a formality: the last boss died in round 6 in both won runs. Not tried yet: its opening buildings one level higher.
3. The bonuses at 4 and 6 often come on as the fight ends, and the cards don't say what they bring a faction or element to. Evan: "Yes, show the count"; reward and market cards now show it, like "Shadow 3 → 4".

Measured: in 38% of first battles neither tower is hurt for 6 rounds or more in a row, against 44% when early enemies had four buildings (200 seeds each).

Bug found and fixed: a building with a head start showed its level 1 health and damage on cards and in the battle hand.

## Fifteenth playtest (critic pass 15, 2026-12-22): 3 live runs, 347 test runs plus 240 to 344 for each question

Played 71a9893, with Echoes hidden and the counts on cards. Verdict "Would try a few runs" again, the closest yet. Readability went back up (3 to 4), the rest held. Live runs: one lost at the last boss after ten wins in a row, two won 10 to 1 and 11 to 1. Report: `docs/critic-pass-15-report.md`.

Problems:
1. The second half has no danger, then the last boss ends the run whatever lives are left: 16 of 16 live battles won between the two bosses, and 47% of the bot's lost runs end at the last boss, 65% of those with all three lives. Tried in test runs: lives count at the last boss, 50% of runs won (44% today, same 288 seeds). It would have reversed a decision of 2026-12-17. Evan: "Keep it as it is", so nothing changes. A tougher last boss alone is the wrong fix: 38% with its opening buildings one level higher.
2. A strong deck wins by round 4 or 5 with half its buildings unplaced. Tried: the enemy's strongest spawner arrives at level 2 all through the second half, 49% of runs won with lives counting at the last boss (240 seeds). Level 3 is too much (40%). Evan: "Yes, make them tougher"; level 2 is in the game, with the last boss rule unchanged. Measured with it: 45.5% of 600 runs won.
3. Relic cards and the Turncoat's Oath don't show the faction and element counts that building cards show. Evan: "Yes, show it there too"; they do now.

Measured: putting every head start on one spawner wins 49% of runs against 45% spreading them (344 seeds, 48 won only by stacking, 34 only by spreading), so it isn't too strong.

Bugs found and fixed: the battle report and the armor tips said "Unarmored armor"; the battle report's scroll bar touched the Kills column.

Fixed after it (Evan, "Do all of them simultaneously", on five ideas for better critic scores): "What beat you" now says when flyers won because none or few of your units could hit them, which passes 13 to 15 all reported. It also says when enemy armor halved nearly all your damage. In 185 lost test battles, that was so in 25; without the resistance 14 of those 25 would have been won, against 1 of 25 when only the luck changed. Wording: `docs/ui-wording.md`. Balance is untouched: the same test runs come out identical.

## Sixteenth playtest (critic pass 16, 2026-12-23): 4 live runs, 300 test runs plus 405 fights under each twist

Played 2954466, which holds the nine battle twists, the Ashen Warlord, the five difficulty tiers, tougher second-half enemies and counts on relic cards. Verdict "Would try a few runs" again, the closest yet. Challenge went up (3 to 4), the rest held. Live runs: two won on Normal (10 to 1 and 8 to 2), one lost on tier I (6 to 4), one lost at the last boss on tier V (6 to 4). Report: `docs/critic-pass-16-report.md`.

Problems:
1. The run still gets easier as it goes. Second-half battles won live: 15 of 20 (16 of 16 in pass 15), 9 of 10 on Normal. 42% of the test runs that reach the last boss lost nothing in the second half (40% in pass 15).
2. The Warlord comes out when there's nothing to answer him with: a climax in one of three live boss fights. In test runs 43% of the fights are over within a round of him, and in two thirds of the wins the tower loses nothing after he comes out.
3. Inventory shape turns down more buildings than the player does, and "Make room" doesn't say which sale would help.

Measured: a twist flips who wins in 18% of second-half fights (Rust Moon 31%, Empty Veins 22%, Masons' Strike 13%, Thick Fog 11%); fights with one are won 76% of the time, the same fights without 78%. The last boss is won 62% with the Warlord, 65% without.

Tried in test runs, not in the game (68 last boss fights, same seeds): when the gate bursts, the building with the most damage burns on each side and its gold comes back ("Ashfall"). 67% won against 60% today, within chance; 252 gold instead of 122 for that build phase and 1.6 buildings placed instead of 1.2. Paying both sides 200 to 450 gold and burning nothing changed almost nothing (52 fights). Evan: "Build it"; it is in the game, to try (`docs/run-layer.md`).

Bugs found and fixed: the battle report left out the Ashen Warlord; the resting building's moon came off when turned; Weary Champions could leave you without units; the counter after a loss under Rust Moon aimed at armor nobody had; the unlocked tier's board covered the deck at larger text sizes; the enemy's mine under Empty Veins read "Not upgraded yet"; the chosen card in the hand hid its level and number; the crowns won covered a prize.

## Seventeenth playtest (critic pass 17, 2026-12-23): 6 live runs, 500 test runs plus 200 with a dare added

Played 51934fe, dba6d1a, 793e8c3 and d6efefc as the main version moved on. Verdict "Would try a few runs" again; every score as in pass 16 (4, 4, 4, 3, 4, 4). Live runs: five won (Normal 10 to 2, 11 to 1 and 10 to 0, tier III 9 to 2, tier IV 10 to 0), the last one lost 5 to 4 after two dares, on its last life from floor 8. Report: `docs/critic-pass-17-report.md`.

Problems:
1. Nothing threatens a good deck unless the player asks for it. Second-half fights won live: 26 of 28 in the five runs won. Only 19 of 200 test runs fight a dare. 38% of the test runs that reach the last boss lost nothing in the second half (42% in pass 16).
2. The element ring decided 2 of 32 choices in the run that played for it and none in the others: the map shows only factions, and each has all six elements.
3. An even fight can last very long: 42 rounds live. 13% of the test fights take 20 rounds or more, 2% take 30 or more.

Measured on d6efefc: 42.5% of 200 runs won. The same 138 last bosses: 62% won with Ashfall, 63% without, 62% when it pays back the whole worth of the burned building's level, 59% when small units can't push the Warlord.

Tried in test runs, not in the game: a dare on every map right after the mid-run boss, always taken. 45.5% of the same 200 runs won against 42.5%, within chance; 50% of the dare fights won (Headsman 30 of 44, Gauntlet 25 of 37, Glass Duel 21 of 41, Oath 15 of 43, Hourglass 13 of 41), 80% of the other second-half fights.

Bugs found and fixed: "What beat you" gave the advice against another building's damage; an error when a screen was replaced while fading in; "No room" promised more tiles when all were open; the Oath's raised levels ran under the panel; the battle report left out the Headsman; the test player stopped building after Ashfall (runs won measured with Ashfall between 3b1b3fb and 793e8c3 are too low).

## Eighteenth playtest (critic pass 18, 2026-12-23): 6 live solo runs, the first live co-op run, 400 test runs

Played 5aa39d6, 6b9c942, d8a9b64 and 8a676f0 as the main version moved on. Verdict "Would finish and recommend, just" (first time). Choice depth 4, synergy 5 (was 4), readability 4, run shape 3, challenge 3 (was 4), replay 4, co-op 2 (first score). Solo runs all won: tier I 10 to 1, tier II 8 to 2, Ilvane 9 to 1, Magra 11 to 0 (controller), Ser Odrane 10 to 1, Hadrum on tier V 11 to 0. Two-player co-op lost to the last boss, 7 to 3. Report: `docs/critic-pass-18-report.md`.

Problems:
1. After the mid-run boss nothing beats a good deck: 30 of 31 fights between the bosses won live, 9 of them in three rounds or less. The hardest tier fell on the first try.
2. Co-op is two solo games on one lane: no way to send gold or swap cards, and a partner's base, gold and damage can't be seen.
3. The tower's cheaper levels are still rarely a real choice: level 5 in 7 of 64 solo fights, and buildings did better in five of six replays. Nothing heals a tower, so the life a level adds is only a longer bar.

Tried in test runs, not in the game: Ashfall in elite fights after the mid-run boss, when half their tower is gone. 49.5% of the same 200 runs won against 48.5%; late elites 62% against 67% won (within chance), 15.2 rounds against 12.6; it came in 121 of 171 of them.

Bugs found and fixed: 11 with a controller (the D-pad went dead after closing any menu, the focus slipped behind an open one, Turncoat's Oath and New element changed the first building), 5 in co-op (two votes at once left a player waiting for good, the waiting screen lay over the battle, a player who left had their base stand still), and a tower level that sped up the Burning Hourglass, a Titan's Cradle that never rested under Weary Champions, an elite carrying a relic you own, its pop-up not saying the relic is a prize, and a map pop-up over the roads to its stop.

## Lost weapon parts in battle (2026-12-23)

Found while taking pictures of the Paladin: its hammer had no handle in battle, so the head floated. The script that makes the light copies cut the models without joining their texture seams, so thin parts shrank to slivers. 19 of 44 Warband units and 14 of 34 Classic ones had lost part of what they hold: bowstrings and arrows, spear, lance and staff shafts, sword and hammer grips, flag poles. All 78 light copies are made again with those parts kept (`tools/blender/lod_cut.py`), and `unit_models_test.gd` now checks it. Numbers and fights are untouched.

The buildings had the same fault: palisades, tower legs, flag poles, chains, bones and Frostbreaker Hall's hammer had shrunk or were gone, on 27 of 48 buildings by the new `building_models_test.gd`. All 48 and the tower are made again, with about 3,900 triangles each on average (from 2,500).

## Nineteenth playtest (2026-12-23)
Played 8f24344 and, for the last run, 23a28e9 with the reach fix. Verdict "Would finish and recommend, just", every score as in the eighteenth: choice depth 4, synergy 5, readability 4, run shape 3, challenge 3, replay 4, co-op 2. Tier V won three times (Ser Odrane 11 to 0, Ilvane 11 to 0, Magra 10 to 1), Normal with Magra 9 to 2, tier III with Hadrum lost to the last boss, two-player co-op won 10 to 0. Found that big melee units couldn't hit each other. Report: `docs/critic-pass-19-report.md`.

## Twentieth playtest (2026-12-24)
Played 90505f9 (four solo runs, one for two players) and, for the last solo run, the version with the plain deck of 8. Verdict "Would finish and recommend, just", every score as in the nineteenth: choice depth 4, synergy 5, readability 4, run shape 3, challenge 3, replay 4, co-op 2. All six runs won: tier 5 with Hadrum 11 to 0, Ilvane 9 to 1 and Magra 11 to 0 (deck of 8), tier 2 with Magra 10 to 1, Normal with Ser Odrane 10 to 0, co-op 11 to 0. The level 3 building of late enemies hurts when it stands early and is missing in 27% of late ordinary fights and 38% of late elites. Tried in test runs, not in the game: late elites that open with it (43.5% of 200 runs won against 51.5%, late elites 37% against 69%). Six bugs fixed (59481dc). Report: `docs/critic-pass-20-report.md`.

## Twenty-first playtest (2026-12-24)
Played ef0920a: four solo runs and one for two players. Verdict "Would finish and recommend" (the "just" is gone). Run shape 4 (was 3) and co-op 3 (was 2); choice depth 4, synergy 5, readability 4, challenge 3 and replay 4 as in the twentieth. All five runs won: tier 5 with Hadrum 8 to 0 and Ilvane 6 to 1, tier 3 with Magra 9 to 0, Normal with Ser Odrane as a newcomer 7 to 1, co-op 6 to 1. Late elites beat it twice, in solo and in co-op, for the first time. Two readers who saw only pictures couldn't say what the gold "1 → 2" on a card gives, and read the red arrow in "Damage this round" as damage that fell. Eleven bugs fixed. Suggested: a building's card says what the bonus does when it switches one on. Report: `docs/critic-pass-21-report.md`.

## Twenty-second playtest (2026-12-24)
Played 8d84bcfe (four solo runs) and d9d965d5 (one for two players). Verdict "Would finish and recommend", as in the twenty-first. Co-op 4 (was 3); choice depth 4, synergy 5, readability 4, run shape 4, challenge 3 and replay 4 unchanged. All five runs won: tier 5 with Ser Odrane 8 to 0, tier 4 with Magra 7 to 1, tier 2 with Ilvane 3 to 4 on the last life, Normal with Hadrum as a newcomer 7 to 0, co-op 9 to 0. Split Lane is the best fight for two; alone it is a real choice only in an even fight. Round 30 ended one of 39 fights and doesn't shorten standoffs. Two readers who saw only pictures took "Weak" for "a bad unit"; percentages in its place read worse. Five bugs fixed (463bdb9f).

Tried in test runs, not in the game: a test player told to collect one faction (60 runs each, tower to level 3). Fights won at 4 or more: Orcs 94% of 135, Elves 82, Automata 76, Humans 70, Beastkin 70, Dwarves 67, Demons 66, Undead 54. Orcs without the 20% health and damage at 4 (`CFG.warband4` 0): 83% of 132. Collecting a faction doesn't win more in general: 49% of 200 runs, against 55% for the usual test player on the same seeds. Report: `docs/critic-pass-22-report.md`.

Orcs' bonus changed after this pass (Evan, 2026-12-24: "Change the orc racial to not spawn an extra unit"): Orc units +10% health and damage at 2, all units +20% at 4. Same test player, same settings: with four or more Orcs it wins 67% of 390 fights (was 94% of 135). Ordinary runs: 56% of 200 solo (55% before on the same seeds, above the 45 to 50% aim both times), 49% of 72 for two players.

War Drums at 6 (Evan, 2026-12-24: "Keep orc 6 but have it be +1 not double"): each building spawns 1 more unit every 3rd round, where it spawned twice. The test player started with five Orc buildings and the Bloodtusk Totem, 160 runs on the same seeds before and after: with six or more Orcs it wins 74% of 543 fights (was 88% of 558), and with four or five 71% (was 70%).

## Twenty-third playtest (2026-12-25)
Played 266ab11c, with the enemy retune, and ten of this pass's bug fixes: five solo runs and one for two players. Verdict "Would finish and recommend", as in the twenty-second. Challenge 2 (was 3); choice depth 4, synergy 5, readability 4, run shape 4, co-op 4 and replay 4 unchanged. All six runs won, 40 of 40 solo fights: tier 5 with Ser Odrane 8 to 0, tier 2 with Magra 7 to 0, Normal with Ilvane (few, high) 8 to 0, Hadrum (many, low) 9 to 0 and a newcomer with Ser Odrane 8 to 0; co-op 6 to 1. 14 bugs fixed. Report: `docs/critic-pass-23-report.md`.

Tried, not in the game: every enemy but the last boss with 20% more health and damage. Two careful Normal runs by hand: both won, 3 of 15 fights lost and two won with under 900 tower health; 15 rounds a fight (7 before) and 64% of rounds quiet. The careful players' finished decks played by the test player (100 fights each): floor 11 73% won, 57 with +20%, 44 with +40, 28 with +60; the last boss 87, 71, 60, 38. Late enemies with four or five buildings of one faction, choosing them for the bonus at 4: they reach one in 74% of fights (30 before), and those decks win 76% (73 before).

## Twenty-fourth playtest (2026-12-26)
Played 220818db, right after the balance pass (three of the runs with this pass's first bug fixes): four careful solo runs, one as a newcomer, one for two players and one Endless. Verdict "Would finish and recommend", as in the twenty-third. Challenge 3 (was 2); choice depth 4, synergy 5, readability 4, run shape 4, co-op 4 and replay 4 unchanged. Normal with Magra 9 to 0, Ilvane 8 to 0, Hadrum 6 to 1, a newcomer with Magra 4 to 3; tier 5 with Ser Odrane 7 to 0; co-op 6 to 1; Endless with Ser Odrane 22 to 2, stopped after loop 3, both losses in loop 1. Bounties don't run away: behind after round 4 in 15 of 25 fights, 13 of those won. 22 bugs fixed. Report: `docs/critic-pass-24-report.md`.

Tried by hand, not in the game: enemy units stronger with each difficulty tier, on tier 5. With 50% more health and damage, the last boss too: Ser Odrane 7 to 1, 74 of 103 rounds quiet. With 50% more damage and 25% more health, not the last boss: Ser Odrane lost one run 1 to 3 and won the next 7 to 1, Magra lost 1 to 4; 46 of 105 rounds quiet.

## Twenty-fifth playtest (2026-12-26)
Full report: `docs/critic-pass-25-report.md`. Verdict: "Would finish and recommend". Challenge 3 to 4 (the tiers push back), the rest unchanged. Five runs by hand, all won: Normal with Ysolt 8 to 0, Ozrith 8 to 0, Pell 4 to 4; Ysolt on tier 3 6 to 1; co-op with Pell and Ozrith 6 to 2.

Evan also asked for "ways to change things to be able to make fun wacky builds". 22 of 48 odd decks hold up against ordinary well-built ones, but a run seldom offers their pieces: they sit on relics, and a run shows 6 or 7 of 40. The critic's ideas, not decisions, best first: Splitting (trait), Cloud Harbor and The Gilded Idol (uniques), a sign when a big bonus fires, The Alchemist's Vat (event), a Bone Colossus that grows, The Jester's Crown, Siren Bell, The Hungry Banner. Tried and left out: Legion Crest, The Grand Catapult, Crown of Thorns, Freezing on every new enemy. Nothing is built until Evan picks.

Fixed: 21 bugs, listed in the report (rules version 48).

## Twenty-sixth playtest (2026-12-28)
Full report: `docs/critic-pass-26-report.md`. Played 4b7af9f. Verdict: "Would finish and recommend". Choice depth 4 to 3 (most gold goes into upgrades, which ask nothing but the path at level 4), the rest unchanged; new row, looks in play: 3. Five runs by hand, all won: Normal with Fenja 8 to 0 and with Ser Odrane as a newcomer 8 to 0; tier 3 with Hadrum (few, high) 6 to 2 on the last life and with Magra (many) 6 to 1; co-op with Ysolt and Ilvane 7 to 1. The usual test player: 22% of 300 solo Normal runs, 12% of 180 for two players (28% on 2026-12-27, before the longer battles).

Tried in test runs, not in the game: paths from level 3 and the other path too at level 6: 59 of 200 solo Normal runs won, 51 of the same 200 without it.

Fixed: 11 bugs, listed in the report (rules version 59). The ideas in the report are the critic's, not decisions.

## Twenty-seventh playtest (2026-12-30)
Full report: `docs/critic-pass-27-report.md`. Played ed4d866, the first pass with the heroes, the three elite fights and bases that never grow. Verdict: "Would finish and recommend". Choice depth 3 to 4 (room is a real choice now) and looks in play 3 to 4, the rest unchanged. Seven runs by hand, six won: Normal with Ozrith 8 to 0, Ser Odrane as a newcomer 8 to 0, Pell 5 to 2; nobody, starting with Corvin Vale, lost 4 to 3; tier 3 with Ser Odrane 7 to 0, tier 4 with Ysolt 7 to 0; co-op with Hadrum and Fenja 7 to 0. The usual test player wins 3 of 100 runs on tier 3.

Tried in test runs on the same seeds, not in the game:
- One elite in each half of every run: 26% of 270 solo Normal runs won, 23% without it; 1.37 relics a run, 0.75 without. At least one elite a run: 26%.
- Hero levels 35% cheaper with `heroGrow` 0.4 (0.55): 43% of 160 runs that start with a hero won, 38% without; level 5 in 83% of fights (68%), in round 8.3 (10.1).
- A hero who survived begins the next round at the base when no unit of his side stands ahead of him: for Corvin, Linnea, Morthen, Ixara and Saela 41% of 100 won (40%), dead within 5 seconds in 7% of those rounds (24%); for Brunna, Drogath and Aurum 13% of 60 (33%). Always back to the base: 35% of 100 and 10% of 30.

Fixed: 26 bugs, listed in the report (rules version 78). The ideas in the report are the critic's, not decisions.

## Twenty-eighth playtest (2027-01-01)
Full report: `docs/critic-pass-28-report.md`. Played fdb12a40 (rules version 85), the first pass with Dragonkin, Tidefolk, Veyra, Oren, Aether's own bonuses and won runs that go on in Endless; the last run on rules version 86 with this pass's fixes. Verdict: "Would finish and recommend". Co-op 4 to 3 (12 of 14 fights took under 3% of the tower, and neither commander changed what the other bought), the rest unchanged. Seven runs by hand, all won: Normal with Veyra 8 to 0, Oren 6 to 2, Oren as a newcomer 5 to 2, Fenja 7 to 1; tier 2 with Ilvane 5 to 2; tier 4 with Ser Odrane 7 to 0; co-op with Veyra and Oren 7 to 0. Three were won on the last life. The ten commanders are ranked by how fun they are, after Evan's "Sir ordane is the best commander. Some of the other commanders aren't very fun."

The usual test player, rules version 85: solo Normal 27% of 660, two players with random commanders 38% of 200, tier 4 3% and tier 5 0% of 66. Rules version 86 with the fixes: solo 16% of 330, two players 18% of 100.

Tried in test runs, not in the game (166 solo Normal runs each, today 22%):
- 100 or 50 gold each round for whoever's units stand farther past the middle: 24% won both ways, fights as long and as quiet, and the enemy earned it twice as often.
- Overtime from round 5 in a run's first battle (279 first battles): as long as before.
- Tidefolk's bonus at 4, set-up battles: worth 4% more army health and damage today; 9% when the wave also hits for 3% of enemies' health, 8% when it heals 15%, 7% when it comes every 3 seconds, 17% when it heals 15% and hits for 6% (10% at 6).

Fixed: 28 bugs, listed in the report (rules version 87). The ideas in the report are the critic's, not decisions.
