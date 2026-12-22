# Thirteenth playtest: critic agent report (2026-12-22)

**Verdict: would try a few runs** (thirteenth time), and the closest it has been to the next step up. Packing the inventory and hunting good rolls gave me real choices all run. But the run is hardest at the start and easiest at the end, and collecting a faction makes me lose.

## How this was judged
- **Live:** two whole runs of the Godot version on main at f177611 (2026-12-22), 1600x900. A Beastkin run, won 9 battles to 3, and an Automata run, lost to the last boss with 7 wins and 4 losses. The inventory was full several times in the second. I made the shop, reward, inventory, market and route choices and the early placements by hand. A script of mine placed and upgraded in most rounds and sped through the fighting.
- **Test runs:** 600 whole runs by the ordinary smart bot, plus 100 to 400 runs for each question below. No Echo battles in these.
- **Not judged:** sound, speed and look on a real graphics card (I ran a software renderer at 2 to 5 frames a second, so I can't speak to how it feels in real time), co-op and controller.
- **One slip:** in the winning run my script left a market without a building I had chosen (Sunfire Circle, 40 crowns). I added it by hand and paid for it.
- **Not counted as faults, by design decision:** quiet middle rounds, towers that collapse at once, and reroll prices that reset after each battle.
- Main has moved since (the browser code is gone, some fixes from the walk of the merged game, new training Echoes). The bugs were checked again in the code of b2c5f99. The scores were not.

## What works
1. **The inventory is the best new thing in the game.** To take Stormcrow Rookery I sold Sunfire Circle, turned two buildings and got it in with a tile to spare. Later I packed 19 of 20 tiles to fit Cinderfox Burrow. That is the Backpack Battles itch, and it happened all run. (pictures 3, 4, 5)
2. **Rolls give me something to hunt.** The coloured frames read at a glance, and "a great Bronze or a poor Silver" is a real question.
3. **Rewards and markets ask real questions.** Six options after a win, and a market where 55 crowns could go four sensible ways. Last time I stood in one with 285 crowns and nothing I wanted.
4. **One building no longer does all the work.** It does half the damage in 49% of battles, down from 82%.
5. Meeting my own last run as an opponent ("Your Echo from Dec 22") made me grin.

## The top three problems
### 1. The run is hardest at the start and easiest at the end
- **What happens:** eight of my eleven wins in the second act took five rounds or fewer, some without a scratch on my tower. In the first run the last boss died in round 4 with three of my buildings still in hand. (It did beat my second run, in round 13, with flyers my melee army couldn't hit.) The bot sees the same curve: it wins its first battle 52% of the time (64% last pass) and its ninth 88%. One lost run in four is over by floor 4. When it beats the boss, its tower is untouched 38% of the time.
- **Why:** my best building starts the boss fight at about level 3 while every enemy building starts at level 1. In the first battle I have about three buildings and the enemy has four.
- **Why it bothers me:** I beat Path of Exile's endgame bosses because they made me prove the build. Here the build is proven by floor 9 and I never get to place it all.
- **Fix:** lighter enemies in the first act, tougher ones in the second. See "The one change I'd make first".

### 2. Collecting a faction is a trap
- **What happens:** the game shows me 2, 4 and 6 marks everywhere, so I chase them. The bot wins 49% of runs ignoring them, 44% when it leans towards them and 34% when it goes all in. Only 3.5% of battles reach a bonus at 4 and almost none reach 6. At the same point in a run, having 4 wins no more battles than having 2.
- **Why:** 2 gives the bonus to that faction's units, and 4 gives the same bonus to the whole army. By the time I own four, most of my army has it already.
- **Why it bothers me:** "find the combo, break the game" is 1,300 of my hours, and this is where the combo should be.
- **Fix:** make the bonus itself stronger at 4. I tried that for both sides (evasion 20% to 35%, shield 25% to 45% and so on). Chasing then cost nothing (39.5% of runs either way), and battles with 4 were won 7 to 12 points more often than with 2. Enemies get it too, so overall wins fell by about ten points and it would need a balance pass.

### 3. The base is still two thirds empty
- **What happens:** the average battle ends with 18 of 47 open tiles used. I lost the mid-run boss after 24 rounds. My last building went down in round 4, and from then on every round was "which one do I upgrade", with 250 gold in the bank and about 30 empty tiles. (picture 6)
- **Why it bothers me:** the inventory makes every tile worth a fight, and then the battle hands me a field. Placement should be the harder puzzle, not the easier one.
- **Fix:** give empty tiles a use once the hand is empty, like cheap buildings anyone can place, or tiles worth standing on. Shrinking the base alone isn't it: starting at 4x4 and growing to 6x6 filled 48% of tiles instead of 37%, but the bot won 59% of runs and tags of 4 were no more common.

## Scorecard
| Area | 12th | 13th | Why |
|---|---|---|---|
| Choice depth | 3 | **4** | Space, rolls and prices pull against each other, and there's no single best plan any more |
| Compounding and synergy | 3 | 3 | Levels and head starts compound, but collecting a faction loses runs |
| Readability | 4 | 4 | Roll frames and the loss line are excellent; the deck's tag counts can be wrong (bugs 1 and 2) |
| Run shape and pacing | 3 | 3 | Openings vary, but the climax falls flat |
| Challenge and mastery | 3 | 3 | Losses are fair and explained, but the curve runs backwards and there's nothing harder to ask for |
| Replay pull | 3 | **4** | Two new factions, rolls to chase and my own Echo to meet. I'd start another run tonight, though maybe not the twentieth |

## The old complaints, one by one
| Complaint in pass 12 | Now |
|---|---|
| One cheap building with all my gold beats a base | **Much better.** Half the damage from one building in 49% of battles (was 82%), 4.9 buildings placed (was 4.0), 39% of building gold in the top one (was 57%) |
| Same price, wildly different strength | **Mostly fixed.** Bronzes as the main building win 42% to 69% of runs (was 12% to 65%), going by balance pass 4 |
| Act two runs out of decisions | **Half fixed.** Between battles there's plenty to decide now. The battles themselves are the easiest of the run |
| My worry that Beastkin's empty-ground bonus comes free | **Wrong.** Their spawners average 14% of a possible 24%, and only 6% reach the top |

## Closest games I've played
- **Backpack Battles (30 h):** the inventory now stands next to it. There the packed bag is the fight, though, and here most of what I pack late never gets placed.
- **Slay the Spire (305 h, both games):** same pull on the map. Spire's last boss tests the deck. This one doesn't.
- **Super Auto Pets (28 h):** there the third and fourth of a kind is when I lean forward. Here it's when I should have bought something else.

## The one change I'd make first
**Lighter enemies in the first act, and late enemies that level up sooner.** First-act enemies bring three buildings instead of four. From battle 11 instead of 13, the enemy's strongest late spawner arrives a level up. Everything else still starts at level 1, as decided on 2026-12-19.

| | Today (600 runs) | With the change (400 runs) |
|---|---|---|
| First battle won | 52% | 67% |
| Battles 1 to 3 won | 52, 63, 72% | 67, 73, 78% |
| Battle 9 won | 88% | 80% |
| Battles 10 to 12 won | 83, 74, 72% | 72, 62, 58% |
| Last boss won | 72% | 61% |
| Lost runs over by floor 4 | 25% | about 10% |
| Runs won | 49% ±4 | 42% ±5 |

Late battles don't get longer. Runs won lands a little under the 45 to 50% goal, so the last step up needs softening slightly. I tried this only with the bot, and not together with anything else.

Starting every late enemy at level 2 and the boss at level 3 is far too much: the bot won 4 of 100 runs.

**How to test it:** in the next playtest, look for a first battle won about two times in three, the last boss as the hardest fight of the run, and most of the deck on the board when it ends.

The second change I'd make is the stronger bonus at 4.

## Smaller design notes
- **The last Vigil Fire offers a choice that does nothing.** Losing the last boss ends the run however many lives I have, so Rest is worthless there. (picture 10)
- **The promised counter can be the worst roll.** After a loss, Thunderhoof Stables was offered as the answer with a red roll and about 40% less damage. (picture 11)
- **Banner of Many Colours** asks me to change a building's faction or element without showing how many of each I own. (picture 12)
- **"What beat you" names the armor but not that they fly.** Frostwings beat my melee army at the last boss, and the line only said that Heavy armor resists Slashing. (picture 9)
- **Echoes repeat.** I met Ember Widow with the same base in both runs. There were 96 training Echoes on f177611.

## Plain bugs
All three are still in the code of b2c5f99.
1. **The deck's tag counts ignore relics that add to a tag.** Steps: own Veil Mask (+1 Shadow) and three different Shadow buildings, then open the inventory or a market. It says Shadow 3, and the battle counts 4. Cause: `count()` in `godot/ui/core/tag_counts.gd` never looks at relics. (picture 13)
2. **The deck's tag counts count two copies of one building twice when their rolls differ.** Steps: own two Duskpanther Thickets with different rolls beside a Light and an Earth Beastkin building. The inventory says Beastkin 4 and Shadow 2, and the battle counts Beastkin 3 and Shadow 1. Cause: the same function compares rolled ids and not the building's own id. I set this one up with test code. (picture 14)
3. **Battle command buttons are never freed.** Steps: play several battles in one sitting and watch the orphan node count. It was 2,585 after 12 battles and 5,049 after 23, about 220 a battle. Cause: `_cmd_refresh` in `godot/battle_ui/battle_hud.gd` takes the cached buttons (`cards` and `_named`) out of the tree, and nothing frees them when the battle goes. Low priority.

**Last pass's bugs:** the unit model leak, the see-through units, the cut-off names and the wrong counter are all fixed (23 battles in one sitting, no "Too many instances" errors). The hard smoke discs on the end screen were still there on f177611 and have been softened on main since. I haven't seen the new smoke.

## Open questions
Both are still open from last time.
1. Should the last boss be the hardest fight of the run?
2. Should a bonus at 4 be something most good runs reach?

## Pictures
In the project files, in the `critic-pass-13` folder beside this report: 1 the Quartermaster, 2 a six-way reward, 3 making room, 4 the inventory solved, 5 a market with 19 of 20 tiles packed, 6 round 24 with nothing left to place, 7 an elite dead in round 4, 8 a late battle won in round 3, 9 the last boss lost to flyers, 10 the last Vigil Fire, 11 the counter with the worst roll, 12 the event without counts, 13 the relic not counted, 14 copies counted twice, 15 the winning run's end.
