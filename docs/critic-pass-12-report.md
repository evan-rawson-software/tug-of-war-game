# Twelfth playtest: critic agent report (2026-12-22)

**Verdict: would try a few runs** (twelfth time). The run around the battles is clearly better than four days ago. Inside a battle, putting all my gold into one cheap building still beats building a base.

## How this was judged
- **Live:** two whole runs of the Godot version on main at 84ec98d (2026-12-22), 1600x900. One won 11 battles to 0, one lost 0 to 3. I played the screens and early battles by hand. A script of mine placed and upgraded in most later battles, following my build plan at 4x speed.
- **Test runs:** 400 whole runs by the smart bot (seeds 1 to 400, 3,695 battles), 150 runs each with 12 Bronze buildings forced as the main one, and 150 runs each of four possible fixes. No Echo battles in these. The bot doesn't chase factions the way a person would.
- **Not judged:** sound, and the look on a real graphics card. I ran the simpler renderer in software.
- **Different version:** pass 11 was one battle in the browser demo plus a bot study, and this is two full runs in Godot. The same rules sit under both, so bot numbers compare fairly. Live impressions of the map, rewards and boss don't, because pass 11 never got that far.
- Main has moved since (unit looks by rarity and level, a cap on Longbow's range, text fixes). Those aren't in the scores.

## What works
1. **The War Map.** The whole run is visible and routes matter. A route now has about 8.5 forks after floor 1 (was 1.8), and none has zero (was 22%).
2. **The Quartermaster.** 160 crowns, readable cards and a real first decision. At the first market I sold Thunderhoof Stables to afford Lone Banner and Fallen Bastion. That was the best choice of the run.
3. **Losing tells me why.** "Most of the damage came from Gargoyle Perch and Flamecaster Foundry, mostly Siege damage. Light armor resists it." One line, and I knew what to look for.
4. **One real combo.** Bloodtusk Totem counts as an extra Orc, so a single Orc building switched on Warband and doubled my Lancers. More of that, please.

## The top three problems
### 1. One cheap building with all my gold beats a base
- **What happens:** I won the mid-run boss with three buildings on the board. I won battle 2 with one. In test runs one building does at least half the damage in 82% of battles (was 83%). Bases end with 4 buildings and about 32 of 49 tiles empty, and 57% of building gold goes into a single building. No faction or element reached 4 different buildings in more than a sliver of battles (under 1%, though the bot does not chase them), so the bonuses at 4 and 6 are close to dead. Gold buildings brought to a battle get placed 16% of the time.
- **Why it bothers me:** I have 2,000 hours in Path of Exile because the parts add up. Here the shapes, tags, auras and Golds are good parts, and the best play ignores them.
- **Fix:** make each further level of the same building cost more, faster. See "The one change I'd make first".

### 2. Same price, wildly different strength
- **What happens:** as the main building, Frostfang Kennels wins 65% of test runs, Fallen Bastion 61% and Frostbreaker Hall 60%. Barrow of Wights wins 20%, Nightblade Den 14% and Cinder Crypt 12% (give or take 5 to 8 points). All are Bronze. My run built around tags with Nightblade Den went 0 to 3.
- **Why it bothers me:** a best pick so obvious isn't a choice. It's better than last time, when Fallen Bastion alone led 54% of battles. Now four Bronzes share 82%.
- **Fix:** lift the bottom three before touching the top. Aim for every Bronze between 35% and 60% as the main building.

### 3. Act two runs out of decisions
- **What happens:** I stood in a market with 285 crowns and nothing I wanted, and markets have no reroll. Events, anvils and camps mostly lead to the same "upgrade one building" screen. Several relic picks were dead for my buildings, and Surveyor's Stakes adds tiles to a board that's already empty. Tempest Throne (Gold, 110 gold in battle) did 1,516 of about 10,800 damage in the one battle I got it down. Then the final boss fell in round 6 without scratching my tower.
- **Why it bothers me:** a run should get richer and end on a scare.
- **Fix:** paid rerolls in markets, relic offers that lean towards tags you own, and two or three events that change a rule and not a level. Then give the last boss a second wind.

## Scorecard
| Area | 11th | 12th | Why |
|---|---|---|---|
| Choice depth | 3 | 3 | Map, shop and rewards ask real questions now, but in battle "level the best Bronze" answers most of them |
| Compounding and synergy | 4 | **3** | Levels compound, combos rarely do: 3.7 different buildings per base, bonuses at 4 and 6 almost never on, Golds placed 16% of the time |
| Readability | 4 | 4 | The loss line and exact upgrade numbers are excellent; no 2/4/6 counts on the loadout, unexplained Echo icon and "Other" damage |
| Run shape and pacing | 2 | **3** | Real routes, two acts, rest sites, no empty loadout screen; held back by the thin second act and flat boss |
| Challenge and mastery | 3 | 3 | Losses are fair and explained; 11 to 0 and then 0 to 3 says the opening shop decides a lot, and there's nothing harder to ask for |
| Replay pull | 3 | 3 | Map and shop change every run, but I'd open with the same three buildings on run 20 |

Two notes on fairness:
- **Compounding:** part of this drop is me correcting myself. The rules didn't get much worse here. The partner bonus I praised last time is gone (a deliberate choice), and this time I measured how rarely the rest happens.
- **Run shape:** quiet middle rounds are intended now (design decision of 2026-12-19), so I didn't count them. Counted as last time, this score would still be 2.

## The old complaints, one by one
| Complaint in pass 11 | Now |
|---|---|
| Towers don't move, then collapse | **Unchanged, and intended.** Live, 48 of 126 round changes moved no tower, and one enemy tower sat still for 15 rounds. In test runs 51% of battles have a single round that takes half a tower or more, and the winner's tower is untouched in 43% (was 44%). Not counted, by design decision |
| One building does most of the work | **Still true:** 82% of battles (was 83%). The name varies more now |
| First fight lost at the draft | **Better.** You pick between first enemies by faction, and a loss offers a counter. Test runs win the first fight 64% of the time |
| Early runs on rails | **Fixed.** Forks everywhere, a shop start, and the loadout skipped until there's a choice in it |
| Gold buildings arrive too late | **Still true, for a new reason.** There's room now, but levelling a Bronze is a better use of the gold |

## Closest games I've played
- **Backpack Battles (30 h):** it wins on filling space, because every tile is worth fighting over. Here I leave two thirds empty. This game explains a loss better.
- **Slay the Spire (305 h, both games):** the map now gives me the same "which road" feeling. Spire's second act forces me to change my deck. Here nothing made me change.
- **Rogue Tower (29 h):** same lane defence itch, but it keeps changing what's right during a run.

## The one change I'd make first
**Make upgrade prices climb twice as fast.** Today each level costs 40% of the building's price more than the one before. Make that 80%. For a 50-gold Bronze, the upgrades to levels 2, 3, 4 and 5 go from 30, 50, 70, 90 to 30, 70, 110, 150. The first upgrade stays cheap, and the enemy pays the same.

I tried four versions, 150 test runs each on the same seeds:

| Version | One building does half the damage or more | Buildings placed | Rounds | Runs won |
|---|---|---|---|---|
| Today | 82% | 4.0 | 11.5 | 47% |
| **Upgrade prices climb twice as fast** | **51%** | **5.9** | **12.2** | **56%** |
| Weaker levels | 39% | 7.2 | 14.5 | 35% |
| Cheaper extra copies | 86% | 4.1 | 11.5 | 39% |
| Weaker levels and cheaper copies | 27% | 8.0 | 14.1 | 25% |

Weaker levels spread the damage more, but battles run three rounds longer. Win rates here are give or take 8 points, and enemies may need a little more strength after it. Not tested together with the features still being built.

**How to test it:** in the next playtest, count buildings on the board at the end and note the share of the top one. I want six or more buildings and no building over half the damage in most battles.

## My guess at the work that isn't merged yet (not in the scores)
- **One placement per copy:** a small help at most. Bases already hold about four buildings, nearly all different, so gold may just go into more levels. It does stop the enemy's triple Kennels, which ended my second run.
- **Rolled stats up to 40% either way:** helps problems 2 and 3, because a great Cinder Crypt beats a poor Kennels and there's something to hunt for with spare crowns. Likely to worsen problem 1: a great roll on a strong Bronze is even more reason to level only that.
- **Grid inventory:** helps problem 3 most. Crowns finally have a second use, and space makes me say no to things.
- **Beastkin:** risky as designed. It pays for empty ground, and boards are already two thirds empty, so the bonus could come free.
- **Automata:** the best news for problem 1, since it pays for having several bodies on the board. Single copies will make it slower to get going.
- **Build area look:** no effect on these scores.

If only one thing goes in beside them, make it the upgrade price.

## Plain bugs
Checked again in the code of the newest main (737b91c) unless it says otherwise.

**Still open**
1. **Unit models are never freed after a battle.** Steps: play several battles in one sitting and watch the orphan node count. On 737b91c it grew 0, 292, 602, 876, 1,150, 1,454 over five short battles (260 a battle on 84ec98d). Cause: `godot/battle/battle_units.gd` moves removed units into `k.pool`, and only `refresh_art` frees that pool. Free the pools when the battle scene goes.
2. **Units turn grey and see-through late in a run.** Steps: play about ten battles without restarting, on the simple (OpenGL) renderer. Seen on Wights, Grunts and Frostbreakers that aren't cloaked, with the error "Too many instances using shader instance variables". Probably the same leak. Seen on 84ec98d, not played on 737b91c, and not checked on a real graphics card. (`8-see-through-units.jpg`)
3. **Names are cut off in the market's sell list.** Steps: own Frostfang Kennels with a camp or anvil level, open a market at 1600x900 or 1920x1080. It reads "Frostfang Kennels L" with the level gone. "Thunderhoof Stables" loses its end too. Seen on 84ec98d, and the market screen hasn't changed since. (`6-market-names-cut-off.jpg`)
4. **The loss reward can counter the wrong enemy.** Steps: lose to an enemy whose damage comes from few heavy units but whose list includes a swarm building. My report blamed Gargoyle Perch and Flamecaster Foundry (both Heavy), and the reward said "Cinder Crypt is strong against the Unarmored armor that beat you". Cause: `mainArmor()` in `godot/run/run.gd` counts units in the enemy's whole list, not what it built or what hurt you. That's how it was first written, so it may count as a design choice. Using the battle report's top damage dealer would match the promise. (`7-loss-reward-wrong-counter.jpg`)

**Already fixed in the newest main**
- Three false loading tips (an extra unit every third level, full-price milestone levels, and scouting showing the number of building kinds).
- "Starts at level 3" panels showing level 1 numbers.

**Unsure:** on the end screen the smoke over the fallen tower drew as hard dark discs. That may only be software rendering. (`9-run-won.jpg`)

## Open questions
1. Should tag bonuses at 4 and 6 be something most good runs reach, or a rare prize?
2. Is the last boss meant to be the hardest fight of the run?

## Pictures
In the project files, in the `critic-pass-12` folder beside this report: 1 the Quartermaster, 2 the War Map, 3 the mid-run boss beaten with three buildings, 4 round 14 with a handful of units, 5 the "What beat you" line, 6 names cut off, 7 the wrong counter, 8 see-through units, 9 the end of the winning run.
