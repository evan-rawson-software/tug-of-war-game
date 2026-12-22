# Fifteenth playtest: critic agent report (2026-12-22)

**Verdict: would try a few runs** (fifteenth time, and the closest yet). I can read everything now, and three different plans all built something good. What's missing is danger: once a deck works, nothing in the second half can hurt it until one last fight that ends the run whatever lives you have left.

## How this was judged
- **Live:** three whole runs of the Godot version on main at 71a9893 (2026-12-22), the same version as the 2:32 PM builds, Echoes hidden, 1600x900. I chose every purchase, reward, route and sale myself and wrote the build order for each battle. A script of mine then placed and upgraded in that order and sped through the fighting.

| Run | Plan | Result |
|---|---|---|
| 1 | Follow the tags, spread the head starts. Became six Storm | Won 10 in a row, lost the last boss in round 22, **over with all three lives left** |
| 2 | Every head start on one building at a time | Won, 10 to 1. Last boss down in round 5, tower untouched |
| 3 | No plan: first cards I liked, even upgrades | Won, 11 to 1. Last boss down in round 8 |

- **Test runs:** 347 whole runs by the ordinary smart bot, and 240 to 344 for each question below, always on the same seeds as the runs they are compared with.
- **Not judged:** sound, speed and look on a real graphics card, co-op and controller.
- **Slips of mine:** in run 1 my script left the first market with 50 crowns unspent. In run 2 it took a normal battle where I meant to take the elite, and in that run's second battle up to 730 gold sat unspent for some rounds.
- **Not counted as faults, by design decision:** quiet middle rounds, towers that collapse at once, the mostly empty base, one placement for each copy, limited inventory space and reroll prices that reset.

## What works
1. **Six Storm.** The gold "Storm 5 → 6" on a market card made me rework my inventory for one more building. In the last boss fight it chained lightning through whole waves. This morning nothing on that card would have told me. (pictures 1, 2, 3)
2. **The market is the best room in the game.** Money, space and tags pull against each other every time, and there's rarely one right answer.
3. **Three plans, three working decks.** Wide tags, one carry and no plan all reached the last boss.
4. **Losing the last boss was the best fight of the day.** 22 rounds, nine of my ten buildings down, both towers hurt. It's what more late fights should feel like. (pictures 4, 5)

## The top three problems
### 1. The second half has no danger, then one fight takes everything
- **What happens live:** between the mid-run boss and the last boss I fought 16 battles over three runs and won all 16. My tower never fell below 92% health. Then run 1 lost one fight and was over, with three lives I had never needed. (picture 6)
- **What the bot says:** it wins 45% of runs. Of the runs it loses, **47% end at the last boss, and 65% of those still had all three lives.** On floors 11 to 15 it wins 83 to 88% of its battles.
- **Why it bothers me:** lives are the run's health bar, and the fight that matters most ignores them. The rest fire right before that boss offers a life that is worth nothing there. In Slay the Spire I arrive at the boss with what the act left me. Here I arrive full, or it makes no difference.
- **Fix:** see "The one change I'd make first".

### 2. A strong deck wins before it is a deck
- **What happens:** in run 2, from the mid-run boss on, seven fights ended in rounds 4, 4, 3, 4, 4, 4 and 5. I owned up to nine buildings and placed three to six of them. (pictures 7, 8)
- **Why:** two buildings arriving at level 3, with a Boneyard doing most of the damage. The enemy's buildings mostly start at level 1.
- **Is stacking head starts too strong?** I expected yes. **The answer is no:** the bot won 49% of runs stacking everything on one building against 45% spreading, over 344 seeds. 48 seeds were won only by stacking and 34 only by spreading, which is within chance. So don't weaken head starts. The enemies are what's behind.
- **Fix to try:** let the enemy's best building arrive at level 2 in the second half. Tested below.

### 3. Relics and the Turncoat's Oath don't show the counts
- **What happens:** building cards now say "Dwarves 3 → 4". Relic cards for a faction or element don't say how many you own, and neither does the screen where you change a building's faction or element. About half of my relic offers had nothing for my deck, and the card didn't help me tell. (pictures 11, 12)
- **Why it bothers me:** those are the two screens where the count decides the pick.
- **Fix:** the same small count on both, nothing more.

## Scorecard
| Area | 14th | 15th | Why |
|---|---|---|---|
| Choice depth | 4 | 4 | Markets and space are real puzzles, and stacking head starts turned out not to be an always-right answer. Placement in the late game still isn't a choice when I only need four buildings |
| Compounding and synergy | 4 | 4 | Six Storm, six Earth, four Dwarves. A 5 needs the late deck to be used, not just owned |
| Readability | 3 | **4** | Counts on cards and true head start numbers. I knew what every building card meant. Relics and the "What beat you" line keep it from a 5 |
| Run shape and pacing | 3 | 3 | The start is fair now. The second half is flat and then all or nothing |
| Challenge and mastery | 3 | 3 | Plain stops are no longer harder than elites, which is better. But 16 of 16 is not a challenge, and there is nothing to ask for when I want more |
| Replay pull | 4 | 4 | Losing run 1 made me want run 2. Winning run 2 that easily made me want run 3 a little less |

## The old complaints, one by one
| Complaint in pass 14 | Now |
|---|---|
| Echo stops far harder than the game was tuned for | **Gone** while Echoes are hidden. I saw no trace of them on any screen |
| Once the deck clicks, the end is a formality | **Still there**, and it's now the main problem |
| Cards don't say you're close to a bonus | **Fixed** on building cards, not on relics or the tag change |
| Stacking head starts may be always right | **Settled: it isn't** (49% against 45%, within chance) |
| Buildings with a head start showed level 1 numbers | **Fixed**, seen right in all three runs |

## Closest games I've played
- **Slay the Spire (305 h, both games):** there the act wears me down and the boss collects. Here nothing wears me down.
- **Backpack Battles (30 h):** the packing is as good. There a loss costs a life up to the very last fight, which is the rule I'd copy.
- **Super Auto Pets (28 h):** same, lives count to the end, so a bad last fight is a scare and not a wall.

## The one change I'd make first
**Let lives count at the last boss.** Losing to it costs a life, pays the normal loss reward, and you fight the same boss again until you win or run out. **This would reverse a rule Evan chose on December 17** ("losing the boss battle ends the run regardless of lives left"), so it's his call. Tried with the bot, not in the game, on the same 288 seeds:

| Last boss | Runs won, loss ends the run (today) | Runs won, lives count |
|---|---|---|
| As it is | 44% | **50%** |
| Its opening buildings one level higher | 38% | 43% |
| Its best building one level higher | 38% | 41% |
| All its buildings one level higher | 19% | 23% |

- **A tougher last boss alone is the wrong fix.** It costs 6 points of runs won and makes the all-or-nothing part worse. I asked for it last time, and I take it back.
- **It isn't a free win.** Of the 78 runs that got another try, the bot won 18. It never learns from the first try. A person can, so expect more than 50% from players.

**Then put the danger in the second half.** With lives counting, the spare points can go to tougher enemies on the way there. On the same 240 seeds:

| Enemy's best building in the second half arrives at | Runs won, loss ends the run | Runs won, lives count | Second-half battles won | Runs with no loss in the second half |
|---|---|---|---|---|
| Level 1, and 2 on the last battle floor (today) | 45% | 51% | 82% | 40% |
| Level 2 from the first floor after the mid-run boss | 45% | **49%** | 77% | 33% |
| Level 3 from that floor | 36% | 40% | 65% | 14% |

Level 2 keeps runs won inside the 45 to 50% goal and adds a little danger: clean second halves go from 40 to 33%. It is a small step, and I would feel it only with a weak deck. Level 3 is real danger but costs too much. Give or take 6 points each.

**How to test it:** in the next playtest fewer than half of the runs should reach the last boss with every life left, and a lost first try should make me change my build order, not start over.

## Smaller design notes
- **"What beat you" still misses flyers.** In run 2 Frostwings flew past everything I owned, and none of my units could hit them. The line said nothing about it.
- **The promised counter was the worst card again:** a Pikeyard rolled 40% and 30% below average. (picture 9)
- **Rest at the last fire** is greyed out with full lives, which is where I stood in two of three runs. (picture 10)
- **Surveyor's Stakes** is still a relic I only take when the other two are worse.
- **First battles** went 16, 12 and 16 rounds, most of them with neither tower touched. Decided before, so not scored.

## Plain bugs
1. **Fixed: "Unarmored armor resists it."** Steps: lose a battle where most of the damage was Magic and read "What beat you". The armor tips in battle and on cards said "Unarmored armor" too. Now it reads "Unarmored units resist it." (pictures 5 and 13)
2. **Fixed: the battle report's scroll bar touched the Kills column.** Steps: finish a battle with so many buildings that the report scrolls. There is now a gap. (picture 5 shows it before the fix)

**On main after 71a9893:** 5cca304, both fixes with tests, then the commit that adds this report. All 28 tests pass. The 2:32 PM builds don't have the two fixes.

**Last pass's bugs** stayed fixed. No engine errors in three runs.

## Questions, most important first
1. Should losing the last boss cost a life, with another try, instead of ending the run? **Answered by Evan, 2026-12-22: "Keep it as it is".** The rule stays.
2. If so, should the enemy's best building arrive at level 2 all through the second half? (It takes back part of "Ease the ramp" from December 19, which starts that later on purpose.) **Answered by Evan, 2026-12-22: "Yes, make them tougher".** In the game.
3. Should relic cards and the Turncoat's Oath show how many you own, like building cards do? **Answered by Evan, 2026-12-22: "Yes, show it there too".** In the game.

## Pictures
In the project files, in the `critic-pass-15` folder beside this report: 1 a count on a market card, 2 the count while making room, 3 the card that made six Storm, 4 the last boss in round 13, 5 lost in round 22, 6 the run over, 7 one Boneyard carrying a fight, 8 the last boss down in round 5, 9 the counter with the worst roll, 10 rest with full lives, 11 relics without counts, 12 the Turncoat's Oath without counts, 13 the report's line before and after the fix.
