# Tug of War Game

A roguelite deckbuilder, base builder, tug of war autobattler. This repo holds the design and a playable browser demo of a whole run: starting shop, run map, battles against the AI or against Echoes, markets, events, elites and a boss, alone or in co-op.

Status (2026-12-18): design in progress. The browser demo is a test bed, not the game. Most numbers in it are placeholders and the 36 buildings are unreviewed drafts. The real game is planned in Godot 4.7 for Steam (Windows, Linux and Steam Deck); see "Where it is going" below.

## Play the demo

Live copy (GitHub Pages, rebuilt from `main`): https://evan-rawson-software.github.io/tug-of-war-game/ (the root `index.html` forwards to `src/`). You can also open `src/index.html` in a browser, phone or PC. Add `?skipintro` to skip the splash and loading screen.

A run: pick 4 of 6 starting buildings, travel the run map, choose up to six buildings before each battle, place them between 20-second rounds, and spend crowns in markets. The Guide walks a new player through it and can be replayed from Settings.

### Co-op

Each player opens the demo on their own device and taps **Online Co-op**. One taps **Host a room** and reads out the 4-letter code; the others type it and tap **Join room**. The host taps **Start the run** once 2 to 4 players are in. Everyone shares one wider lane, the map, the lives and the tower; the next stop is a team vote, and each round starts when everyone taps Ready. The host's page runs the game, so it has to stay open. A join from a second real device has not been tested yet.

## What is here

| Path | What it is |
|---|---|
| `docs/design-decisions.md` | Every decision the owner has confirmed. Anything not in it is undecided. |
| `docs/building-roster.md` | The 36 draft buildings, generated from `src/data.js`. |
| `docs/run-layer.md` | How the demo's run works: its placeholders, co-op defaults, the names Claude made up, and held questions. |
| `docs/playtests.md` | Nine critic-agent playtests, the scores, and what was done after each. Full reports from the fifth on: `docs/playtest-5-critic-report.md` to `docs/playtest-9-critic-report.md`. |
| `docs/cards.md` | Building cards and the shop-style shelf used by the starting shop, rewards, market and loadout. |
| `docs/controls.md` | Controller, Steam Deck and keyboard controls, written for the Godot port too. |
| `docs/accessibility.md` | The Accessibility options in Settings. |
| `docs/chronicle.md` | Run history (first called the Chronicle): past runs and lifetime stats, and its save format. |
| `docs/splash-and-loading.md` | The splash, the logo and the Muster loading screen, with load times. |
| `docs/credits.md` | Music and sound credits. The music credits are required by its licence. |
| `docs/ui-wording.md` | The UI and wording pass: layout changes and every wording change, before and after. |
| `HANDOFF.md` | A prompt for starting a new session on this project. |
| `src/` | The demo. Plain JavaScript, no build step. Files below. |
| `tests/` | Headless battle, run, co-op and Echo checks, plus browser click-through tests. |
| `tools/` | `gen-roster.js` (rebuilds the roster doc), `make-echoes.js` and `echo-bot.js` (make the training Echoes); `blender/` (the unit models, see its README; `lod.py` makes their light copies) and `model-viewer.html`. |
| `assets/units/` | The 28 unit models made in Blender (`<unit>.glb`, with `index.json` and preview pictures) and their light copies in `lod/`, which the battles draw. |

### `src/`

| File | What it does |
|---|---|
| `index.html` | The page, styles and screen layout. |
| `data.js` | Numbers and buildings (placeholders). |
| `sim.js` | Battle rules and the enemy AI. |
| `run.js`, `run-ui.js` | The run (map, offers, rewards, markets, events, upgrade node, lives, crowns, enemies) and its screens. |
| `ui.js` | The battle screen. |
| `lane3d.js`, `units3d.js` | The 3D battle lane in the hand-painted style (towers, scenery, effects, painted health bars) and the units drawn in code (now the fallback while a model loads or if it can't be drawn). |
| `unit-models.js`, `unit-models-core.js` | The Blender unit models in battle: reading the GLB files, baking their four actions into a pose table, and drawing each unit as one instanced mesh, timed to the battle's attacks. |
| `screens3d.js` | 3D scenes for the menus and run screens, including the run map (the Campaign Diorama) and the build board. |
| `bag.js`, `bag-ui.js` | The inventory grid: its rules, and the grid on screen (`docs/inventory.md`). |
| `cards.js` | Building cards, icons and the shop-style shelf. |
| `echo.js`, `echoes-training.js` | Echoes: recording run battles and matching them to normal battles; the training Echoes (generated, don't edit). |
| `coop.js`, `net.js` | Co-op for 2 to 4 players: the shared run, and the room codes that connect the players' browsers (PeerJS from a CDN). |
| `chronicle.js` | Run history: past runs and lifetime totals (the file keeps its old name so saves carry over). |
| `tutorial.js`, `tutorial-steps.js` | The Guide, the skippable new-player tutorial. |
| `access.js` | Accessibility options. |
| `gamepad.js` | Controller and keyboard play on every screen. |
| `audio.js` | Battle sounds (all made in code, nothing to credit) and the Settings menu. |
| `music.js`, `music/` | A track for each screen, crossfading between them. Eight tracks by Tanner Helland under CC BY 4.0: see `docs/credits.md`. |
| `boot.js` | The splash and the Muster loading screen, then "Tap to enter the battlefield" (the first tap music needs). |

## Checks

```
node tests/syntax.js         # every src/*.js file parses (run before every push)
node tests/battles.js        # 40 seeded battles, random-buying bot against the AI
node tests/unit-motion.js    # no unit moves farther in a tick than its speed allows, and a dive is never undone
node tests/pit-opening.js    # one strong opening against 12 enemies
node tests/carry-stats.js    # how much of a win one building type accounts for
node tests/bag.js            # the inventory grid: shapes, room, selling, never stuck
node tests/run.js            # bots play whole runs with real battles
node tests/echoes.js         # battles replay the same; Echoes rebuild their recorded bases
node tests/chronicle.js      # Run history's records add up
node tests/cards.js          # short card text matches the buildings
node tests/unit-models.js    # every unit has a model and a light copy; they read, stand and face right; hits line up with the damage
node tests/coop-battles.js   # co-op battles with 2 to 4 bases a side
node tests/coop-run.js       # whole co-op runs played by bots (2, 3 and 4 players, one leaving)
JSDOM_PATH=... node tests/ui-smoke.js   # clicks through a solo run (needs jsdom)
JSDOM_PATH=... node tests/coop-ui.js    # 2, 3 and 4 browser windows play co-op through the screens (needs jsdom)
JSDOM_PATH=... node tests/tutorial.js   # the Guide (needs jsdom)
JSDOM_PATH=... node tests/gamepad.js    # controller focus and buttons (needs jsdom)
python3 tests/e2e.py         # plays battles by clicking, phone size (needs Playwright and Chromium)
node tools/gen-roster.js     # after editing src/data.js
node tools/make-echoes.js    # after any change to src/data.js, src/sim.js or the run's numbers, or battles fall back to the AI
```

## Where it is going

- Engine: Godot 4.7 with GDScript. Once the Godot version plays the same as this demo, the JavaScript demo is frozen and replaced by a Godot web build for playtests.
- Steam launch on Windows, Linux and Steam Deck; Mac and phones after launch. The Steamworks sign-up waits until the port matches the demo.
- Art: hand-painted textures, the Warcraft 3 look, made by Claude and reviewed by Evan.
- Echoes are to be stored as small files attached to Steam leaderboard entries, so no server is needed. Until then the web demo uses training Echoes and your own past runs.
- Waiting for the Steam version (not built in the web demo): the daily run with a shared score, difficulty tiers, and building unlocks through account level.
- Plans: [Godot port and Steam plan](https://claude.ai/artifact/1MZAYYfa7i7mh1MQy24S4s), [Echoes plan](https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH). Everything in them is undecided unless it is in `docs/design-decisions.md`.

## Other places

- Screen mockups (build phase, combat, reward draft, run map): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- An older hosted copy of the demo: https://claude.ai/artifact/3JWuArKurkgPmvhuN4t21T. It may lag behind GitHub Pages.
- The Claude Project "Tug Of War Game" holds earlier copies of the design docs and the first four full playtest reports.
