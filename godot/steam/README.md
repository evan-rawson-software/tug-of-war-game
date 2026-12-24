# Steam layer

Two scripts, and nothing else in the game talks to Steam:

- `steam_service.gd`, the autoload `SteamService`: start-up, player name and ID, overlay, achievements and stats,
  rich presence, cloud save, leaderboards and shared files.
- `echo_store.gd`: Echoes: recording, the replay check, the local pool, matching,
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
| Achievements, stats | Steam (names must exist on the Steamworks site) | `user://steam_offline/progress.json` |
| Rich presence | Steam | remembered in `presence` only |
| Cloud save (`run`, `settings`, `progress`) | Steam Cloud, plus a local copy | `user://save/run_save.json`, `settings.json`, `progress.json` |
| Leaderboards, shared files | Steam | a local store in `user://steam_offline/` (only the player's own entries) |
| Echoes | boards of nearby floors, then the local pool | own past Echoes (`user://echoes/own.json`) and the training Echoes |

Leaderboard and file calls are coroutines (`await SteamService.find_leaderboard(...)`). Steam's answers carry no
request id, so the service sends one such request at a time, each with a 20 second timeout.

## Echoes through Steam

No server of our own. Per rules version and floor there is one leaderboard, made by the game the first time it is
needed: `echo-v<rules>-floor<NN>`, for example `echo-v2-uvnpj0-floor03`. The rules version is
`SIM_VERSION` in `echo_store.gd` (raise it when a battle rule changes) and a fingerprint of the numbers in
`godot/data/game_data.json`, so the game never mixes Echoes of different rules. Changed names and texts don't count.

- Upload (`EchoStore.upload(rec)`): the Echo is gzipped JSON, written to Remote
  Storage as `echo_floor<NN>.json.gz`, shared, and attached to the player's entry. The entry's score is the Echo's
  strength (a placeholder formula); its detail ints are format, floor, strength, won, rounds, day, file
  size, run seed, map node and training flag (`DETAIL_*` in `echo_store.gd`). One entry per player per board: the
  newer Echo replaces the older one. At most 10 uploads per 10 minutes; the rest wait in a queue saved in
  `user://echoes/upload_queue.json` until `flush_queue()` finds a free slot.
- Download (`EchoStore.find_echo(info)`): for each matching step (same floor with a narrow and then a wider
  strength gap, then one floor either side) it reads the entries around the player's own and the board's top 100,
  drops the player's own, ones from this run and ones already met, takes the newest few and picks one at random. The
  file is downloaded and replayed through `godot/sim/sim.gd` (`EchoStore.check`) before use; a file that does not
  replay the same is skipped. If nothing is left it falls back to the local pool, then to the enemy AI (null).
- `EchoStore.foe_setup(echo, seed)` gives the enemy and opts for `Sim.newBattle` that make the Echo the foe.

Training Echoes: `godot --headless --path . -s godot/bots/make_echoes.gd` plays runs with bots and writes
`godot/data/training_echoes.json`. Run it after any change to a rule or a number; `cards_test.gd` fails when the file is
out of date.

## Switching from the test app (480) to the real app ID

Until the Steamworks sign-up the game uses Valve's public test app 480 (Spacewar). Its achievements, stats and cloud
belong to Spacewar, so expect them to be refused or shared with every other developer testing on 480.

1. In `steam_service.gd` set `APP_ID` to the real app ID, and `RESTART_THROUGH_STEAM` to `true`.
2. Put the same number in `steam_appid.txt` at the project root. It is only for running from the editor; leave it
   out of shipped builds (the export filters only include it if told to).

## What to set up on the Steamworks site

- Leaderboards: nothing. The game makes each Echo board itself (`findOrCreateLeaderboard`, high to low, plain
  numbers). Boards for a daily run or other scores work the same way.
- Steam Cloud: turn it on and give a byte and file quota that covers the three save files plus one Echo file per floor
  (each a few KB; 20 files and 1 MB per user is plenty). Shared Echo files count against this quota.
- Achievements and stats: define them on the site, then list their API names in `ACHIEVEMENTS` and `STATS` in
  `steam_service.gd`. Both lists are empty for now.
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
loaded, packed, checked and replayed as the foe, changed Echoes refused, every training Echo replayed, matching and
the upload limit. Add `-- --quick` to replay only every fourth training Echo. Online behaviour can only be checked
with the Steam client running.

## Co-op through Steam

`godot/net/steam_transport.gd` is the co-op room's Steam transport (the other is `enet_transport.gd`, Direct IP, shown to players as "Local network"). It
reaches Steam only through `SteamService.api()`, and `SteamService.launch_lobby()` reads `+connect_lobby <id>`.

- Host: `createLobby` (friends-only, or public), then lobby data `tow` = 1, `tow_code` = the 4-letter room code,
  `tow_v` = the protocol version, `tow_open` = 1, and rich presence `connect` = `+connect_lobby <id>` so friends see
  Join game. When the run starts the lobby stops being joinable and `tow_open` becomes 0.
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

