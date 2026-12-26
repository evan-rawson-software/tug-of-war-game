# Co-op Echoes: planned, not built

**Nothing here is in the game.** Written 2026-12-26, for whoever builds it later. Solo Echoes are built and hidden; read `godot/steam/README.md`
first, since this builds on them.

## What Evan decided
- "A coop party should only see echoes of coop parties of the same size." (2026-12-26)
- Before the fight you see whose Echo it is: "i want the player to see their steam name and which commander they are before the fight"
  (2026-12-26, said of Echoes in general). For co-op he asked "what name/commander does it display prior to the fight. If the answer is all of them,
  can you show me what that would look like?". He was shown the pictures below, with all of them, and has not commented on the layout.
- When to build it: "Not yet, but document it" (2026-12-26). He was advised to wait until solo Echoes have been tried on real Steam.

Everything else on this page is Claude's proposal, not his decision.

## How it would look
Real screens with made-up players. Checked at 1920x1080 and at the Steam Deck's 1280x800, with a long name and a player without a commander.

| | |
|---|---|
| ![Two players on the map](coop-echoes/1-map-two-players.jpg) | ![Four players on the map](coop-echoes/2-map-four-players.jpg) |
| On the map, two players: face, Steam name, commander | Four players, two to a row |
| ![Four players as the battle opens](coop-echoes/3-battle-opens-four-players.jpg) | ![Four players during the fight](coop-echoes/4-fight-four-players.jpg) |
| While building: names under the enemy tower's bar | In a fight: faces only, the names on hover |
| ![Three players, one played by the AI](coop-echoes/5-map-three-players-one-ai.jpg) | |
| A base the AI played says "AI", greyed out | |

- The party's factions are icons without words, since a team can bring all eight.
- "4 enemy bases, units stronger" goes away for an Echo: the faces say how many, and see the tower below.
- A player without a commander gets a plain banner and no second line.
- Tried and dropped: four faces in one row with the names under them. It cut names shorter and made the pop-up wider.

**The mock-up is on the branch `coop-echo-look`** (7c0bdbf, off 23ce3b6). It is looks only: don't merge it as it is.
- `godot/ui/core/stop_card.gd`: `_party`, `face_of`, `seat_name`. Reads `node.echo.team`: `[{name, commander, away}]`. Its Report button does nothing yet.
- `godot/battle_ui/battle_hud.gd`: `_foe_team_refresh`. Reads a made-up `st.echo_team`.
- `godot/ui/tools/coop_echo_shots.gd` takes the pictures: `--map` or `--battle`, `--n 4`, `--fight`, `--deck`.
- The screen for co-op bases was being changed the same day (every base behind the tower). Check that the list of names still fits there.

## How it would work
**Same size only.** One leaderboard per size, beside the rules version and the floor: `echo-v<rules>-p<players>-floor<NN>`. A party of three
never reads the boards of two or four. Steam allows 10,000 boards a game, and every new rules version makes new ones.

**Recording.** `godot/run/journal.gd` covers solo runs only, and a co-op run shares nothing today. The host would keep one journal for the team:
- the run's seed, the number of players and each one's commander;
- between battles, every accepted call of `Coop.act`, in order, with the player's number, and every `setAway` and `startWithout`;
- each battle's orders. The host already has them in order in `battle.log` (`godot/net/coop_session.gd`), aims in a fight included, and a player
  who comes back is caught up from them, so a battle is known to play again from that list.

The journal goes into the host's saved run (`godot/net/coop_saves.gd`), or a resumed run could share no Echoes.

**Cheating checks.** As in solo: the file is only the seed and the choices, and `echo_proof.gd` plays the run again to make the Echo. It would
drive `coop.gd` in place of `run.gd` and keep a snapshot of every player's base each round (`Sim.logAct` and the record keep side 0 only). A
team dare or a twist shares nothing, as in solo. Strength is the team's, for example the sum of each player's.

**In battle.** `st.echo` feeds side 1 only. It needs one base for each enemy side (1, 3, 5, 7), with `aiBuild` off for all of them.
- Tower: the health that team had, 4,000 for each player plus what they added. AI enemies in co-op have a 4,000 tower whatever the team's size.
- Strength: without `COOP_CFG.foeStats`, the extra health and damage that AI enemies get against a team.
- Both need test runs. Solo Echoes cut the test player's wins from 45% to 25%, and Evan kept them that strong.

**Whose Steam entry, and names.** The host's entry carries the file. Names never come from a file, and neither can Steam IDs, or a host could put a
stranger on their team. So each teammate's own game adds an entry of its own to the same board, with the same run seed and stop. The reader takes
the IDs the file claims, asks Steam for those players' entries (`DownloadLeaderboardEntriesForUsers`: at most 100 players a call, one call at a
time; it is in our GodotSteam) and shows a name only where that player's entry agrees. Otherwise it says "Another player".
- The cost: an entry is replaced by that player's next Echo on the same board, so a teammate's name can drop off an older one.
- Rooms on a local network have no Steam IDs that can be trusted, so they share no Echoes.
- The host picks and proves the Echo and sends it to the others with the run, as with every other part of a co-op run.
- Report should hide the whole party on the device of whoever presses it, and tell the host to take that Echo off the map.

**When few or none exist.** The steps solo uses: same floor and close in strength, same floor and a wider gap, then one floor either side. Then the
host's own past co-op runs of that size, then the AI enemy. Never another size. Training Echoes for teams (`make_echoes.gd` makes solo ones) are optional.

**Bases the AI played.** A battle with an AI stand-in still counts. That seat says "AI", because the player didn't build that base. Someone who
left after the battle keeps their name on it. The AI needs no steps of its own: between
battles its choices come from the run's state (`ally_ai.gd`), and in battle every copy works out the same buildings when a round starts
(`_stand_in` in `battle_controller.gd`). The round's order in `battle.log` says who is away.

## The order to build it
1. **Record and replay a whole co-op run:** the biggest part. Done when bot runs of 2, 3 and 4 players all prove, with a resumed run and an AI stand-in among them.
2. **A whole team of Echoes as the enemy in battle:** medium.
3. **Steam: boards for each size, teammates' entries, names, Report:** medium.
4. **The screens:** small, from the mock-up branch.
5. **Win rates against team Echoes, hacked files, all the tests:** medium.

## Checking takes longer than in solo
Seconds of work to play the fights again up to the third and fourth stop (floors 2 and 3 in the code), where Echoes can appear as things stand. Bot runs on
one core of a cloud computer, 2026-12-26, at 23ce3b6. **Few runs, so take them as a rough size.** Only the fights were timed.

| Party | Runs | Seconds |
|---|---|---|
| Solo (measured 2026-12-24, whole proof) | 175 Echoes | 1 to 1.5, at most 6 |
| Two | 4 | 4 to 18 |
| Three | 2 | 8 to 14 |
| Four | 1 | 15 to 22 |

A whole run of four took 60 seconds, which is also where `echo_proof.gd` gives up (`MAX_WORK`). At 4 ms a frame, 60 frames a second, 15 to 22
seconds of work is 60 to 90 seconds of play, and proving rests while a round is fought. So an Echo may not be ready in time. Ideas: start as the run starts,
share the work between the players' computers, or prove on another thread. If none is ready, the stop keeps its AI enemy.

## Risks
- **Not ready in time**, as above.
- **Few Echoes.** Co-op runs are rarer than solo ones, split over three sizes, and today every battle after the mid-run boss has a twist, which shares nothing.
- **Any change of rules empties the boards**, as in solo.
- **Host and guests must agree** on the Echo they fight. It has to be part of what `bstart` sends.

## What needs real Steam
- Names of strangers, and teammates' entries confirming each other. This takes several real accounts.
- How fast boards and files come.
- Whether Windows and the Steam Deck replay a run exactly as Linux does. If not, honest Echoes are refused.
- Four computers in one fight against an Echo.

## Questions for Evan when it is built
One at a time, the first one first:
1. The enemy team's tower: the health they really had, or 4,000 like the AI's?
2. A base the AI played: "AI", or the player's name greyed out?
