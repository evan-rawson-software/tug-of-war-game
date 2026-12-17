# Fifth playtest: critic agent report (2026-12-17)

Played on the GitHub Pages site with the owner's game-critic taste. 4 battles in the browser (the browser's narrowest width is 500, so "phone" was 500x844), plus 160 headless battles that run the game's own sim.js and data.js in Node (marked "sim").

**Verdict: Would try a few runs.** The fixes landed and the economy is real now, but every win is still one building at one upgrade breakpoint, against an enemy that buys copies instead of upgrading.

## Battles
- B1 First-timer (browser): Doomflinger Pit, Wyvern Roost, Tempest Throne, 2 Gargoyle Perches, Nightblade Den vs Undead + Demons. Won round 12, tower 3,948/4,000. Doomflinger 62% of damage. Its level-3 milestone broke the stall (enemy tower 4,583 to 3,008 to 502 to 0).
- B2 Wide 1280x800 (browser): vs Humans + Elves, left at round 6 (scale test).
- B3 Greedy + Dawn Cannon/Frostbreaker (browser): Frostfang Bazaar, Crossroads Market, Frostbreaker Hall, Dawn Cannon, Rune Forge, Gargoyle Perch vs Humans + Elves. Won round 7, tower 4,000/4,000. Dawn Cannon (L4) 92% of damage. Gargoyle 0.
- B4 One faction, all Humans (browser): vs Humans + Dwarves. Stalemate, left at round 13. Tower 3,753; enemy tower never touched; neither moved for 3 rounds.
- Sim, 20 seeds each: First-timer 17/20 (16 shutouts); Dawn Cannon + Frostbreaker 18/20 (median round 12); All Orcs 20/20 (by round 7); All Humans 11/20; All melee 14/20; Greedy 20/20; Flyers with a ground army 17/20; Flyers only 0/20. Counter-picking barely matters because the enemy never adapts (inferred).

## Scorecard (fourth to fifth)
- Choice depth 3 to 3: economy is a real pick now, but one carry decides.
- Compounding and synergy 4 to 4: milestone levels break stalls.
- Readability 4 to 3: stale card text, misleading hints, units drawn as dots and triangles.
- Run shape and pacing 3 to 3: a shutout by round 7 to 12, or a dead stall.
- Challenge and mastery 3 to 2: in the sim, random loadouts that upgrade win 83/100 (71 shutouts); the same never upgraded win 4/100.
- Replay pull 3 to 3.

## Fix check
1. Splash cap: works (code). Tempest Throne's card still says "hits all enemies around the target".
2. Milestone prices: works. Dawn Cannon L2 31, L3 75, L4 74; Frostbreaker L2 21, L3 50. Prices zigzag.
3. Melee holds the line: as described.
4. Frostwing: partly. Holding and diving works, but flyers hold forever if their side has no ground units (seen in B2).
5. Gargoyle: partly. Dived for the tower in B1 (504 + 336 damage); 0 in B3; pure flyers do 0 in the sim; enemy Perches average 19 damage.
6. Frostfang Bazaar: works. Paid 125 by round 7 in B3; enemy averages 209 gold per copy.
7. Wide scale: partly. Battle draws 1.6x, but the build-phase lane stays 1x, so it jumps size between phases, with empty space below at 1280x800.
8. Units over the player tower: not reproduced. The enemy tower is drawn before units, so units can cover that one (inferred).

## What worked
- Milestone levels as power spikes; you feel the stall break.
- Economy buildings pay (B3: about double base income by round 6).
- The damage breakdown after each battle explains the win.

## Top 3 problems
1. One building does all the work (Dawn Cannon 92% in B3, Doomflinger 62% in B1; sim median top share 46 to 60%). Critic's fix: make each level past 4 worth less, or have support buildings multiply the carry instead of adding their own damage.
2. No resistance: the enemy buys copies instead of upgrades (76 Frostbreaker copies in 60 sim battles) and never builds its gold mine; shutouts are the norm. Critic's fix: enemy upgrades at milestone levels and buys its gold mine; add difficulty tiers.
3. Melee and Humans stall (B4: no tower moved for 3 rounds; Tithe Chapel paid 0 since no unit survives a round). Critic's fix: a stall breaker such as overtime damage to both towers after round 10; pay Tithe for units that reach midfield.

## Bugs and interface problems
- Flyers hold forever when their side has no ground units.
- The "That tile is taken... pick a gold-edged tile" hint stays after tapping or selling your own building, even with no gold-edged tile.
- A 2x2 building can be locked out with no warning (Winterguard Keep had no legal slot from round 6 to 10).
- The faction filter row overflows at 500 wide.
- A frozen tower-shot line is drawn during the build phase.
- The enemy tower's current health rises when it upgrades (4,477/4,600).
- Tempest Throne's card text is stale.

## Critic's open questions
- Is a stall meant to end without help?
- Should survivor bonuses (Tithe Chapel, Veterans) work for an all-melee army?

## Not tested
Counter-picker in the browser (sim only); Rune Forge milestone refund on screen; Cinderburst and Wildfire on screen.
