# Tug of War Game

A roguelite deckbuilder, base builder, tug of war autobattler, made for Steam (Windows, Linux and Steam Deck). This repo holds two versions with the same rules:

- **The game**, in Godot 4.7 (`godot/`): the whole run in 3D, solo or in co-op, with Steam built in.
- **The browser demo**, in plain JavaScript (`src/`): the same run, quick to open on a phone. Its rules and numbers are the source the Godot version is checked against.

Status (2026-12-22): a whole run plays from start to finish in both. Evan decides the design; most numbers are still placeholders. What is decided, and what is decided but not built yet, is in `docs/design-decisions.md`. New here? Read `HANDOFF.md`.

## Play it

**The game:** open the folder in Godot 4.7 and press Play, or run `godot --path .`. The main scene is `godot/ui/main.tscn`. `export_presets.cfg` builds it for Windows and Linux (into `build/`).

**The demo:** https://evan-rawson-software.github.io/tug-of-war-game/ (GitHub Pages, rebuilt from `main` on every push; the root `index.html` forwards to `src/`). You can also open `src/index.html` in a browser, phone or PC. Add `?skipintro` to skip the splash and loading screen.

A run: spend 160 crowns in the starting shop, travel the run map, build your base between 20-second rounds, and spend crowns in markets, up to a mid-run boss and the final boss. Once you own more than six buildings, you choose six before each battle. The Guide walks a new player through it and can be replayed from Settings.

### Co-op

2 to 4 players share one wider lane, the map, the lives and the tower. The next stop is a team vote, and each round starts when everyone taps Ready.

- **The game:** **Online Co-op** on the title screen, then a Steam lobby (friends list, invite or 4-letter code), or the local network when Steam is off.
- **The demo:** each player opens it on their own device and taps **Online Co-op**. One taps **Host a room** and reads out the 4-letter code; the others type it and tap **Join room**. The host taps **Start the run** once everyone is in. The host's page runs the game, so it has to stay open.

Neither has been tried between two real devices yet, and Steam co-op hasn't been tried against a running Steam client.

## What is here

| Path | What it is |
|---|---|
| `docs/design-decisions.md` | Every decision Evan has confirmed, and the ones not built yet. Anything not in it is undecided. |
| `docs/building-roster.md` | The 36 buildings and their numbers, generated from `src/data.js`. |
| `docs/building-shapes.png` | A picture of every building's shape. |
| `docs/run-layer.md` | How a run works: its rules, placeholder numbers, co-op defaults and the names Claude made up. |
| `docs/playtests.md` | The critic-agent playtests, the scores, and what was done after each. Full reports from the fifth on are beside it (`docs/playtest-5-critic-report.md` to `docs/playtest-10-critic-report.md`, `docs/playtest-10-relic-critic-report.md` and `docs/critic-pass-11-report.md`). Dated records. |
| `docs/balance-pass-1.md` | The first balance study (2026-12-18). A dated record. |
| `docs/screen-rules.md` | The rules every screen follows, from Evan's notes. |
| `docs/cards.md` | Building cards and the shelf used by the starting shop, rewards, market and deck. |
| `docs/controls.md` | Controller, Steam Deck, keyboard and mouse controls. |
| `docs/accessibility.md` | The Accessibility options in Settings. |
| `docs/chronicle.md` | Run history (first called the Chronicle): past runs and lifetime stats, and its save format. |
| `docs/splash-and-loading.md` | The splash, the logo and the Muster loading screen, with load times. |
| `docs/unit-abilities.md` | Each unit's ability as the battle code shows it to whatever draws it. |
| `docs/building-models.md` | The building models: forms, shapes, plinths and level pieces. |
| `docs/art-sets.md` | The two sets of models, Warband (used) and Classic (kept for comparing). |
| `docs/credits.md` | Music, font and sound credits. The music credits are required by its licence. |
| `docs/ui-wording.md` | The first UI and wording pass (2026-12-17), before and after. A dated record. |
| `HANDOFF.md` | A prompt for starting a new session on this project. |
| `godot/` | The game. Folders below. `project.godot`, `export_presets.cfg` and `steam_appid.txt` sit at the root, and `addons/godotsteam/` is GodotSteam. |
| `src/` | The browser demo. Plain JavaScript, no build step. Files below. |
| `tests/` | Headless battle, run, co-op, shape and Echo checks, browser click-through tests, and `tests/parity/`, which plays the same battles and runs in both versions and compares them. |
| `tools/` | Data and doc makers: `gen-roster.js`, `export-godot-data.js`, `export-godot-echoes.js`, `make-echoes.js` and `echo-bot.js`. Viewer pages: `model-viewer.html`, `unit-gallery.html`, `art-compare.html` and `export-buildings.html`. |
| `tools/blender/` | The scripts that make the 3D models: `v2/` the Warband units and buildings (`ART.md`, `BUILDINGS.md`), `units/` the Classic units (`README.md`), `logo/` the logo and key art. |
| `assets/units/` | The 34 unit models (30 spawner units and 4 summoned ones). Classic at the top, Warband in `v2/`; each has light copies in `lod/` that the battles draw. |
| `assets/buildings/v2/` | The 36 Warband buildings and the tower, with light copies in `lod/`. |

### `godot/`

| Folder | What it does |
|---|---|
| `sim/`, `run/` | The battle rules and the run, ported line by line from `src/sim.js`, `src/run.js` and `src/coop.js`. |
| `data/` | Numbers, texts and training Echoes exported from the demo. Generated, don't edit. |
| `ui/` | The run's screens, menus, Settings, the Guide, Run history, music and the War Map. |
| `battle_ui/` | The battle screen: board, HUD, controls, building models and the report. |
| `battle/` | The 3D battlefield, units, effects and camera. |
| `net/` | Co-op: the room, Steam and local network connections, and lockstep battles. |
| `steam/` | Steam and Echoes through Steam. See its `README.md`. |
| `tests/`, `ui/tests/`, `battle_ui/tests/` | Headless tests. Each file's header says how to run it. |

### `src/`

| File | What it does |
|---|---|
| `index.html` | The page, styles and screen layout. |
| `data.js` | Numbers and buildings. The Godot version's data is exported from it. |
| `sim.js` | Battle rules and the enemy AI. |
| `run.js`, `run-ui.js` | The run (starting shop, map, rewards, markets, events, Tempering Anvil, rest sites, bosses, lives, crowns, enemies) and its screens. |
| `ui.js` | The battle screen. |
| `lane3d.js`, `units3d.js` | The 3D battle lane in the hand-painted style (towers, scenery, effects, painted health bars) and the units drawn in code (the fallback while a model loads or if it can't be drawn). |
| `buildings3d.js` | The building models on their shaped plinths. |
| `art-switch.js` | Settings, Debug: the Warband or Classic models. |
| `unit-models.js`, `unit-models-core.js` | The Blender unit models in battle: reading the GLB files, baking their actions into a pose table, and drawing each unit as one instanced mesh, timed to the battle's attacks. |
| `screens3d.js` | 3D scenes for the menus and run screens, including the demo's older 3D run map and the build board. |
| `bag.js`, `bag-ui.js` | The inventory grid: its rules, and the grid on screen (`docs/inventory.md`). |
| `cards.js` | Building cards, icons and the shop-style shelf. |
| `echo.js`, `echoes-training.js` | Echoes: recording run battles and matching them to normal battles; the training Echoes (generated, don't edit). |
| `coop.js`, `net.js` | Co-op for 2 to 4 players: the shared run, and the room codes that connect the players' browsers (PeerJS from a CDN). |
| `chronicle.js` | Run history: past runs and lifetime totals (the file keeps its old name so saves carry over). |
| `tutorial.js`, `tutorial-steps.js` | The Guide, the skippable new-player tutorial. |
| `access.js` | Accessibility options. |
| `gamepad.js` | Controller and keyboard play on every screen. |
| `audio.js` | Battle sounds (made in code, nothing to credit) and the Settings menu. |
| `music.js`, `music/` | A track for each screen, crossfading between them. Eight tracks by Tanner Helland under CC BY 4.0: see `docs/credits.md`. |
| `boot.js` | The splash and the Muster loading screen, then "Enter the battlefield" (the first tap music needs). |

## Checks

The demo and the shared rules:

```
node tests/syntax.js         # every src/*.js file parses (run before every push)
node tests/battles.js        # 40 seeded battles, random-buying bot against the AI
node tests/unit-motion.js    # no unit moves farther in a tick than its speed allows, and a dive is never undone
node tests/pit-opening.js    # one strong opening against 12 enemies
node tests/carry-stats.js    # how much of a win one building type accounts for
node tests/shapes.js         # building shapes: every shape is one piece, turns come round, sets of six fit the board
node tests/bag.js            # the inventory grid: shapes, room, selling, never stuck
node tests/run.js            # bots play whole runs with real battles
node tests/echoes.js         # battles replay the same; Echoes rebuild their recorded bases
node tests/chronicle.js      # Run history's records add up
node tests/cards.js          # short card text matches the buildings
node tests/unit-models.js    # every unit has a model and a light copy; they read, stand and face right; hits line up with the damage
node tests/coop-battles.js   # co-op battles with 2 to 4 bases a side
node tests/copies.js         # one placement per copy, stat rolls and their ranks
node tests/coop-run.js       # whole co-op runs played by bots (2, 3 and 4 players, one leaving)
JSDOM_PATH=... node tests/ui-smoke.js   # clicks through a solo run (needs jsdom)
JSDOM_PATH=... node tests/shapes-ui.js  # turning and placing shaped buildings (needs jsdom)
JSDOM_PATH=... node tests/coop-ui.js    # 2, 3 and 4 browser windows play co-op through the screens (needs jsdom)
JSDOM_PATH=... node tests/tutorial.js   # the Guide (needs jsdom)
JSDOM_PATH=... node tests/gamepad.js    # controller focus and buttons (needs jsdom)
python3 tests/e2e.py         # plays battles by clicking, phone size (needs Playwright and Chromium)
```

The Godot version (Godot 4.7 on the path, or `GODOT=path/to/godot` for the parity scripts):

```
tests/parity/compare.sh        # the same battles in both versions, round for round
tests/parity/run-compare.sh    # the same runs, step by step
tests/parity/coop-compare.sh   # the same co-op runs
godot --headless --path . -s godot/battle_ui/tests/screen_test.gd           # battles through the battle screen
godot --headless --path . -s godot/ui/tests/ui_run_test.gd -- --instant     # whole runs through the screens
```

More Godot tests are in the three `tests/` folders above.

After changing rules or numbers in `src/`, make the same rule change in `godot/`, then run these in order:

```
node tools/gen-roster.js            # the roster doc
node tools/make-echoes.js           # training Echoes, or battles quietly fall back to the AI
node tools/export-godot-data.js     # numbers and texts for Godot (--check only compares)
node tools/export-godot-echoes.js   # Echoes for Godot (--check only compares)
```

## Where it is going

- The Godot version is the one that ships. Evan decided that once it plays the same as the demo, the demo is frozen and replaced by a Godot web build; that hasn't happened yet, and both are still kept matching.
- Steam launch on Windows, Linux and Steam Deck; Mac and phones after launch. Steam runs on Valve's test app (480) until Evan has signed up for Steamworks.
- Art: hand-painted textures, the Warcraft 3 look, made by Claude and reviewed by Evan.
- Echoes are shared as small files attached to Steam leaderboard entries, so no server is needed. Without Steam, and in the demo, you meet training Echoes and your own past runs.
- Not built yet: the picks under "Decided, not built yet" in `docs/design-decisions.md`, and three features that wait for the Steam release: the daily run with a shared score, difficulty tiers and building unlocks through account level.
- Plans: [Godot port and Steam plan](https://claude.ai/artifact/1MZAYYfa7i7mh1MQy24S4s), [Echoes plan](https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH). Everything in them is undecided unless it is in `docs/design-decisions.md`.

## Other places

- Screen mockups (build phase, combat, reward draft, run map): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- An older hosted copy of the demo: https://claude.ai/artifact/3JWuArKurkgPmvhuN4t21T. It may lag behind GitHub Pages.
- The Claude Project "Tug Of War Game" holds earlier copies of the design docs and the first four full playtest reports.
