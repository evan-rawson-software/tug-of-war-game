# Steam layer

Three scripts. Everything in the game reaches Steam through the first one; co-op and its invites (`godot/net/`, `godot/ui/main.gd`) get
GodotSteam itself from its `api()` (below, "Co-op through Steam"):

- `steam_service.gd`, the autoload `SteamService`: start-up, player name and ID, overlay, achievements and stats,
  rich presence, cloud save, leaderboards and shared files.
- `echo_proof.gd`: plays another player's run again from its shared file and makes the Echo from that (below).
- `echo_store.gd`: Echoes: recording, the local pool, matching, Report,
  and sharing Echoes through Steam leaderboards. Hidden for now: `ON` in it is `false`, so the game finds, keeps and
  shares none (Evan, 2026-12-22). What follows says how they work while they are on.

## Offline and online

`SteamService` is **online** when the GodotSteam GDExtension is installed in `addons/godotsteam/`, the game is not
the web build, Steam was not turned off (`--no-steam` after `--`, or `TOW_NO_STEAM=1`) and the Steam client is
running and logged in. It then calls `steamInitEx(APP_ID)` and runs Steam's callbacks every frame (also while paused).

Anything else is **offline** (`offline_reason` says why), and every call still succeeds quietly:

| Feature | Online | Offline |
|---|---|---|
| Player | Steam name and 64-bit ID | OS user name, ID 0 |
| Overlay | `open_overlay("Friends")` etc. | reports not available |
| Achievements, stats | Steam (names must exist on the Steamworks site; it is offered what it lacks at every start) | `user://steam_offline/progress.json`, and the game's own list (`docs/achievements.md`) |
| Rich presence | Steam | remembered in `presence` only |
| Cloud save (`run`, `settings`, `progress`, `achievements`) | Steam Cloud, plus a local copy | `user://save/run_save.json`, `settings.json`, `progress.json`, `achievements.json` |
| Leaderboards, shared files | Steam | a local store in `user://steam_offline/` (only the player's own entries) |
| Echoes | boards of nearby floors, then the local pool | own past Echoes (`user://echoes/own.json`) and the training Echoes |

Leaderboard and file calls are coroutines (`await SteamService.find_leaderboard(...)`). Steam's answers carry no
request id, so the service sends one such request at a time, each with a 20 second timeout.

Saved co-op runs aren't cloud files: they lie only on the host's computer, in `user://save/coop/` (`godot/net/coop_saves.gd`).

## Echoes through Steam

No server of our own. Per rules version and floor there is one leaderboard, made by the game the first time it is
needed: `echo-v<rules>-floor<NN>`, for example `echo-v2-uvnpj0-floor03`. The rules version is
`SIM_VERSION` in `echo_store.gd` (raise it when a rule in `godot/sim/` or `godot/run/` changes) and a fingerprint of the numbers in
`godot/data/game_data.json`, the run's included, so the game never mixes Echoes of different rules (`GD.fingerprint`). Changed names and
texts don't count, nor do the numbers of co-op and of Endless runs, which make and meet no Echoes.

- Upload (`EchoStore.upload(rec)`): the run's journal up to that battle (`rec.file`, `godot/run/journal.gd`; about 1 KB) is gzipped JSON, written to Remote
  Storage as `echo_floor<NN>.json.gz`, shared, and attached to the player's entry. The entry's score is the Echo's
  strength (a placeholder formula); its detail ints are format, floor, strength, won, rounds, day, file
  size, run seed, map node and training flag (`DETAIL_*` in `echo_store.gd`). One entry per player per board: the
  newer Echo replaces the older one. At most 10 uploads per 10 minutes; the rest wait in a queue saved in
  `user://echoes/upload_queue.json` until `flush_queue()` finds a free slot.
- Download (`EchoStore.scout(info, floors)`): while you play, the game gets an Echo ready for each of the next two floors. For each
  matching step (same floor with a narrow and then a wider strength gap, then one floor either side) it reads the entries around the
  player's own and the board's top 100, drops the player's own, ones from this run or already met, reported players, files refused before
  and dates in the future, takes the newest few and picks one at random. Its file goes through the proof below, 4 ms a frame and never
  while a round is fought. At most 4 files are tried for a floor.
- On the map (`EchoStore.find_echo(info)`) a stop takes one that is ready, else one from the local pool, else the enemy AI. The map
  never waits for Steam or for a proof.
- `EchoStore.foe_setup(echo, seed)` gives the enemy and opts for `Sim.newBattle` that make the Echo the foe.

Echoes are for solo runs, and not Endless ones. Echoes of co-op parties are planned and not built: `docs/coop-echoes.md`.

## Keeping hacked Echoes out

We can't stop a player changing their own copy of the game, and Steam lets every copy write to a board (a "trusted" board only takes
scores from a server of ours). So a file from Steam is believed in nothing. It holds `{v, seed, tier, leader, steps}`: a run's seed,
difficulty and commander, and what the player chose, step by step, with every action of every battle. `echo_proof.gd`:

1. **Reads it strictly** (`clean`): known fields, steps and actions only, each value of its own kind and range, at most 400 steps, 1,500
   actions a battle, 64 KB packed and 256 KB unpacked. Anything else refuses the file before a step is played.
2. **Plays the run again** by the game's own rules: map, shop, purchases, rewards, events and battles. The first thing that isn't
   possible ends it, and so does a minute of work.
3. **Makes the Echo from that run**: deck, rolls, relics, tower, commander, each round's base and its strength. The board's strength,
   floor, seed and stop must be the same.

**Whose it is** (Evan, 2026-12-26: "i want the player to see their steam name and which commander they are before the fight"). The name never
comes from the file: `SteamService.name_of()` asks Steam for the name of the player whose board entry it is, by their Steam ID
(`getFriendPersonaName`, and `requestUserInformation` for someone Steam doesn't know here yet). It is asked for as the proof starts, so it is
there long before the Echo is met; one that comes later takes its place on the open screen (`player_named`). Until then, offline or for a
blank name it says "Another player" (`NOBODY`). A saved run keeps the last name it had. The name goes through Steam's own text filter, as
each player has set it, and then `EchoStore.clean_name()`: one line, 32 letters, no invisible or direction-turning characters, no piles of
accents. Every screen shows it as plain text, cut with dots where it is too long. The commander comes out of the proven run
(`rules.commander`). Training Echoes keep our made-up names (`NAMES`) and have no commander.

**Echoes met on the way.** The run can have met another Echo, which isn't in the file. Only whether that battle was won is believed, and
only on a stop where an Echo can stand. A cheater gains no more than by fighting the usual enemy there again and again until it is won,
which nobody could see either. The shared battle itself must be against the enemy AI or a training Echo: one fought against another
player's Echo is kept on the device but not shared. That is the cost: fewer Echoes to go round.

**When nothing is shared:** Endless runs, runs begun while Echoes were off or under other rules, battles left early or fought under a twist or a dare.

**Measured** (2026-12-24, one core of a cloud computer): every Echo of 60 whole
bot runs (175; each commander and none, on every difficulty, twice) was proved and came out the same. On the floors where Echoes are met it takes
1 to 1.5 seconds of work, 6 at most; at 4 ms a frame that is about 5 seconds of play, 25 at most.

**What still gets through:** what a very lucky or tireless player could have done. A run played by a bot, a seed picked out of many for its
luck, a battle fought again and again until it goes well, someone else's file under one's own name, and a base built badly on
purpose. As a measure: with the best roll there is on
every building, which no seed is likely to give, the test bot still beat 36 such bases in 42% of 216 battles (86% against the same bases as they
were), but 7 of the 36 in none of its 6 tries. Rolls count in the strength, two points a building, so such a base is only offered to strong decks. Results could differ between
kinds of computer if their arithmetic does (Windows is untested); then an honest Echo would be refused and the stop keeps its enemy.

**Report** (on the map's pop-up and under the battle report, only for other players' Echoes; it asks once more) keeps the
player's Steam ID in `user://echoes/hidden.json`: their Echoes are never downloaded again on this device. Nothing is sent. Valve has no
call for a game to report a leaderboard entry. We can take an entry away ourselves in the Steamworks admin pages, or with the web call
`DeleteLeaderboardScore`, which needs our publisher key on a secure server
([leaderboards](https://partner.steamgames.com/doc/features/leaderboards),
[web calls](https://partner.steamgames.com/doc/webapi/ISteamLeaderboards)). Game bans and `ReportPlayerCheating` are for servers too, and
bans only do something in multiplayer sessions ([Valve](https://partner.steamgames.com/doc/features/anticheat/vac_integration)).

Tests: `godot/tests/echo_proof_test.gd` (honest runs, one hacked file per way of cheating, random changes, boards),
`godot/ui/tests/echo_report_test.gd` (the button), `godot/ui/tests/echo_player_test.gd` (name and commander, with a stand-in for Steam), and
`ui_run_test.gd -- --instant --real --runs 1 --echoes`, whose Echoes come from the real screens.

Training Echoes: `godot --headless --path . -s godot/bots/make_echoes.gd` plays runs with bots and writes
`godot/data/training_echoes.json`. Run it after any change to a rule or a number; `cards_test.gd` fails when the file is
out of date.

## Switching from the test app (480) to the real app ID

Until the Steamworks sign-up the game uses Valve's public test app 480 (Spacewar). Its achievements, stats and cloud
belong to Spacewar, so expect them to be refused or shared with every other developer testing on 480.

1. In `steam_service.gd` set `APP_ID` to the real app ID, and `RESTART_THROUGH_STEAM` to `true`.
2. Put the same number in `steam_appid.txt` at the project root. It is only for running from the editor. Both export
   presets include it now (`include_filter` in `export_presets.cfg`); take it out of them for the builds that ship.

## What to set up on the Steamworks site

- Leaderboards: nothing. The game makes each Echo board itself (`findOrCreateLeaderboard`, high to low, plain
  numbers). Boards for a daily run or other scores work the same way.
- Steam Cloud: turn it on and give a byte and file quota that covers the four save files plus one Echo file per floor
  (each a few KB; 20 files and 1 MB per user is plenty). Shared Echo files count against this quota.
- Achievements: enter the table in `docs/achievements.md` and publish. The game asks for them by the same API names already.
- Stats: none yet. Define them on the site, then list their API names in `STATS` in `steam_service.gd`.
- Rich presence: upload a localization file with the status tokens the game uses, for example
  `"#Status_Battle" "In battle, round %round%"`, `"#Status_Map" "Choosing a path"`, `"#Status_Menu" "In the menus"`.
  The game calls `SteamService.show_status("Battle", {"round": 3})` (the battle screen, each build and combat phase), "Map" and "Menu" (the run screens).
- Depots for Windows and Linux (Steam Deck runs the Linux build) with the GodotSteam library and Valve's
  `steam_api64.dll` / `libsteam_api.so` next to the GDExtension, as the GodotSteam release ships them.

## Installing GodotSteam

Installed: GodotSteam GDExtension 4.23.2 (works with Godot 4.4 and later), copied from the owner's marrow-and-ember
repository (`addons/godotsteam`, Evan, 2026-12-19: "grab it from one of my other repos"), with only the Windows and
Linux 64-bit libraries kept (macOS, Android and 32-bit builds are left out, since launch is Windows, Linux and Steam
Deck). GodotSteam is MIT licensed (`addons/godotsteam/license.md`); `steam_api64.dll` and `libsteam_api.so` are Valve's
Steamworks redistributables under the Steamworks SDK licence. To update it, replace the folder with a newer
GDExtension build from GodotSteam's releases (now on Codeberg).

## Tests

`godot --headless --path . -s godot/tests/steam_offline_test.gd` checks the offline mode: saves, achievements,
stats, presence, the local leaderboards and shared files, an Echo recorded from a scripted battle that is saved,
loaded, packed, checked and replayed as the foe, matching and the upload limit. `godot/tests/echoes_test.gd` has the
changed Echoes that are refused and, with `-- replay 0 4` (part 0 of 4), the training Echoes played again.
`godot/tests/steam_probe.gd` prints whether GodotSteam loaded and whether the game is online. Online behaviour can only
be checked with the Steam client running.

## Co-op through Steam

`godot/net/steam_transport.gd` is the co-op room's Steam transport (the other is `enet_transport.gd`, Direct IP, shown to players as "Local network"). It
reaches Steam only through `SteamService.api()`, and `SteamService.launch_lobby()` reads `+connect_lobby <id>`.

- Host: `createLobby` (friends-only, or public), then lobby data `tow` = 1, `tow_code` = the 4-letter room code,
  `tow_v` = the version of the messages, rules and numbers (`net_room.gd version()`), `tow_open` = 1, and rich presence `connect` = `+connect_lobby <id>` so friends see
  Join game. When the run starts the lobby stops being joinable and `tow_open` becomes 0. It can be joined again while a
  player is missing (the host lets in only them, `door`) and once someone presses Play again (`unlock`).
- **No overlay.** A copy started outside Steam (from a zip) has none: Shift+Tab does nothing, and neither did the overlay's
  invite dialog (Evan's playtest, 2026-12-24). So co-op never calls it.
- Invite friends lists the friends who have the game open (`getFriendGamePlayed`, `godot/net/steam_friends.gd`) and calls
  `inviteUserToLobby`. The friend's game gets `lobby_invite` and shows a notice with Join (main.gd `_show_invite`); in a
  solo battle it waits for the end. Friends without the game open aren't listed: under app 480 Steam would start
  Spacewar for them. With the real app ID, list every friend who is online.
- The co-op screen has a Join button for every room a friend is in (`getFriendGamePlayed`, `requestLobbyData`).
- Join by code: `addRequestLobbyListStringFilter("tow_code", code)` (and `tow` = 1, worldwide), `requestLobbyList`,
  then `joinLobby` on the first match. Steam's search leaves out friends-only lobbies, so when it finds nothing the
  code is looked for in the lobbies friends are in. A friends-only room therefore takes the host's Steam friends and
  whoever the host invites; anyone can join a public one by its code.
- An invite accepted in Steam's own window (`join_requested`), "Join game" in its friends list (`join_game_requested`) and
  a launch with `+connect_lobby` join directly (main.gd `steam_join`).
- Messages: `sendMessageToUser` (reliable, auto-restart, channel 3) and `receiveMessagesOnChannel(3)`; the host
  accepts a session only from a member of its lobby, and a guest only from the lobby's owner. Members leaving
  (`lobby_chat_update`) or a failed session count as that player leaving.
- Offline (no Steam client): the co-op screen greys out the Steam buttons and offers "Local network".

Tried on two real computers over Steam once (Evan and a friend, 2026-12-24, before the invites above): joining by code and
playing a run worked. The invites, the notice and the friends' rooms are tested only with a stand-in for Steam
(`godot/tests/fake_steam.gd`, `godot/ui/tests/steam_invite_test.gd`). The ENet transport carries the same room protocol
and is what the other co-op tests use (`godot/tests/coop_net_test.gd`, `godot/ui/tests/coop_ui_test.gd`).

