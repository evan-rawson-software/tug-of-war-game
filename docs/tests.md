# Tests

`godot/tests/all.gd` runs every headless test, several at a time. Each file's header says what it checks.

| When | Command | Runs |
|---|---|---|
| While you work | `-- quick` (1 to 2 minutes) | The tests of the areas you changed (`AREAS` in `all.gd`) and four that always run |
| Before a change goes in | nothing (10 minutes) | Every test, without the rare parts of the areas you didn't touch |
| Before a build | `-- build` (about 20 minutes) | Everything |
| Looking into one thing | `-- words` | The tests with these words in their names, whole |

## Why they were slow

On 2026-12-26 Evan asked whether the tests are worth the time they take. A full run took 17 minutes for 123 jobs on 4 cores. Most of that bought nothing:

- **A frame limit.** Without a screen Godot makes 145 frames a second at most, and tests that wait for frames slept through most of their time. `all.gd` now starts them with `--fixed-fps 60`: frames come as fast as the computer makes them, and each counts as a sixtieth of a second. So a timer in a test counts frames. What the game times by the clock on the wall (a double press, a mouse at rest, saves sorted by the second) needs `Test.by_the_clock(seconds)`.
- **Copies that meet over the network** go by the wall clock and can't have that. They sleep half a millisecond a frame instead, except in `coop_ui_test`, which counts frames.
- **The battle behind the main menu** was built and drawn in every test that passes the title. It stays away without a screen (`Stage.menu_battle`). `menu_battle_test` and `splash_test` switch it on.
- **The same thing again.** Many tests played far more seeds, sizes or battles than they needed to meet every case they ask for.

## Writing one

- Extend `godot/tests/test.gd` where you can: it gives `ok(what, words)`, `args` and the exit code.
- Take the fewest seeds that still meet every case, and have the test fail when a case was never met.
- A test takes a port only of its own (`grep -rn "port" godot/*/tests`), since they run side by side.
- Put a slow part that seldom finds anything into `RARE`, and a new test into its area in `AREAS`.

## What must stay

These are the only guards of something players would lose for good or can't see going wrong. Make them faster, but don't drop them:

- **Saved runs:** `coop_save_test`, `coop_save_ui_test`, `coop_resume_test`, and the old saves in `run_test`, `deck_test` and `endless_progress_test`.
- **Co-op copies in step:** `coop_net_test`, `coop_missing_test`, `tower_aim_net_test`, `tower_picks_net_test`, `wave_net_test`, `speed_vote_test`.
- **Echoes:** `echoes_test` (they replay the same) and `echo_proof_test` (cheated ones are caught).

## Dropped or cut down (2026-12-26)

No test file was dropped: each one guards something no other does. These repeats went, and are in git's history before that day:

| What | Why |
|---|---|
| `coop_net_test`: 2 players, seed 505 | The same as seed 111, which also plays again |
| `coop_net_test`: 4 lives in the long battles, now 2 or 3 | Each scenario still passes the point it is about |
| `coop_missing_test`: missing in a battle, team of 4 | Teams of 2 and 3 take the same path, and `coop_net_test` has 4 players dropping out |
| `coop_ui_test`: 3 players with stand-in battles | 2 with real battles and 4 with stand-ins play the same screens |
| `coop_test`: whole runs for every size | Real battles for 2 and 3, stand-in battles for 4; the vote's roll is drawn 1,200 times, not 3,000 |
| `battles_test`, `run_test`, `uniques_test`, `steam_offline_test`, `events_test`, `endless_test`, `deck_test`, `lands_test`, `riven_test`, `unit_motion_test`, `strips_test`, `empty_lane_test`, `coop_save_test`, `tower_aim_net_test`: a third to two thirds of their seeds | The rest met every case already |
| `twists_test`: both copies played to the end | Compared after every round up to the 9th; one goes on |
| `echo_proof_test`: every Echo of each honest run proved | The first and the last; a run's Echoes are all made the same way |
| `bonus_card_test`: every sheet in every window | Every sheet in one window, the 40 tallest in the others |
| `relic_cards_test`, `team_counts_test`, `build_box_test`, `roll_word_test`, `minimap_test`, `picking_test`: some window sizes, text sizes and a second board | The largest and the tightest stay |

Only before a build, or when their area changed (`RARE`): battles at the real clock's speed, a second team of four over the network, the training Echoes' other three quarters, honest Echoes of six commanders, Echoes over a stand-in for Steam, three more whole runs through the screens, and the checks of every unit and building model file.
