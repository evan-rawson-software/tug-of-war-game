# Fourteenth playtest: critic agent report (2026-12-22)

**Verdict: would try a few runs** (fourteenth time). The shops and combos are the best they have been, and I'd play again tonight. What holds it back is difficulty: a run falls apart in three battles or is a walk to the end, and the last boss tests nothing.

## How this was judged
- **Live:** three whole runs of the Godot version on main at 93e3b53 (2026-12-22), 1600x900. A run with no plan, out on floor 4 with 0 wins and 3 losses. A Shadow run, won 10 to 0. An Earth run, won 10 to 0. I chose every purchase, reward, route and sale myself, and wrote the build order for each battle. A script of mine then placed and upgraded in that order and sped through the fighting.
- **Test runs:** 300 whole runs by the ordinary smart bot, plus 145 to 200 for each question below (50 for one of them, marked), always on the same seeds as the runs they are compared with.
- **Not judged:** sound, speed and look on a real graphics card, co-op and controller.
- **Slips:** in the Shadow run my script pressed the wrong ware once and I left a market without the extra room I had chosen. Nothing was paid for it.
- **Not counted as faults, by design decision:** quiet middle rounds, towers that collapse at once, the mostly empty base, one placement for each copy, limited inventory space and reroll prices that reset.

## What works
1. **Combos are a plan now.** I had four Shadow buildings after one win. Two runs later I sold two buildings and spent 135 of my 150 crowns to land on exactly four Earth, then found the relic and the space for six. That is the feeling I play for. (pictures 5, 10, 11)
2. **Collecting a faction is no longer a trap.** Leaning towards one wins the bot 43% of runs against 44% ignoring them (145 runs, so no real difference). In the second half of a run (floor 5 on), battles with a bonus at 4 are won 79 to 80% of the time, against 70 to 82% with 2.
3. **The start is fairer.** The bot wins its first battle 67% of the time (was 52%), and 4% of its lost runs are over by floor 4 (was 25%).
4. **One great comeback.** An Echo had my tower down to 660 of 4,000. My fourth Shadow building went down in round 9 and its tower fell that round. Best battle I've had in this game.
5. **Fighting my own last deck** and beating it with the next one is a lovely idea.

## The top three problems
### 1. The Echo stops are far harder than the game was tuned for
- **What happens:** the balance runs never meet an Echo. In the real game nearly every normal battle after the first is one: in 150 test runs with Echoes, every one of them from floor 2 on. On the same 150 seeds the bot wins **45%** of runs without Echoes and **25%** with them.
- **Where:** a normal Echo stop on floor 15 is won 44% of the time, and 47% of those stops are lost by round 5. Elites are won 68% and the last boss 62%. So the skull on the map is the safer road, and it pays a relic.
- **Why:** an Echo brings level 3 buildings to round 1, like you do. The built-in enemies start at level 1. Matching picks Echoes from 15 to 30% weaker to 15 to 30% stronger than you.
- **Why it bothers me:** hard is fine when I can see it coming. Here the plain stop is the dangerous one. When Echoes came in, taking one was meant to be the player's choice, but every normal stop after the first is one, so the only ways round are an elite, a market or a rest.
- **Fix:** see "The one change I'd make first".

### 2. Once the deck clicks, the end is a formality
- **What happens:** in both winning runs the last boss died in round 6 without touching my tower. Elites fell in rounds 3, 4, 5 and 6. When the bot beats the boss (without Echoes), its tower is untouched 52% of the time (was 38%), and it beats the boss 63% of the time (was 72%).
- **Why:** two head starts on one good Bronze. A single-unit building at level 3 has 3 times the health and 3 times the damage of level 1, and it stands there from round 1. Two of my runs had that by floor 4 and floor 12. The boss's base is mostly level 1 and 2.
- **It may be close to an always-right choice:** a bot that puts every head start on one spawner won 40% of runs with Echoes, against 30% for the ordinary one. That is only 50 seeds (8 won only by stacking, 3 only without), so it's a hint and not a finding.
- **Why it bothers me:** I beat Path of Exile's endgame bosses because they made me prove the build. I've now beaten this last boss three times in four tries and been scared once.
- **Fix to try, not tested:** let the boss's opening buildings arrive one level higher, after problem 1 is settled. Pass 13 showed that everything at level 2 with the boss at 3 is far too much.

### 3. The bonuses come on late, and the cards don't say you're close
- **What happens:** I fought 15 battles with at least four of a tag in the deck. Five times the bonus at 4 never came on or came on in the last round. Six Earth switched on once, in the last round of a won fight. The bot has a bonus at 4 in 3% of battles, and 12% of its runs ever see one.
- **What I couldn't see:** the reward that completed my Shadow 4 looked like any other card with a red roll. Nothing on it said I owned three. The inventory's own count leaves out the building I'm placing, even when it already lies in the grid. (pictures 4, 6)
- **Why it bothers me:** the combo is the best part of the game now, and it hides.
- **Fix:** on reward and market cards, show what the building brings its faction and element to, like "Shadow 3 → 4". Count the building being placed.

## Scorecard
| Area | 13th | 14th | Why |
|---|---|---|---|
| Choice depth | 4 | 4 | Selling two buildings to reach four Earth was the best decision yet; where head starts go is too easy an answer |
| Compounding and synergy | 3 | **4** | Four of a tag is worth chasing, and early picks shaped both winning runs. Six comes too late to matter |
| Readability | 4 | **3** | Head starts hid their real strength (bug 1, fixed after I played). I missed it last time, so 4 was too kind |
| Run shape and pacing | 3 | 3 | Fairer start and good markets, but the climax still falls flat |
| Challenge and mastery | 3 | 3 | 0 to 3 or 10 to 0, little in between, and plain stops harder than elites |
| Replay pull | 4 | 4 | Two runs with two different combos made me want a third |

## The old complaints, one by one
| Complaint in pass 13 | Now |
|---|---|
| The run is hardest at the start | **Fixed at the start.** First battle won 67% (was 52%) |
| It is easiest at the end | **Not fixed.** Against built-in enemies the ninth battle is still won 85%; with Echoes it turns into the opposite problem |
| Collecting a faction loses runs | **Fixed.** No measurable cost now (was 5 to 15 points) |
| The base is two thirds empty | Decided: it stays. It bothered me less, because the inventory is the puzzle |

## Stalled early battles
- **How often:** in 38% of the bot's first battles neither tower is hurt for 6 rounds or more in a row, and in 15% for 10 or more. My own first and second battles had such stretches.
- **Three enemy buildings didn't make it worse.** With four buildings, on the same 200 seeds, it was 44% and 20%.
- This was left alone on purpose before, so it isn't scored.

## Closest games I've played
- **Backpack Battles (30 h):** the packing is now as good, and the tags give it a reason. There the packed bag fights at once; here half of it is still in my hand when I win.
- **Slay the Spire (305 h, both games):** elites are the risk you choose for a relic. Here they are the rest stop between Echoes.
- **Super Auto Pets (28 h):** also fights other players' old teams, and matches them so that you win about half. That is the bit to copy.

## The one change I'd make first
**Only pick Echoes that are at most 80% as strong as the player.** Tried with the bot on the same 150 seeds, not in the game:

| | No Echoes (how it was tuned) | The game today | Echoes up to 80% | Echoes on about a third of the stops |
|---|---|---|---|---|
| Runs won | 45% | **25%** | **46%** | 42% |
| Normal stops from floor 12 won | 89% | 53% | 78% | 75% |
| Echo stops, floors 5 to 11 | none | all | 81% | 33% |

Give or take 8 points each. The step from 25 to 46% is far outside that: 42 seeds were won only with the change and 11 only without it. The strengths come from our own training Echoes, so real players' Echoes may play better than these.

**Does the cap leave enough Echoes?** Yes, on every floor where they can appear. Share of normal battle stops that were an Echo with the cap, by floor: 56% on floor 2, 83% on 4 and 5, 85% on 9, 76% on 10, 79% on 11, 75% on 12, 70% on 14 and 63% on 15. Today it is all of them. Floor 1 never has one. This is with only our own training Echoes to pick from; real players' Echoes add to them.

**How to test it:** in the next playtest, elites should be lost more often than Echo stops, and more runs should end with one or two lives lost instead of none or three.

## Smaller design notes
- **"What beat you" still sends me the wrong way.** I lost to flyers that none of my units could hit, and the line said that Heavy armor resists Slashing. (picture 2)
- **The promised counter was the worst card again.** Both of my loss rewards offered it with a red roll, the first with 40% less damage. (picture 1)
- **Relic offers ignore the deck.** Late in the Shadow run an elite offered Light, Storm and Orcs. I took one that did nothing.
- **Surveyor's Stakes opens six more tiles** in a base that is mostly empty. I was offered it four times and never wanted it.
- **The same old run comes back too often.** In the Earth run 4 of 10 battles were against my own Shadow deck.

## Plain bugs
1. **Fixed: a building with a head start showed its level 1 health and damage.** Steps: own a building with a head start and look at it in the inventory, on an upgrade card or in your hand in battle. A Duskpanther that starts at level 3 read 243 health and 29.4 damage, and really has 729 and 88.2. Auras in the inventory had the same fault. Cause: the card used the building's level for its picture and not for its numbers. (pictures 7 and 8)

**On main after 93e3b53:** b30277b, the fix above with tests, then the commit that adds this report. Every test passes. The online co-op test failed once while the computer was overloaded, with packets that couldn't be sent, and passed both times on its own.

**Last pass's bugs** stayed fixed: relics count in the inventory, and only 3 stray nodes were left after 23 battles in one sitting (was over 5,000).

## Questions, most important first
1. Should Echoes be at most 80% as strong as you?
2. Should the last boss start one level higher?
3. Should cards show what they bring a faction or element to, like "Shadow 3 → 4"?

## Pictures
In the project files, in the `critic-pass-14` folder beside this report: 1 the counter with the worst roll, 2 lost to flyers, 3 the Shadow run's map, 4 the reward that made Shadow 4, 5 the first market, 6 the inventory packed, 7 a level 3 building with level 1 numbers, 8 the same after the fix, 9 the Echo stops on the way to the boss, 10 a market solved for four Earth, 11 six Earth, 12 the Shadow run won, 13 the last boss in round 6.
