# Eighteenth playtest: critic agent report (2026-12-23)

**Verdict: would finish and recommend, just** (it was "would try a few runs" seventeen times). The four commanders did it: they gave me four different games out of the same 48 buildings, and I'd start a run tonight to try the next one. What keeps it at "just" is danger. I won all six solo runs, the hardest tier included, 11 to 0 on my first try. Co-op, played by a critic for the first time, isn't there yet: 2 out of 5.

## How this was judged
- **Live:** six whole solo runs and one whole two-player run, Echoes hidden, 1600x900. I began run 6 and helpers played the rest side by side, logging every decision and why. The scoring is mine, from all seven logs, and "I" below also covers their runs. Purchases, rewards, routes, sales and build orders were chosen by hand; a script placed most buildings and sped through the fighting.
- **The main version moved while I played**, so each run says which one it was on:

| Run | Version (Toronto time) | Difficulty and plan | Result |
|---|---|---|---|
| 1 | 5aa39d6, 4:31 AM | Tier I, built round the tower's element | **Won 10 to 1** |
| 2 | 5aa39d6, 4:31 AM | Tier II, Frost and Shadow round 4 tiles of rubble | **Won 8 to 2** |
| Co-op | 5aa39d6, 4:31 AM | Normal, two players: front line and back line | **Lost 7 to 3**, at the last boss |
| 3 | 6b9c942, 5:09 AM | Normal, Ilvane, took the Proving Ground's dare | **Won 9 to 1** |
| 4 | 6b9c942, 5:09 AM | Normal, Magra, took the dare, screens and first fights with a controller only | **Won 11 to 0** |
| 5 | d8a9b64, 6:42 AM | Normal, Ser Odrane, took the dare | **Won 10 to 1** |
| 6 | 8a676f0 plus my fixes, 9:10 AM | Tier V, Hadrum, 8 tiles of rubble | **Won 11 to 0** |

- **New since pass 17:** cheaper tower levels in every run; from run 3 on the commanders, the Proving Ground and the painted minimap; in runs 5 and 6 the weaker enemies up to the mid-run boss.
- **Test runs:** 400 whole runs by the test player on the newest version with my fixes in, without a commander: 200 as the game is, and the same 200 with the change I propose. Where I give a number from these, I say "the test player".
- **Not judged:** sound, speed and look on a real graphics card or a Steam Deck, a real controller (its buttons were sent by a script, and the right stick couldn't be), two real devices in co-op, and the strength of Magra and Ser Odrane, which was still being tuned.
- **A careful player isn't an average one.** I read every card and sometimes the game's own numbers. The simple test bot won 13% of its tier V runs when that was last measured (before tonight). So "I won everything" says what a strong player will meet, not what everyone will.
- **Slips of mine, not the game's:** gold left idle for a round or two in most runs, run 2's mid-run boss partly lost by playing three rounds in one go, and one co-op fight lost by building auras before units.
- **Not counted as faults, by design decision:** quiet middle rounds, towers that collapse at once, the mostly empty base, losing the last boss ending the run, limited inventory space, reroll prices that reset, no upgrades in rewards or markets, the enemy's elements hidden on the map.

## What works
1. **The commanders are four games, not four bonuses.** With Ser Odrane I read tile counts before stats, and one champion did 84% of a fight's damage. With Hadrum I timed upgrades to every third round, and Lone Banner made his Cradle wake two Titans, the best trick I found all night. With Magra each round asked "what's my one new building?". With Ilvane I took buildings for their bodies and changed their element later. (picture 1)
2. **Ashfall is still the best minute of a run.** Four of the six runs named the last boss as their best moment. In run 5 he had 138 life left, my tower 1,257 and 28 enemies stood at it when one upgrade killed him. In run 6 he died at my own gate. In run 2 the fire took my best building and I went Frost 2, 4, 6 until one against one was 17 against one. (pictures 4, 5)
3. **The Proving Ground earns its place.** All four runs that had it planned their road round it. Three took the dare, and two of them called it their best fight between the bosses. The fourth left it, because no market was left on that road to spend 120 crowns at. That's a reason, not a reflex. (picture 2)
4. **Rubble makes the inventory a real puzzle.** On tier II the bag was full from the third reward to the end, and "sell which one for this one?" was a question worth a minute every time. (picture 3)

## The top three problems
### 1. Once the mid-run boss is down, nobody can beat a good deck
- **What happens:** 30 of 31 fights between the two bosses won, and the one loss was the Hourglass dare. 9 of those 31 were over in three rounds or less. In runs 5 and 6 I noted for each one whether a decision inside the fight mattered: in 4 of 11 none did, and in 2 more only where I put the first buildings.
- **At the top too:** tier V has five rules and only two of them hurt, the rubble and the resting champion. Nothing touched my tower in earnest until floor 14.
- **Why it bothers me:** I love a deck that breaks the game. But then I want the game to try something back. The last boss does exactly that, once a run.
- **Fix:** see "The one change I'd make next".

### 2. Co-op is two solo games on one lane
- **What happens:** my front line kept my partner's cannon alive, so roles do exist. But the offers kept handing each player the other one's pieces with no way to swap them. In the fight we lost, one of us had no front line left while the other sat on 300 gold and couldn't send any.
- **I can't see my partner:** not their base, their hand, their gold or their damage, not even in the report. When one of us stopped playing for a fight, nothing on the other's screen said so.
- **The best co-op thing is hidden:** the shared tower. I played the last boss's eighth round again with the same gold, but pooled it for tower level 5 and its element. That turned the losing round into a win. The game never suggests it.
- **Why it bothers me:** in the co-op games I've sunk hours into, the fun is saving each other.
- **Fix to try first:** let a player send gold to a partner in the build phase. It's one button, and it makes "I'll carry you this round" possible.

### 3. The tower's new prices still don't make it a real choice
- **What happens:** I raised the tower to level 5 in 7 of 64 solo fights. Run 1 was built round it, and in six replays of the same fight the buildings were better five times and the sixth was lost either way. The element pick is lovely when it happens (picture 7), but 200 gold is most of what a normal fight gives you.
- **Half of what it sells is empty:** a level says "+600 max life (no heal)", and nothing in the game heals a tower. It's only a longer bar.
- **When it's great:** at the last boss, who walks into its range. Two levels for 50 gold decided run 6 and helped in run 5.
- **Fix to try:** let the first tower level give the element, and leave the prices alone. Not tested.

## Scorecard
| Area | 17th | 18th | Why |
|---|---|---|---|
| Choice depth | 4 | 4 | 16 to 31 real decisions a run between the fights. No 5: inside the fights I played the same opening again and again |
| Compounding and synergy | 4 | **5** | Who I lead with decides what a good card is from the first shop on, and three runs each had a trick that felt like mine: two Titans a wake, one champion doing 84%, Orcs 6 for 20 crowns |
| Readability | 4 | 4 | The commander screen, the stop pop-ups and "Make room" are clear. No 5: the report hides my tower's damage under "Other", and Last Stand counting the Warlord's own life is only in the numbers |
| Run shape and pacing | 3 | **3** | A high 3. Two peaks now, the dare and the last boss. The stretch between is still 30 wins out of 31 |
| Challenge and mastery | 4 | **3** | Down. Six out of six, and the hardest tier fell 11 to 0 on the first try. There's nothing above it |
| Co-op fit | not played | **2** | One shared tower, one shared lane, and no way to help |
| Replay pull | 4 | 4 | A high 4. Four commanders, each with a climb of their own. No 5: beating the top tier looks like any other win (picture 6) |

## The old complaints, one by one
| Complaint in pass 17 | Now |
|---|---|
| Nothing threatens a good deck unless I ask for it | **Half fixed.** The Proving Ground lets me ask on every map. The other fights still don't threaten |
| The element ring is noise | **Settled:** it stays hidden on the map by choice. It decided nothing in these seven runs |
| An even fight can last forever | **Better.** My longest was 27 rounds, against one Doomflinger. Your pick on longer late rounds is still open |
| Ashfall pays back too little | **Still there.** A level 4 champion paid back 50 gold, because levels from outside the battle don't count. Its levels would cost 210 in battle |
| Rest at the last fire | **Still odd, fourth pass in a row:** it offers a life when only the last boss is left, and lives don't count there (picture 8) |

## Closest games I've played
- **Slay the Spire (305 h, both games):** the commanders are its characters, and that's the best thing I can say about them. Its last climbs still beat people who know every card. Here the top one fell on the first try.
- **Backpack Battles (30 h):** the packing is as good here now.
- **Across the Obelisk (214 h, co-op):** there I heal, shield and set up my friends every turn. That's the bar for co-op.

## The one change I'd make next
**Give elites after the mid-run boss a turning point of their own: Ashfall, when half their tower is gone.** The lane clears, each side's best building burns, its gold comes back, and I have to open a second time. I'd call it **Backdraft** (my name). The last boss keeps the Warlord, so he stays the bigger moment.

Why this one: the second opening after Ashfall was the best minute in four of my six runs, and the fights before it are the ones I won on autopilot.

Tried in a copy, not in the game. The test player on the same 200 runs:

| | Today | With Backdraft |
|---|---|---|
| Runs won | 48.5% | 49.5% |
| Late elites won | 67% | 62% |
| Rounds in a late elite | 12.6 | 15.2 |
| Late elites over in 5 rounds or less | 11% | 6% |
| Late elites of 20 rounds or more | 14% | 22% |

- **It doesn't change who wins.** 4 runs turned into wins and 2 into losses, and 5 points fewer elites won is within chance for 170 fights.
- **It does happen:** the turn came in 121 of 171 late elites. The test player won 87% of those, about 5 rounds later.
- **What it costs:** those fights last 2.6 rounds longer, and more of them get long.
- **By hand:** I took one of the test player's elites. After 21 rounds stuck in the middle, the fire handed me 897 gold and an empty lane, and I won in three rounds. (picture 12) I had to nudge the enemy's tower the last 56 life to the halfway mark, so it's a feel for the moment and not a result.
- **What it won't do:** bring danger. It brings a second real decision into a fight that has none. If you want danger, that's a harder top tier, and a separate question.
- **It hangs on Ashfall.** If Ashfall annoys you at the last boss, the answer here is no.

**How to test it:** play two runs with a late elite in each. After the fire you should stop and think about what to build, and you should not feel robbed. If you're just annoyed, take it out.


## Smaller design notes
- **Ser Odrane's passive argues with his motto.** "Few, but mighty", but a new building arrives at level 2 for 50 gold while raising one to level 3 costs 70, so he plays "fill the base cheaply".
- **Ilvane's passive runs dry by the middle.** Two changes gave me Earth 6, and "New element" was useless at the last two markets.
- **"Strongest" on Odrane's Dais isn't explained.** It means gold cost times level.
- **The Hourglass pays crowns when no market is left** on many roads.
- **A controller works, but costs presses:** 4 to 9 to place a building with a full hand. The two level 4 paths are called A and B, like its buttons. Selecting a building you can't afford to upgrade puts the focus straight on Sell.
- **At Steam Deck size** the hint line in battle is hard to read over the grass.
- **In co-op with two players the host wins every vote you disagree on**, and there is no speed button, so a run has up to 30 minutes of watching.

## Plain bugs, all fixed
All are on main, each with a check in the tests, and none touches a number of the balance. All 49 tests pass.

**Controller**
1. **The D-pad went dead after closing any menu** on seven screens, and on the map only leaving the run brought it back.
2. **The focus slipped behind an open menu,** where A could have thrown a reward away unseen. (picture 10)
3. **Turncoat's Oath and Ilvane's "New element" always changed the first building,** not the one you picked.
4. **The B badge stood on Skip and Leave,** but B opened the pause menu.
5. **Holding the D-pad didn't repeat,** and one pull of the trigger jumped several speeds.
6. **Menu didn't close the battle report.**
7. **Battles opened with keyboard letters on the buttons.**
8. **The focus was lost at the upgrade to level 3.**
9. **Two buttons wore the Y badge** in shops.
10. **After placing, the next building started on top of the last one.**
11. **The larger text for small windows never switched on,** so the Steam Deck didn't get it.

**Co-op**

12. **Two votes at almost the same moment left one player stuck** on "Waiting for the team" for good.
13. **The waiting screen stayed on top of the battle.** (picture 9)
14. **The guest began each battle holding the host's building** and couldn't place it.
15. **When a player left, their base stopped building** while the enemy still brought two. It's now built by the enemy's own brain.
16. **The rest site's heading ran under the team strip.**

**Everywhere**

17. **Buying a tower level made the Burning Hourglass burn faster.** It cost run 5 its only loss: the enemy had 417 life left.
18. **The Titan's Cradle never had to rest on tiers IV and V,** though it did the most damage. It helped me win run 6, so that 11 to 0 is a little flattered. (picture 11)
19. **An elite could advertise a relic I already owned.**
20. **An elite's pop-up didn't say its relic can be won.** It now says "Prize".
21. **On the map, a stop's pop-up covered the roads leading to it.**

## Question
Should I put Ashfall into elite fights after the mid-run boss too, when half their tower is gone?

## Pictures
In the project files, in the `critic-pass-18` folder beside this report: 1 choosing a commander, 2 the Proving Ground marked on the map, 3 making room round the rubble, 4 Ashfall leaves half a base, 5 the Warlord falls at my own gate, 6 the hardest tier 11 to 0, 7 picking the tower's element, 8 the last rest site offers a life, 9 a co-op bug: the wait screen over a battle, 10 a controller bug: the focus behind the menu, 11 the Cradle that never rested, 12 a turning point in an elite fight (test copy).
