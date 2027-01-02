# Not Another Step

Called Tug Of War until 2026-12-30. The repository, the folder players' saves are in and the names inside save files keep the old name, so that nothing is lost.

A roguelite deckbuilder, base builder, tug of war autobattler, made in Godot 4.7 for Steam (Windows, Linux and Steam Deck): the whole run in 3D, solo or in co-op.

Status (2026-12-31): a whole run plays from start to finish, alone or in co-op, with ten factions, ten commanders, six difficulty settings and an Endless mode. The browser demo that came first, and all its code, is gone (Evan, 2026-12-22: "Get rid of the browser demo and it's code"); git history keeps it. Godot is the only version, and its tests, practice battles and Echo maker run in Godot too.

Evan decides the design; numbers he hasn't settled are placeholders. What is decided, and what is decided but not built yet, is in `docs/design-decisions.md`. New here? Read `HANDOFF.md`.

## Play it

Open the folder in Godot 4.7 and press Play, or run `godot --path .`. The main scene is `godot/ui/main.tscn`. `export_presets.cfg` builds it for Windows (`build/windows/NotAnotherStep.exe`) and Linux (`build/linux/NotAnotherStep.x86_64`); a zipped build is called `NotAnotherStep-windows-<commit>.zip` or `NotAnotherStep-linux-<commit>.zip`.

If an export still comes out as TugOfWar, that computer's copy of `export_presets.cfg` is the old one: close Godot before pulling (an open editor can write its old settings back), then check **Export Path** under **Project > Export**.

A run: pick a commander and a difficulty, spend your crowns in the starting shop, travel the run map, build your base between 26-second rounds, and spend crowns in markets, up to a mid-run boss and the last boss. The Guide walks a new player through it and can be replayed from Settings.

### Co-op

2 to 4 players share one wider, longer lane, the map, the lives and the tower. The team goes on once everyone is ready, and each round starts when everyone taps Ready.

Pick **Online Co-op** on the title screen, then a Steam room (invite a friend who has the game open, join a friend's room from the list, or type its 4-letter code), or the local network when Steam is off.

Evan played a run with a friend on two computers over Steam, joined by code (2026-12-24). The invites didn't work there, since they needed Steam's overlay; the invites inside the game that replaced them have only been tested with a stand-in for Steam.

## What is here

| Path | What it is |
|---|---|
| `docs/design-decisions.md` | Every decision Evan has confirmed, and the ones not built yet. Anything not in it is undecided. |
| `docs/building-roster.md` | Every building and its numbers: the 48 of the factions, the commanders' and the unique ones. Written by `godot/bots/make_roster.gd`. |
| `docs/deck.md` | The deck and its size limit. |
| `docs/coop-echoes.md` | The plan for co-op Echoes. Not built. |
| `docs/numbers.md` | Every number in `godot/data/game_data.json`: what it means, which ones Evan decided, and what to run after changing one. |
| `docs/building-shapes.png` | A picture of every building's shape, drawn by `tools/building_shapes.py`. |
| `docs/run-layer.md` | How a run works: its rules, placeholder numbers, co-op defaults and the names Claude made up. |
| `docs/coop-echoes.md` | Echoes for co-op parties: planned, not built. The design, pictures, build order and risks. |
| `docs/playtests.md` | The critic-agent playtests, the scores, and what was done after each. Full reports from the fifth on are beside it (`docs/playtest-5-critic-report.md` to `docs/playtest-10-critic-report.md`, then `docs/critic-pass-11-report.md` to `docs/critic-pass-28-report.md`). Dated records. |
| `docs/balance-pass-1.md` | The first balance study (2026-12-18). A dated record. |
| `docs/balance-pass-4.md` | The fourth balance pass (2026-12-22). A dated record; the later ones are in `docs/design-decisions.md`. |
| `docs/screen-rules.md` | The rules every screen follows, from Evan's notes. |
| `docs/word-list.md` | The words the game uses, one for each thing, and how to write a line. |
| `docs/clear-text.md` | The text pass of 2026-12-24, before and after. A dated record. |
| `docs/cards.md` | Building cards and the shelf used by the starting shop, rewards, market and deck. |
| `docs/controls.md` | Controller, Steam Deck, keyboard and mouse controls. |
| `docs/accessibility.md` | The Accessibility options in Settings. |
| `docs/achievements.md` | The Steam achievements: the table to enter on Steamworks, when each is earned, how to add one. |
| `docs/chronicle.md` | Run history (first called the Chronicle): past runs and lifetime stats, and its save format. |
| `docs/splash-and-loading.md` | The splash, the logo and the Muster loading screen. |
| `docs/unit-abilities.md` | Each unit's ability as the battle code shows it to whatever draws it. |
| `docs/roles.md` | What each unit is good for: the roles, who has which, and the rules their numbers follow. |
| `docs/building-models.md` | The building models: forms, shapes, plinths and level pieces. |
| `docs/ink-legend.md` | Ink Legend, the game's look: files, how looks are put together, colours, adding a unit or building. |
| `docs/relic-icons.md` | The relic pictures: how they are drawn and how to add one. |
| `docs/art-sets.md` | The two older sets of models, Warband (stands in for what is missing) and Classic. |
| `docs/unit-looks.md` | How a unit's rarity, level and roll show on its model. |
| `docs/tower.md` | How the towers look at each upgrade and each step of damage. |
| `docs/battlefields.md` | The battlefield: how it is put together from sections, and how to add or picture one. |
| `docs/battle-scars.md` | Which big attacks leave a mark on the lane, and for how long. |
| `docs/credits.md` | Music, font and sound credits. The music credits are required by its licence. |
| `docs/ui-wording.md` | The first UI and wording pass (2026-12-17), before and after. A dated record. |
| `HANDOFF.md` | A prompt for starting a new session on this project. |
| `godot/` | The game. Folders below. `project.godot`, `export_presets.cfg` and `steam_appid.txt` sit at the root, and `addons/godotsteam/` is GodotSteam. |
| `tools/` | Viewer pages for the models: `model-viewer.html` and `art-compare.html` (serve the folder over http, for example with `python3 -m http.server`). `build_size.py` adds up what the game's download would hold, without a build. |
| `tools/blender/` | The scripts that make the 3D models: `ink/` Ink Legend (`INK.md`, `BUILDINGS.md`), `v2/` the Warband units and buildings (`ART.md`, `BUILDINGS.md`), `units/` the Classic units (`README.md`), `logo/` the logo and key art. |
| `assets/ink/` | The Ink Legend models the game draws: units, buildings, towers and the base. |
| `assets/units/` | The older unit models: Warband in `v2/` (40 spawner units and 4 summoned ones), Classic at the top (34, no Beastkin or Automata); each has light copies in `lod/` that the battles draw. |
| `assets/buildings/v2/` | The 48 Warband buildings, the tower and the gold mine, with light copies in `lod/`. |

### `godot/`

| Folder | What it does |
|---|---|
| `sim/`, `run/` | The battle rules, and the run's: map, offers, markets, the deck and its limit, co-op. |
| `data/` | `game_data.json`: every number, building, card text, relic and name. Edit it by hand; `docs/numbers.md` explains each one. `training_echoes.json` is made by `bots/make_echoes.gd`. |
| `bots/` | Bots that play whole runs without a screen: win rates (`sims.gd`), training Echoes (`make_echoes.gd`) and the roster page (`make_roster.gd`). Not in the exported game. |
| `ui/` | The run's screens, menus, Settings, the Guide, Run history, music and the War Map. |
| `battle_ui/` | The battle screen: board, HUD, controls, building models and the report. `battle_controller.gd` stands between the rules and what is drawn. |
| `battle/` | The 3D battlefield, units, effects and camera. `lands/ink/` holds the battlefield's sections. |
| `net/` | Co-op: the room, Steam and local network connections, and lockstep battles. |
| `steam/` | Steam and Echoes through Steam, with the check that keeps hacked ones out. See its `README.md`. |
| `tests/`, `ui/tests/`, `battle_ui/tests/` | Headless tests. `tests/all.gd` runs them all; each file's header says what it checks. `docs/tests.md`: which to run when, and which were cut down and why. |

## Checks

With Godot 4.7 on the path, from the project's folder:

```
godot --headless --path . --import                            # once after a fresh clone
godot --headless --path . -s godot/tests/all.gd -- quick      # while you work: the tests of what you changed
godot --headless --path . -s godot/tests/all.gd               # before a change goes in: every test, several at a time
godot --headless --path . -s godot/tests/all.gd -- build      # before a build: their rare, slow parts too
godot --headless --path . -s godot/tests/all.gd -- cards run  # only the tests with these words in their names
```

Win rates, from bots playing whole runs:

```
godot --headless --path . -s godot/bots/sims.gd -- runs=400                                    # wins, where runs end, each building's rate
godot --headless --path . -s godot/bots/sims.gd -- runs=400 'patch={"h_fire": {"cost": 60}}'   # the same with a number changed, the file left alone
```

The bot plays an ordinary game. The aim is that it wins 25% of solo runs on Normal, and about as many in co-op (Evan, 2026-12-27: "Target 25% but don't give lives back"). `strong=true` plays better, and `force=ID upgrade_to=ID` builds around one building. 400 runs take about 16 minutes on 4 cores.

After changing a rule or a number, run these in order (the first only when the change is more than words):

```
godot --headless --path . -s godot/bots/make_echoes.gd   # training Echoes, or battles quietly fall back to the enemy AI
godot --headless --path . -s godot/bots/make_roster.gd   # the roster page
godot --headless --path . -s godot/tests/all.gd
```

After changing a rule in `godot/sim/`, raise `SIM_VERSION` in `godot/steam/echo_store.gd`, so Echoes recorded under the old rule aren't fought.

## Where it is going

- Steam launch on Windows, Linux and Steam Deck; Mac and phones after launch. Steam runs on Valve's test app (480) until Evan has signed up for Steamworks.
- Art: units, buildings and towers in Ink Legend (flat colour, solid ink shadows, pen lines); painted textures elsewhere. Made by Claude and reviewed by Evan.
- Echoes (other players' bases as enemies) are hidden for now: `ON` in `godot/steam/echo_store.gd` brings them back. They are shared as small files attached to Steam leaderboard entries, so no server is needed. Without Steam you meet training Echoes and your own past runs.
- Not built yet: the picks under "Decided, not built yet" in `docs/design-decisions.md`, and two features that wait for the Steam release: the daily run with a shared score and building unlocks through account level.
- Plans: [Godot port and Steam plan](https://claude.ai/artifact/1MZAYYfa7i7mh1MQy24S4s), [Echoes plan](https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH). Everything in them is undecided unless it is in `docs/design-decisions.md`.

## Other places

- Screen mockups (build phase, combat, reward draft, run map): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- The Claude Project "Tug Of War Game" holds earlier copies of the design docs and the first four full playtest reports.
