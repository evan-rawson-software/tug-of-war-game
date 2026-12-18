# Eleventh playtest: critic agent report (2026-12-18)

I opened the live GitHub Pages build (commit 3c7e961, loaded with `?v=3c7e961`) at 1280x800 with the owner's game-critic taste, replaced an empty saved run, drafted, scouted the map and played one whole floor-1 battle to the end (a loss in round 14), then saw the battle report and the loss reward. 3D did not start in this browser ("Flat view: 3D couldn't start on this device"), so the new one-screen 3D battlefield and the Blender units were judged from the preview pictures in `assets/units/previews/`, not in play. I also re-read the 2,000-run smart-bot study in `/home/claude/balance1/out` (15,959 battles) and ran two small scripts of my own (`stats.js`, `map.js` in this folder). Nothing in the repo was changed. Live = seen in the browser; sim = from the bot study; inferred = worked out from the code.

Scores use the same 1 to 5 scale as the ten earlier reports (the /10 figure is just double, for the caller).

**Verdict: Would try a few runs** (eleventh time). The run around the battle keeps getting better (elite pick-of-three, a rule relic in the first market, the battle report). But the battle itself is still a rope that doesn't move: in my live fight neither tower changed for six rounds in a row (rounds 7 to 12), then my tower went from 2,258 to 0 in about ten seconds of round 14. That's not a tug of war, it's a wait and then a snap.

## What I played
- Starting draft (keep 4 of 6): Ironhide Stockade, Pikeyard, Rimefiend Gallery, Cinder Crypt, Bone Chill Obelisk, Brimstone Altar. No Gold. I took Rimefiend Gallery, Cinder Crypt, Brimstone Altar and Bone Chill Obelisk: two Fire and two Frost cards, so each spawner has a partner aura.
- Map: boss rule Last Stand. Four floor-1 stops. After that the roads ran almost straight, so in practice the route was picked at floor 1.
- Loadout: 4 buildings in the pool and 6 slots, so nothing to choose.
- Floor 1, Ironbeard Hold (AI, Dwarves; Frost, Storm, Earth, Light; tower 4,000): lost in round 14.

## The battle, round by round (live)
- Rounds 1 to 4: neither tower moved. I had nothing I could afford in round 3.
- Rounds 5 and 6: my tower 4,000 to 3,307 to 2,614 (Dawn Cannon and Frostbreaker, both Siege damage and Heavy armour).
- Rounds 7 to 12: **no change to either tower for six rounds**, through overtime +10% to +60%. My gold piled up to 463 because a 4-card pool gave me nothing new to buy; I placed copies just to spend it.
- Round 13: 2,614 to 2,258. Round 14 (+70%): 2,258 to 0 in about 2.5 seconds at x4.
- Enemy tower: 4,000 / 4,000 from start to finish. My units never got past the middle of the lane.
- Report: Rimefiend Gallery Lv 3 did 15,819 of about 19,000 damage. Three Cinder Crypts did 1,780 together with 0 kills (Slashing vs Heavy). 17,205 of my damage was Piercing; the enemy only had Heavy units. All 21,742 damage I took was Siege. The enemy's Motherlode (3x3 Gold economy) went up in the last round and earned 0.
- Loss reward: pick 1 of 3 Bronze (Ember Range, Nightblade Den, Lightning Rod). None of the three answers Heavy armour.

## What changed since playtest 10 (fix check)
| Tenth-playtest item | Now |
|---|---|
| Elite relic: pick one of three | Done (in code; I didn't reach an elite) |
| First market relic is a rule relic | Done (in code; I didn't reach a market) |
| Ferryman's Coin and Pathfinder's Chalk replaced | Done: Mixed Ranks Pennant and Skyhook Charm |
| Rule relics shown on the base | Done: markers |
| Floor 1 always AI, Echoes marked | Done: my floor 1 was AI |
| Smaller start (centre 3x3, 3 tiles a round) | Done (Evan's pick over battlefield modifiers) |
| Fewer map roads | Done, maybe too far (see problem 4) |
| Overtime shown on the lane during combat | **Not done**: only in the build-phase text |
| Explain "Partner: Inactive" | **Not done** (see Bugs) |
| Hide dev labels | **Not done** (see Bugs) |
| Relics and Echoes in run history | Not checked |

## Main problems (worst first)

### 1. The rope doesn't move, then it snaps
- What happens: overtime gives both sides the same damage boost, so a battle that is even stays even, and one that is slightly uneven ends all at once. Live: six rounds of nothing, then a 2,258 HP tower gone in one round.
- Sim: 91% of battles reach overtime; mean 12.2 rounds, 21% last 15 rounds or more, 9% last 20 or more. In 44% of battles the winner's tower is never touched at all, so the "rope" only ever moved one way.
- Why it bothers me: a tug of war should swing. I want to see my change in round 8 move the line in round 9. Here my round 7 to 12 builds changed nothing I could see, so I couldn't tell whether they helped.
- This criticises a decided thing ("Push the armies", "Earlier and smaller", playtests 8 and 9), flagged.

### 2. One building does the work
- Sim: one building does at least half of all damage in 83% of battles (mean top share 0.71). Fallen Bastion is the top building in 54% of battles. Live: Rimefiend Lv 3 did 83% of my damage; the other five buildings were filler.
- Why: I want several good answers in a draft. When one Bronze card is right half the time and the rest is support, the draft has a best pick.

### 3. The first fight can be lost in the draft, with no way to see it coming
- Live: my four picks were Piercing and Slashing; the floor-1 enemy was all Heavy armour with Siege damage. I had no answer in the pool, the loss reward offered none, and nothing at draft time told me what floor 1 would bring.
- Sim: the early tier is the hardest part of the run before elites (win rate early 76%, mid 85%, late 83%).
- Why: hard is fine when I can see why I died, and the report did show me why. But I couldn't have planned around it, because the scout comes after the draft.

### 4. Early runs are on rails: no loadout choice, few road forks
- Sim: pool size is 6 or less in 100% of battles 1 and 2, 97% of battle 3 and 79% of battle 4, so the 6-slot loadout screen is a non-choice for the first four fights.
- Map (my replica of `makeMap`, 20,000 maps): a path has 1.8 forks on average after the floor-1 pick, and 22% of runs have none at all.
- Why: the first half hour plays the same every time. The draft is the only choice, and after that the run plays itself.
- Both are decided things (loadout stays 6; Evan asked for fewer roads), flagged.

### 5. Big Gold buildings arrive too late with the smaller start
- Live: the 7x7 was fully open only by round 14; the AI built its 3x3 Motherlode in the last round and it earned 0. With 3 tiles a round, a 3x3 needs most of the battle to find room (inferred).
- Why: Gold 3x3s should be the game-breaking pieces. Right now they're the cards you can't play in time.

### 6. Rule relics are uneven (carried over, smaller)
- Sim, win-rate change for owning each relic: Dawn Prism +8.1, Lone Banner +7.7, Mixed Ranks Pennant +6.5, Kinship Rune +6.0, Lattice Compass +3.7, Skyhook Charm +2.2. Two of the five rule relics are weak picks.

## What works
- The battle report is still the best screen: damage by building, damage taken by type, aura credit ("aura added about 1,981 damage"), and the enemy base revealed with its theme pips (2, 4, 6). I knew exactly why I lost.
- The building detail does real maths: "+15% from Brimstone Altar, +15% from Bone Chill Obelisk (+30% damage in all)", the next-level preview with the milestone, and "Placed X. Another costs 94, you have 75."
- The unit previews (Frostbreaker, Fallen Lancer, Cinder Ghoul) read well: clear silhouettes, a faction look, weapons you can tell apart at small size.

## Scorecard
| Area | 10th | 11th | Why |
|---|---|---|---|
| Choice depth | 3 | 3 (6/10) | Elite pick-of-three helps, but no loadout choice for 4 fights, few forks, and one carry per base |
| Compounding and synergy | 4 | 4 (8/10) | Partner pairs and auras stack visibly; 3x3 Golds now come too late to compound |
| Readability | 4 | 4 (8/10) | The report and the detail panel are excellent; partner reason, overtime on the lane and dev labels still open |
| Run shape and pacing | 2 | 2 (4/10) | Six live rounds with no tower change, then a one-round collapse; 21% of battles go 15+ rounds |
| Challenge and mastery | 3 | 3 (6/10) | Losses explain themselves, but a floor-1 loss can be fixed at draft time with no warning |
| Replay pull | 4 | 3 (6/10) | First four fights are the same shape every run (full-pool loadout, straight roads), and Fallen Bastion is the answer half the time |

## Closest games I've played
- **Backpack Battles (30 h):** same "build, then watch it fight" loop. Backpack Battles shows me the opponent's build before each fight is decided, and fights end in under a minute. Here I fight blind and wait through dead rounds.
- **Super Auto Pets (28 h):** same draft-into-autobattle shape. SAP's shop gives me a real choice every turn; here the first four fights use the whole pool, so there's nothing to choose.
- **Rogue Tower (29 h):** same defensive "lane plus placement" feel. Rogue Tower's paths and towers keep changing what is right; here the map has 1.8 forks a run.

## Bugs
No crash or broken rule found. Two wrong-text issues and one thing to check:

1. **Dev labels shown to the player.** Repro: start a run, open any battle stop's scout. It says "Battlefield modifier: none yet (not built)". The loadout header shows "Prototype". The title screen still says every number is a placeholder. Expected: hide all three outside a dev flag. (`src/run-ui.js` scout and loadout views.)
2. **"Partner: Inactive" with a same-element aura touching.** Repro: draft Rimefiend Gallery (Demons, Frost) and Bone Chill Obelisk (Undead, Frost); place them touching; tap Rimefiend. The partner line says Inactive. As coded, the partner gift needs a touching *spawner* of the same element from another faction, so it's correct, but nothing says why, and a same-element aura touching it looks like it should count. Expected: "Needs a touching Frost spawner of another faction." (`src/ui.js`, building detail.)
3. **Console errors or warnings during play.** The browser reported that the page logs errors or warnings during battles (my tool withheld the text). Worth a look in a normal browser console: I couldn't tell whether they come from the 3D fallback or from the game.

## Suggestions, ranked
| # | Change | Effort | Where |
|---|---|---|---|
| 1 | Make overtime move the rope: boost damage to towers only (for example +25% a round), not unit-vs-unit damage, so an even fight starts hitting both towers instead of staying frozen. Alternative: units that are still alive at the end of the round march on and hit the enemy tower for a share of their remaining health. | S | `src/sim.js` `overtimePush` (lines 310 to 312, 435, 473); `src/data.js` CFG |
| 2 | Bring Fallen Bastion in line and lift the dead carries (Frostbreaker's walk speed, Winterguard, Grunt Warrens). Target: no building is top in more than about 20% of battles. Alternative: give each faction one Bronze that carries as well as Bastion. | M | `src/data.js` BUILDINGS unit stats; re-run the harness |
| 3 | Let the player plan for floor 1: show the floor-1 enemies' armour and damage types on the starting draft, or make sure the starting six always cover at least two damage types. Alternative: the loss reward always offers one card that beats the armour that beat you. | S | `src/run.js` start offer and loss reward; `src/run-ui.js` draft |
| 4 | Make early runs branch: guarantee a fork at least every other floor (keep it to two roads per stop). Alternative: keep the straight roads but put two stop types side by side on floors 3 and 7 so the pick still matters. | S | `src/run.js` `makeMap` (`MAP_STRAIGHT`, the two-roads rule) |
| 5 | Skip or shrink the loadout screen while the pool fits (6 or less), or start with loadout 4 and grow it. Alternative: start draft keeps 5, so battle 2 already needs a choice. | S | `src/run-ui.js` loadout; `RUN_CFG.startPicks` |
| 6 | Give 3x3 Golds room: start with the centre 3x3 plus one free 3x3 corner, or let a Gold building unlock its own tiles when placed. Alternative: 4 tiles a round. | S | `src/data.js` CFG `gridStart`, `unlockPerRound`; `src/sim.js` unlock |
| 7 | Readability carryovers: show overtime on the lane during combat, the partner reason (bug 2), gold cost on draft and reward cards, and the 2/4/6 pips on the draft's theme counts (the report already draws them). | S | `src/ui.js`, `src/run-ui.js` |
| 8 | Buff Skyhook Charm and Lattice Compass so every rule relic is a real pick (target within about 3 points of Pennant). Alternative: replace the weaker one. | S | `src/run.js` RELICS, `src/sim.js` rules |
| 9 | Turn the A/B run upgrades from flat +25% into real choices for the top carries (for example "+1 unit per spawn" against "+40% damage, -20% health"). | M | `src/run.js` upgrades |

## The one change I'd make first
Suggestion 1. Test: in the next playtest, count rounds where neither tower changes. Today that's six in a row live. Target: never more than two in a row, and the winner's tower takes some damage in most battles (today 44% of winners take none). Sim check: rounds per battle, share reaching 15+ rounds, and how often the winner's tower stays full.

## Open questions
1. Is the frozen middle meant to be the "watch the armies grind" part of the fantasy, or should every round move the line?
2. Should a player be able to see the floor-1 enemy before the starting draft, or is the blind first fight on purpose?
