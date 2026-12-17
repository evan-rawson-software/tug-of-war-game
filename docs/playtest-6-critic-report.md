# Sixth playtest: critic agent report (2026-12-17)

Played the GitHub Pages build (041fe55) with the owner's game-critic taste. 3 battles in the browser (the narrowest browser width is 500, so "phone" was 500x844; "wide" was 1280x800). I also ran headless battles in Node with the game's own sim.js and data.js: 30 seeds per plan, comparing this build ("new") with b77bc8f, the build before these changes ("old"). Those are marked "sim". Nothing in the repo was changed.

**Verdict: Would try a few runs.** The enemy now fights back, and stalls now end. But a win is still one carry building, and supports have made that carry stronger. Overtime usually ends a battle with a life tax at the start of a round, not with a fight.

## Battles
- B1 First-timer, phone (browser): Doomflinger Pit, Tempest Throne, Gargoyle Perch, Moonwell, Nightblade Den vs Orcs + Humans. Won at the start of round 17: the 800 overtime loss took the enemy tower from 528 to 0. My tower ended at 505 of 5,020. No tower was hit from round 3 to round 9. Doomflinger's level 3 broke the stall in round 10. Doomflinger (L4) dealt 21,755 of 26,824 damage (81%). Gargoyle dealt 0 damage and got 0 kills all battle. In round 16 my units did no damage to the tower. I ended with 440 gold unspent. The enemy upgraded its gold mine to L5 and its tower to L3, had five spawners at L3, and added Wyverns and Ironhide in round 11 to answer my build.
- B2 Support-heavy, wide (browser): Doomflinger Pit with Lightning Rod, Brimstone Altar and Heartwood Grove touching it, plus Tempest Throne, vs Elves + Demons. Lost round 11, shutout: the enemy tower was at 3,700 of 4,000 and lost only its overtime tax. Three auras took Doomflinger's damage from 42 to 86.2 (2.05x for 175 gold), and L2 took it to 120.7. The enemy built 3 Frostwing Aeries at L3, and Doomflinger "Cannot hit flyers". My tower took 1,067 in round 8 and 1,118 in round 10. It was a fair loss and easy to read: I had nothing that could hit flyers, and the enemy found that gap and stacked into it.
- B3 All-melee Humans, wide (browser): Winterguard Keep (to L3), Pikeyard, Spymaster's Lodge vs Dwarves + Orcs. Lost round 7, shutout (enemy tower 4,000 of 4,000). Siege did 9,315 of the 10,240 damage my army took. The enemy's Frostbreaker Hall (L4) dealt 12,804 damage (89% of the enemy's total) with 27 kills, from only 3 enemy buildings. This was not a stall; my melee army was crushed.
- B4 Single carry: skipped in the browser. B1 (81%) and the sim cover it.
- Sim, wins out of 30 (old to new): first-timer 29 to 26 (shutouts 15 to 8); Dawn Cannon + Frostbreaker 28 to 16; all Orcs 30 to 30; all Humans 17 to 9; all melee 21 to 14; greedy 30 to 29; flyers 25 to 19; pure flyers 21 to 15; Stormbow 30 to 27; Doomflinger 24 to 20; Tempest 29 to 20; support + Dawn Cannon 30 to 28; cheap units + supports 10 to 3; Brimstone support 28 to 23. Random loadouts (100 each): upgrading 84 to 65 wins, never upgrading 19 to 14.

## Scorecard (fifth to sixth)
- Choice depth 3 to 3: supports add a placement puzzle, but the answer is always "every aura touches the carry".
- Compounding and synergy 4 to 4: the multipliers stack and you can feel them (42 to 86.2 damage). But that is the same one-carry build again.
- Readability 3 to 3: the Support line and the overtime warning are clear. Stale hints, no breakdown of multipliers and misleading aura rows cost as much.
- Run shape and pacing 3 to 3: stalls now end, but 25% of sim battles end on overtime's first tick of a round, not in a fight. B3 was over by round 7.
- Challenge and mastery 2 to 3: random upgrading loadouts win 65 of 100 (was 84), and shutouts fell from 45 to 37. The enemy counters builds (Frostwings vs B2, Siege vs B3). There are still no difficulty tiers.
- Replay pull 3 to 3: more resistance, but no new content and no reason to try a different archetype.

## Fix check
1. Bug fixes:
   - Flyers: work (sim). Pure flyers now win 15 of 30, and no flyer held still with no ground units. The fifth report had them at 0 of 20, but my run of the old build gives 21 of 30, so that plan was built differently and the drop to 15 comes from the stronger enemy (inferred).
   - "Tile is taken" hint: works within a round. It cleared on Upgrade (B1) and on Sell (B3). But it can carry into the next round (see Bugs).
   - "No room for X": appears (B1, B2, B3), but it also carries over between rounds.
   - Faction filters: wrap at 500 wide.
   - Tower-shot line: gone in the build phase (B3, rounds 4 to 5).
   - Tempest Throne card: updated.
   - Enemy tower life: still rises on upgrade (B1 enemy max 5,314). The same is true for the player's tower, which makes a tower upgrade work as a heal during overtime.
2. Smarter enemy: works. In the sim, enemy spending on new buildings fell from 45 to 67% to 30 to 38%, and spending on milestones rose from 1 to 7% to 11 to 20%. Enemy building count fell from 9 to 11 to 5 to 7, and the highest enemy level rose from 2 to 3 or 4. In the browser the enemy upgraded to L3/L4 and countered my build in all 3 battles.
3. Overtime: works as a stall breaker. The warning shows in round 9 and overtime starts in round 10. Across 570 sim battles it changed the winner in 56 (34 to a player loss, 22 to a win), shortened 228 battles by an average of 1.5 rounds, and ended 144 (25%) on the first tick of a round. In 24 battles both towers reached 0 at the same moment. With overtime switched off, wins were nearly the same, and no battle went past 40 rounds.
4. Supports multiply the carry: works, and it is strong. With 4 L1 auras, Dawn Cannon's 55 damage becomes 129.9 (2.36x); with the auras at L5 it becomes 428.6 (7.8x). With supports removed in the sim: support + Dawn Cannon falls from 28 to 17 wins, Tempest from 20 to 12, Stormbow from 27 to 19, all Dwarves from 27 to 20; most other plans change by 2 or fewer.

## What worked
- The enemy now has a plan. B2's 3 Frostwing Aeries against a ground-only carry, and B3's Frostbreaker L4 against Heavy armor, were losses I could read and learn from.
- Support cards say exactly what they do ("15% more damage, and 10% more for each level"), and the damage line moves the moment an aura is placed.
- The "Overtime starts next round" line in round 9 gives fair warning.
- The end-of-battle tables explained every result, including the enemy's side.

## Top 3 problems
1. One building still does all the work, and supports make it worse. Top-building share is unchanged (33 to 71% in the sim, 81% in B1, and the enemy does it too: 89% in B3). Auras multiply each other on the same spawner with no cap, so every aura goes next to the carry. Upgrading the auras is a trap: about +8.7% for about 36 gold, against +40% for 45 gold on the carry. In the sim, upgrading only auras wins 0 of 30, and upgrading only the carry wins 28 of 30. Fix: add the aura bonuses together instead of multiplying them, cap the total (for example +60%), and make an aura level worth about as much as a carry level. Or give each extra aura on the same spawner less.
2. Overtime ends battles with a tax tick, not a climax. 25% of sim battles end on the first tick of a round. Buying tower levels (which heal) beats buying army. B1 was won by the tax while my units did 0 tower damage that round and 440 gold sat unspent. Fix: put the pressure on the armies instead (for example, units deal double tower damage and +25% damage per overtime round), and stop tower upgrades from restoring current life once overtime starts.
3. Melee, all-Humans and cheap swarms still lose, now to the clock or to a hard counter. In the sim: all Humans 17 to 9 wins, all melee 21 to 14, cheap units + supports 10 to 3 (24 overtime losses). Siege dealt 91% of the damage B3's Heavy army took. Fix: give Heavy melee an answer to Siege (a Humans faction or partner effect that reduces Siege damage), and let a melee push that holds midfield chip the enemy tower, so holding the line scores something.

## Bugs and interface problems
- Hints carry over between rounds. "That tile is taken, so Doomflinger Pit is selected instead" was still showing in the next build phase with nothing selected (B2). "No room for X" carried from one round into the next (B2: Tempest, rounds 6 to 7; B3: rounds 1 to 3).
- A build card stays selected after you place the building and across rounds. Its hint still says "Placing Spymaster's Lodge (75 gold): tap a gold-edged tile" when you cannot afford it (B3, 15 gold).
- You can place an aura touching no spawner with no warning. Its card shows nothing about that ("No partner touching" refers only to the partner effect) (B3).
- Each aura's end-of-battle row says "touching spawners dealt N", which is the carry's total damage, not the bonus that aura added. In B2 three auras each claimed the same 2,579.
- A spawner's damage line shows only the final number (42 to 86.2) and never which aura added what.
- Doomflinger's partner line says "(Active: touching Brimstone Altar.)", but its effect only works with a touching spawner, and Brimstone is an aura (ui.js around line 184 checks partner(), not kind).
- Gargoyle Perch: 0 damage all of B1. It waits until the front line reaches the enemy tower (sim.js around line 410), and that never happened.
- 1x2 buildings do not rotate. "No room for Pikeyard" was shown while a free horizontal pair existed (B3).
- Fast-forward resets to off each new battle.
- The lane is drawn diagonally from bottom-left to top-right at both widths (inferred: possibly not the intended layout).
- The console showed errors or warnings whose text the browser hid; not investigated.

## Critic's open questions
- Is overtime meant only to break stalls, or to be the battle's climax? The answer decides whether a tax is enough.
- Should tower upgrades heal during overtime? Right now they are the best buy in overtime.

## Not tested
Co-op (none in the build); B4 single carry in the browser (covered by B1 and the sim); Moonwell, Heartwood and Bone Chill effects beyond the damage numbers; Rune Forge refund on screen; the hidden console messages; difficulty tiers (none exist).
