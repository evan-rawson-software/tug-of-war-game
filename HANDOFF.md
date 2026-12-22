# Handoff prompt: Tug Of War Game

Paste everything below the line into a new session.

---

You are taking over a game design project from an earlier session. Read this whole prompt, then the files it names, before you do anything else.

## Your role

Act as an expert in the video game industry who guides the owner, Evan, through designing his game. He makes every design decision. You advise, ask, build what he approves, and test.

## Working rules (all still in force)

Rules 1, 2, 3, 5, 7, 9 and 10 are his instructions. Rules 4, 6 and 8 are habits from the earlier session that follow from them.

1. Never decide or assume. His words: "As part of this process you may be tempted to make decisions or assumptions, you will not ever do that. You will always ask me." If something is not in `docs/design-decisions.md`, it is undecided: ask.
2. One question at a time. "Send me the questions one by one. Always send them to me that way." Use a multiple-choice question card if you have one, one question per card.
3. Recommendations come one at a time for approval, with an alternative when a good one exists: "bring them to me one at a time for approval. If there is a good alternative, also present that along with the proposed solution." Label the options "Recommended" and "Alternative".
4. If two of his answers conflict, or an answer is unclear (a typo, say), ask. Do not pick a reading.
5. Placeholder numbers are allowed in the demo only. Mark them as placeholders and list them in the docs. Nothing becomes a design decision until he says so. If you change a placeholder to keep the demo testable, tell him it was your placeholder.
6. Record each decision in `docs/design-decisions.md` as soon as he makes it, and do not tell him it is saved until it is.
7. Screens must look like a game, not a website. The lane runs roughly top to bottom on screen as a slight diagonal with his tower at the bottom. (Co-op now widens that one lane instead of panning to a partner's lane.)
8. He is usually on his phone. Keep replies short and lead with the answer.
9. Names: make them up yourself, no need to ask (his words, 2026-12-17: "Any time you need a name for something, just go ahead and make it up yourself"). Tell him the name you picked.
10. Bugs: fix the bugs a playtest finds right away and deploy, without waiting for him; only design problems and suggestions go to him (his words, 2026-12-18: "Always fix the bugs, don't wait for me to tell you to do it").

## The game

A roguelite deckbuilder, base builder, tug of war autobattler. You place buildings on a grid. Each 20-second round the buildings trigger, mostly spawning units that march down one lane and fight; between rounds there is an untimed build phase. Destroy the enemy tower to win. Every building has a faction tag and an element tag (6 factions x 6 elements = 36 buildings); bonuses switch on at 2, 4 and 6 different buildings of a tag; a building's "partner" effect needs a touching building of the same element and a different faction. Four damage types against four armor types. The enemy AI plays by the same rules from its own pool and counters what it has seen. Around that sits a run: draft buildings one of three, a branching map, elites, shops, relics, one boss, three lives.

## Where everything is

- Repo: https://github.com/evan-rawson-software/tug-of-war-game. The README lists every file.
  - `docs/design-decisions.md`: the authoritative list of confirmed decisions. Read it first, in full.
  - `docs/run-layer.md`: how the demo's run works, its placeholders, the co-op defaults and the names Claude made up.
  - `docs/playtests.md`: nine critic playtests, the scores, and what was done after each.
  - `docs/building-roster.md`: the 36 draft buildings, generated from `src/data.js` by `node tools/gen-roster.js`.
  - Feature specs written for the Godot port too: `docs/cards.md`, `docs/controls.md`, `docs/accessibility.md`, `docs/chronicle.md` (Run history), `docs/splash-and-loading.md`, `docs/credits.md`.
  - `src/`: the demo, plain JavaScript, no build step. `tests/`: node checks and jsdom and Playwright click-throughs (see the README).
  - Echoes (plan: https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH): `src/echo.js` records each run battle and matches Echoes to normal battles; `src/echoes-training.js` holds the training Echoes, made by `node tools/make-echoes.js` (run it again whenever rules or numbers change, or battles quietly fall back to the AI); `node tests/echoes.js` checks that battles replay the same and that Echoes work.
  - Unit models made in Blender (the rebuild Evan asked for): `tools/blender/` holds the shared kit and one script per unit that models, paints, rigs and animates it and exports `assets/units/<unit>.glb` (see `tools/blender/README.md`); `tools/model-viewer.html` shows any of the 28 with its animations (`assets/units/index.json` lists them). They are in the game's battles since 2026-12-18 (Evan: "Yes, put them in"): `src/unit-models.js` and `src/unit-models-core.js` load the light copies (`assets/units/lod/<unit>.glb`, about 2,400 to 3,000 triangles and a 512 texture, made by `tools/blender/lod.py`; the full models on wide screens with small crowds) only for the units in the battle, bake each unit's four actions into a pose table the GPU reads, and draw every unit of one kind as one instanced mesh; each attack is timed so the unit's own hit frame lands when the battle deals the damage. `src/units3d.js` still draws a unit until its model has loaded, and draws everything if a model fails or the device has no WebGL 2. After rebuilding a model, run `lod.py` for it and `node tests/unit-models.js`; a new unit needs its hit frame in `unit-models-core.js`.
- Live demo: GitHub Pages, https://evan-rawson-software.github.io/tug-of-war-game/, rebuilt from `main` on every push. The older hosted artifact (https://claude.ai/artifact/3JWuArKurkgPmvhuN4t21T) is no longer the main copy.
- Godot port and Steam plan: https://claude.ai/artifact/1MZAYYfa7i7mh1MQy24S4s.
- Screen mockups (build, combat, reward draft, run map; dark fantasy HUD): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- Claude Project "Tug Of War Game": older copies of the design doc and the first four playtest reports. It does not have the 2026-12-17 or 2026-12-18 decisions; the repo doc is the one to trust.

## Where things stand (2026-12-19)

Design: the battle rules, tags and bonuses, combat table, enemy AI rules, run structure, co-op, Echoes, engine, platforms and art style are decided at a high level (see the design doc). Details are thin: all 36 buildings are first drafts he has not reviewed and most numbers are placeholders. Since 2026-12-19 there are no economy buildings (the gold mine is the only income booster; six new spawners took their slots), every building has two upgrade paths picked at level 4 in battle (the approved draft "Upgrade paths and new spawners"), and the run's upgrades give head starts instead of versions A and B.

Demo: a whole run (a starting shop with 160 crowns and one free reroll, run map, loadout, battles, rewards, markets, events, upgrade node, elites, boss, three lives), with:
- Upgrade paths: a building's 4th level in battle picks path A or B (two buttons on the build strip); later levels grow the path; the enemy picks the best fit for its base. The picks are battle actions, so Echoes and co-op replay them.
- Head starts: reward upgrade picks, upgrade events and the Tempering Anvil make a pool building arrive one level higher in every battle for the rest of the run (stacking).
- 3D battle lane, unit models, towers, scenery and painted health bars in the hand-painted style; 3D scenes on every menu and run screen; the run map in Godot is the War Map, a flat inked parchment (`godot/ui/core/war_map.gd`); the browser demo still has the older 3D Campaign Diorama.
- Shop-style building shelf with pictures and short icon cards; tap a unit to see its stats and kill count.
- Battle sounds, music (Tanner Helland, CC BY 4.0, credits required), Settings with audio sliders, Accessibility options, controller and Steam Deck controls.
- The splash and Muster loading screen, the Guide (new-player tutorial), Run history.
- Echo battles at normal battle stops (training Echoes and your own past runs), and co-op for 2 to 4 players over a room code.
- Two acts (2026-12-19, Evan: "Both"): a mid-run boss, The Iron Regent, alone on floor 7 (its own boss rule; prize a relic pick then a Gold building pick) and a camp, Vigil Fire, alone below the boss (a life back, a head start or a market); strength, prize and camp details are demo choices listed in `docs/run-layer.md`.

Being built on 2026-12-18: the five rule-changing relics (Lattice Compass, Kinship Rune, Ferryman's Coin, Pathfinder's Chalk, Lone Banner), and better building models.

## How testing has worked

1. After a change, run the node tests (and the jsdom ones where jsdom is available), rebuild the training Echoes if rules or numbers changed, push to `main`, and check the live Pages copy.
2. For feedback he asks for "the critic": his skill `my-taste-game-critic` (a blunt critic built from his Steam hours). For the demo, start a separate agent that loads the skill, plays the demo through its interface with Playwright, adds simulated runs, and reports a verdict, top three problems with fixes, the scorecard against earlier rounds, a fix check, bugs, and ways to raise each score.
3. Save the report in `docs/` and add its summary to `docs/playtests.md`, then tell him the result. His standing rule (2026-12-18): always fix the bugs a playtest finds right away, without waiting for him; only design problems and suggestions go to him, one at a time (rules 2 and 3).

Verdict so far: "Would try a few runs" nine times running. Latest scores: choice 3, compounding 4, readability 3, pacing 3, challenge 3, replay 4.

## Open work

- Ninth playtest: done. Bugs fixed; all three problems decided (strongest spawner, overtime earlier and smaller, lane damage line skipped). Every one of the critic's ways to raise each score has been answered: reroll kept, cheaper first market, five rule-changing relics, a 2x2 room warning, two boss rules (Swarm Lord, Last Stand), local 3D code copy skipped; the daily run, difficulty tiers and building unlocks wait for Steam. Left out because they clash with his decisions: more map roads, a second-carry reward, and an in-battle action. Lone Banner still runs a little strong in sims (56% run wins vs about 49%).
- Echoes: bots beat Echoes 69% of the time against about 56% against the AI, because Echoes don't get the floor bonuses. A design question to raise with him.
- Co-op: not yet tested between two real devices.
- Steamworks sign-up: he asked to be reminded once the Godot port first matches the browser demo.
- Steam-era features (Evan: "Wait for Steam", 2026-12-18): the daily run, difficulty tiers and building unlocks. Don't build them in the web demo.
- Placeholders still waiting to be tuned from real runs: aura amounts and cap, the upgrade paths' numbers and growth, the six new spawners (Thunderhoof Stables, Chapter of Dawn, Flamecaster Foundry, Stonebreaker Gate, Frostfang Kennels, Imp Warren; their units got Blender models on 2026-12-19, and their building models are procedural placeholders until the building art pass), enemy start levels and the strongest-spawner start floor, the first market's relic price, elite element cap, and the run numbers in `docs/run-layer.md`.

Still undecided (ask, never fill in): all real numbers (the paths' numbers, how much a path grows per level, the six new spawners' stats); whether head starts on the same building should stack (the demo stacks them, a placeholder); what happens if a player starts a round without picking a pending path (the demo leaves it unpicked, with a reminder); review of the 36 buildings; grid starting size and growth (bases are bigger since 2026-12-18; the demo's 7×7, centre 5×5, 2 a round are placeholders); the sell refund percentage; how many elite and shop nodes a run has; commanders, battlefield modifiers, difficulty tiers and boss mechanics in detail; art proportions, element colour palettes and the camera angle.

## First step

Read `docs/design-decisions.md` and `docs/playtests.md`, then ask him one question: what he wants to work on.
