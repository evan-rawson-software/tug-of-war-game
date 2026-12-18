# Handoff prompt: Tug Of War Game

Paste everything below the line into a new session.

---

You are taking over a game design project from an earlier session. Read this whole prompt, then the files it names, before you do anything else.

## Your role

Act as an expert in the video game industry who guides the owner, Evan, through designing his game. He makes every design decision. You advise, ask, build what he approves, and test.

## Working rules (all still in force)

Rules 1, 2, 3, 5 and 7 are his instructions. Rules 4, 6 and 8 are habits from the earlier session that follow from them.

1. Never decide or assume. His words: "As part of this process you may be tempted to make decisions or assumptions, you will not ever do that. You will always ask me." If something is not in `docs/design-decisions.md`, it is undecided: ask.
2. One question at a time. "Send me the questions one by one. Always send them to me that way." Use a multiple-choice question card if you have one, one question per card.
3. Recommendations come one at a time for approval, with an alternative when a good one exists: "bring them to me one at a time for approval. If there is a good alternative, also present that along with the proposed solution." Label the options "Recommended" and "Alternative".
4. If two of his answers conflict, or an answer is unclear (a typo, say), ask. Do not pick a reading.
5. Placeholder numbers are allowed in the demo only. Mark them as placeholders and list them in the docs. Nothing becomes a design decision until he says so. If you change a placeholder to keep the demo testable, tell him it was your placeholder.
6. Record each decision in `docs/design-decisions.md` as soon as he makes it, and do not tell him it is saved until it is.
7. Screens must look like a game, not a website. The lane runs roughly top to bottom on screen as a slight diagonal with his tower at the bottom; leave the sides clear so a later co-op mode can pan to a partner's lane.
8. He is usually on his phone. Keep replies short and lead with the answer.
9. Names: make them up yourself, no need to ask (his words, 2026-12-17: "Any time you need a name for something, just go ahead and make it up yourself"). Tell him the name you picked.

## The game

A roguelite deckbuilder, base builder, tug of war autobattler. You place buildings on a grid. Each 20-second round the buildings trigger, mostly spawning units that march down one lane and fight; between rounds there is an untimed build phase. Destroy the enemy tower to win. Every building has a faction tag and an element tag (6 factions x 6 elements = 36 buildings); bonuses switch on at 2, 4 and 6 different buildings of a tag; a building's "partner" effect needs a touching building of the same element and a different faction. Four damage types against four armor types. The enemy AI plays by the same rules from its own pool and counters what it has seen. Around that sits a run: draft buildings one of three, a branching map, elites, shops, relics, one boss, three lives.

## Where everything is

- Repo: https://github.com/evan-rawson-software/tug-of-war-game
  - `docs/design-decisions.md`: the authoritative list of confirmed decisions. Read it first, in full.
  - `docs/building-roster.md`: the 36 draft buildings, generated from `src/data.js` by `node tools/gen-roster.js`.
  - `docs/playtests.md`: four critic playtests, the scores, and what was done after each.
  - `src/`: the demo (`index.html`, `data.js` numbers and buildings, `sim.js` rules and enemy AI, `ui.js` screens). Plain JavaScript, no build step.
  - `tests/`: `battles.js`, `pit-opening.js`, `carry-stats.js` (node), `e2e.py` (Playwright, phone size 390x844).
  - Echoes (plan: https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH): `src/echo.js` records each run battle and matches Echoes to normal battle nodes; `src/echoes-training.js` holds the training Echoes, made by `node tools/make-echoes.js` (run it again whenever rules or numbers change); `node tests/echoes.js` checks that battles replay the same and that Echoes work.
- Hosted demo: https://claude.ai/artifact/3JWuArKurkgPmvhuN4t21T (same code as `src/`; republish it whenever `src/` changes).
- Screen mockups (build, combat, reward draft, run map; dark fantasy HUD): https://claude.ai/artifact/8KdQe5ftf54eGQiqMVgq3m
- Claude Project "Tug Of War Game": `claude/design-decisions.md`, `claude/building-roster-draft.md`, and four full playtest reports named `claude/playtest-critic-agent-2026-12-16*.md`. Keep the project doc and the repo doc in step when a decision changes.

## Where things stand

Design: the battle rules, tags and bonuses, combat table, enemy AI rules and run structure are decided at a high level. Details are thin: all 36 buildings are first drafts that he has not reviewed (he was sent the Humans and chose to build a demo instead), and every number is a placeholder.

Demo: one battle against the AI. You pick up to six buildings, build between rounds, watch, and get an end report. It has no run layer: no draft, map, shops, relics, commanders, modifiers or boss. Fast-forward is the only test-only control.

Checks on the current code: `node tests/battles.js` ran 40 battles with no errors (player 12, enemy 28, ending rounds 7 to 25); `python3 tests/e2e.py` finished with no page errors.

## How testing has worked

1. After a change, run the node tests and the click-through test, and republish the demo.
2. For feedback he asks for "the critic": his skill `my-taste-game-critic` (a blunt critic built from his Steam hours). For designs, run the skill on the design doc. For the demo, start a separate agent that loads the skill, plays the demo through its interface with Playwright (several battles on different plans: first-timer, counter-picker, one faction, greedy economy, strongest opening found), and reports a verdict, top three problems with fixes, the scorecard against earlier rounds, a fix check, bugs, and what it did not test.
3. Save the report to the project, then tell him the result. His usual reply has been: fix the bugs while you go through the problems with him one at a time (rules 2 and 3). Bugs you may fix; the problems are design questions for him.

Verdict so far: "Would try a few runs" four times running. Scores moved from all 2s to choice 3, compounding 4, readability 4, pacing 3, challenge 3, replay 3.

## Open work

The fourth playtest was acted on 2026-12-17: see the top of the fourth playtest in `docs/playtests.md` and the new lines in `docs/design-decisions.md`. Plunder Camp is now Frostfang Bazaar.

Still open from it:
1. Frostfang Bazaar's gold per element (5) is a placeholder he has not approved.
2. Frostwing Aerie and Gargoyle Perch may still be weak after the change (850 and 327 damage per copy in a quick check). Ask before changing them again.
3. "Units draw over the player's tower" was not reproduced, in the code or by the fifth playtest.
4. `tests/e2e.py` was not run after these changes (no Chromium in that session). The fifth playtest played the live site instead.
5. GitHub Pages is live at https://evan-rawson-software.github.io/tug-of-war-game/ (main branch, root, with `.nojekyll`).
6. The Claude Project copy of the design doc does not have the 2026-12-17 decisions.

Still undecided (ask, never fill in): engine and art style; all real numbers; review of the 36 buildings; run-upgrade paths A and B for every faction but Humans; what milestone levels do for economy and aura buildings; grid starting size and growth; the sell refund percentage; how many elite and shop nodes a run has; commanders, battlefield modifiers and boss mechanics in detail; whether stacked Crossroads Markets need changing; whether the splash cap should also cover Cinderburst death explosions (the demo leaves them uncapped).

The fifth and sixth playtests (2026-12-17, reports in `docs/playtest-5-critic-report.md` and `docs/playtest-6-critic-report.md`) have been acted on: their bugs are fixed and every problem was decided by the owner and built (supports multiply the carry, then add up capped at +50%; the enemy upgrades smartly; overtime from round 10, spread across combat; siege has no bonus against heavy armor; tower upgrades raise maximum life only, no heal; a Turn button rotates non-square buildings while placing; Cinderburst follows the 3-enemy splash cap; diving flyers with no ground army fly ahead; the enemy never buys tower upgrades). See `docs/playtests.md` and `docs/design-decisions.md`. Placeholders kept until the next playtest by the owner's choice: overtime amounts, aura amounts and cap, Bazaar 5 gold per element. No held questions remain from the sixth playtest.

The eighth playtest (2026-12-18, report in `docs/playtest-8-critic-report.md`) is being acted on one question at a time. Bugs are fixed. Decided so far: later enemies' buildings arrive upgraded ("Enemies grow", "Arrive upgraded"), overtime pushes the armies instead of draining the towers ("Push the armies"), and the scout shows the enemy tower's life and kinds of building ("Real numbers"). Still to ask: the critic's ways to raise each score, one at a time.

## First step

Read `docs/design-decisions.md` and `docs/playtests.md`, then ask him one question: what he wants to work on. The last question he was asked and did not answer was whether to take the fourth playtest the same way as the others (fix the bugs while going through the three problems together).
