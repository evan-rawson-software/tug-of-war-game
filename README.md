# Tug of War Game

A roguelite deckbuilder, base builder, tug of war autobattler. This repo holds the design so far and a playable browser demo of one battle against the AI.

Status (2026-12-16): design in progress. The demo is a test bed, not the game. Every number in it is a placeholder and the 36 buildings are unreviewed drafts.

## What is here

| Path | What it is |
|---|---|
| `docs/design-decisions.md` | Every decision the owner has confirmed. Anything not in it is undecided. |
| `docs/building-roster.md` | The 36 draft buildings, generated from `src/data.js`. |
| `docs/playtests.md` | Four critic-agent playtests of the demo and what was done after each. |
| `docs/ui-wording.md` | The UI and wording pass: layout changes and every wording change, before and after. |
| `HANDOFF.md` | A prompt for starting a new session on this project. |
| `src/` | The demo: `index.html`, `data.js` (numbers and buildings), `sim.js` (battle rules and enemy AI), `ui.js` (screens). No build step, no dependencies. |
| `src/coop.js`, `src/net.js` | Co-op for 2 to 4 players: the shared run (`coop.js`) and the room codes that connect the players' browsers (`net.js`, using PeerJS from a CDN). |
| `src/audio.js` | Battle sounds and the Settings menu. Every battle sound is made in code with the Web Audio API (no sound files, nothing to credit). |
| `src/boot.js` | The Muster screen: a short splash, a loading bar with real progress and tips, then "Tap to start" (the first tap music needs). Spec and load times: `docs/splash-and-loading.md`. Add `?skipintro` to skip it. |
| `src/music.js`, `src/music/` | Music for each screen (title, run map, markets and events, battles, boss, win, loss), crossfading between screens, with a Music slider in Settings. Eight tracks by Tanner Helland under CC BY 4.0: see `docs/credits.md`. |
| `tests/` | Headless battle checks and a click-through browser test. |
| `tools/gen-roster.js` | Rebuilds `docs/building-roster.md` from `src/data.js`. |

## Play the demo

Open `src/index.html` in a browser (phone or PC), or the GitHub Pages copy of this repo (the root `index.html` forwards to `src/`). Pick up to six buildings, then place them between 20-second rounds. The same build is hosted at https://claude.ai/artifact/3JWuArKurkgPmvhuN4t21T.

### Co-op

Each player opens the demo on their own device and taps **Co-op**. One taps **Host a room** and reads out the 4-letter code; the others type it and tap **Join room**. The host taps **Start the run** once 2 to 4 players are in. Everyone shares one wider lane, the map, the lives and the tower; the next stop is a team vote, and each round starts when everyone taps Ready. The host's page runs the game, so it has to stay open.

## Checks

```
node tests/battles.js        # 40 seeded battles, random-buying bot against the AI
node tests/pit-opening.js    # one strong opening against 12 enemies
node tests/carry-stats.js    # how much of a win one building type accounts for
node tests/coop-battles.js   # co-op battles with 2 to 4 bases a side
node tests/coop-run.js       # whole co-op runs played by bots (2, 3 and 4 players, one leaving)
JSDOM_PATH=... node tests/ui-smoke.js   # clicks through a solo run (needs jsdom)
JSDOM_PATH=... node tests/coop-ui.js    # 2, 3 and 4 browser windows play co-op through the screens (needs jsdom)
python3 tests/e2e.py         # plays battles by clicking, phone size (needs Playwright and Chromium)
node tools/gen-roster.js     # after editing src/data.js
```

Last results on this code (2026-12-17, after the fourth-playtest changes): `battles.js` ran 40 battles with no errors (player 15, enemy 25, ending in rounds 7 to 30, average 16). `e2e.py` was not run this time (no Chromium in that session).

## Other places

- Screen mockups (build phase, combat, reward draft, run map): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- The Claude Project "Tug Of War Game" holds the same design docs and the full playtest reports.
