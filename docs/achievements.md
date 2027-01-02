# Achievements

Evan, 2027-01-01: "Steam achievements". The list, names and pictures are Claude's (his rule on names); he can have any changed.

- **The list:** `godot/data/achievements.json`, in the order the game shows: `id` (Steam's API name), `name`, `text`, and `hidden` for one that says nothing until it is earned.
- **When each is earned:** `godot/ui/core/achievements.gd`. `of_battle()` and `of_run()` read Run history's records (`chronicle.md`), so a run alone, a co-op run and one from before there were achievements go by the same rules. In co-op every player's copy looks at their own base, deck and commander; the tower is the team's.
- **What the player sees:** a note at the top for five seconds (`achievement_note.gd`), only where Steam doesn't show its own, and the page Achievements in Run history.
- **Tests:** `godot/tests/achievements_test.gd` (every rule, files, Steam), `godot/ui/tests/achievements_ui_test.gd` (notes and page), and the real co-op battles of `coop_ui_test.gd`.

## What was kept to

- At most 100: a new game may have no more until Valve has vetted it ([Valve](https://partner.steamgames.com/doc/features/achievements/ach_guide)).
- A few that everyone gets, most for playing in another way, a few hard ones. None for grinding, for luck alone, or that needs a friend to lose.
- None for what hidden Echoes do.
- No API name begins with `ACH_`: Valve's test app has some of those, and would take ours for its own.

Each of 120 runs of the usual test player (2027-01-01, rules version 89, 23% of them won) was looked at by itself: First Step in 83% of them, Punching Up 54, Halfway There 32, Not Another Step 23, Stronger Together 22, Less Is More 22, Big Friend 18, Picture Perfect 16, Not a Scratch 12, Challenge Accepted 10, Living Legend 6, By a Thread 6, One of a Kind 4, All In 3, Short Work 3, Flawless 2.

Since runs start with a small base that grows (rules version 94), 48 more runs, a third of them won: Urban Sprawl in 17% of them, Less Is More 31, Big Friend 31, Living Legend 17, Not a Scratch 17. The numbers were left as they are.
It never tried for Gold Rush (its mine stops at level 4), Air Superiority or Bare Walls. A deck of three flyers' buildings won 17 of 24 first battles, and nobody has tried the other two. Loop 2 came in 4 of 24 Endless runs, Loop 4 in none.

## Where they are kept

In `achievements.json`, in Steam Cloud and in `user://save/` (`SteamService` slot "achievements"), not in Run history, which the player can clear. It holds what was earned and when, the commanders and main factions runs were won with, and whose it is: on a computer with several Steam accounts nobody gets another's.
Steam is offered every one it lacks when the game starts and whenever one is earned (`SteamService.give_achievements`), so playing offline loses none. Valve's test app 480 refuses them all, and the game shows its own notes.

## Entering them on Steamworks

Evan's own step, once Valve has made his app and its App ID is in the game (`godot/steam/README.md`). One entry in Steamworks' achievements editor for each row below, then publish the changes, or players don't get them. The game needs no change for it.
Valve wants a name and a picture for every one before the release check passes. The pictures are in `godot/ui/achievements/`. `python3 tools/achievements/steamworks.py` writes this table again after a change.

<!-- table -->
| API name | Name | Description | Visibility | Achieved icon | Unachieved icon |
|---|---|---|---|---|---|
| FIRST_STEP | First Step | Win a battle. | Visible | FIRST_STEP.png | FIRST_STEP_locked.png |
| BEAT_ELITE | Punching Up | Beat an elite. | Visible | BEAT_ELITE.png | BEAT_ELITE_locked.png |
| BONUS_4 | Stronger Together | Win a battle with a bonus at 4. | Visible | BONUS_4.png | BONUS_4_locked.png |
| BEAT_MIDBOSS | Halfway There | Beat the mid-run boss. | Visible | BEAT_MIDBOSS.png | BEAT_MIDBOSS_locked.png |
| WIN_RUN | Not Another Step | Win a run. | Visible | WIN_RUN.png | WIN_RUN_locked.png |
| WIN_CHALLENGE | Challenge Accepted | Win a challenge. | Visible | WIN_CHALLENGE.png | WIN_CHALLENGE_locked.png |
| UNIQUE | One of a Kind | Win a battle with a Unique building in your base. | Visible | UNIQUE.png | UNIQUE_locked.png |
| PERFECT_ROLL | Picture Perfect | Have a Perfect building in your deck. | Visible | PERFECT_ROLL.png | PERFECT_ROLL_locked.png |
| BONUS_6 | All In | Win a battle with a bonus at 6. | Visible | BONUS_6.png | BONUS_6_locked.png |
| HERO_5 | Living Legend | Win a battle with a level 5 Hero. | Visible | HERO_5.png | HERO_5_locked.png |
| MINE_5 | Gold Rush | Win a battle with a level 5 gold mine. | Visible | MINE_5.png | MINE_5_locked.png |
| THREE_BUILDINGS | Less Is More | Beat an elite or a boss with only 3 buildings. | Visible | THREE_BUILDINGS.png | THREE_BUILDINGS_locked.png |
| WIDE_BASE | Urban Sprawl | Win a battle with 7 buildings in your base. | Visible | WIDE_BASE.png | WIDE_BASE_locked.png |
| ONLY_FLYERS | Air Superiority | Win a battle with only flyers. | Visible | ONLY_FLYERS.png | ONLY_FLYERS_locked.png |
| FULL_HEALTH | Not a Scratch | Beat a boss with your tower at full health. | Visible | FULL_HEALTH.png | FULL_HEALTH_locked.png |
| COMEBACK | By a Thread | Win a battle with your tower at 10% health or less. | Visible | COMEBACK.png | COMEBACK_locked.png |
| BEFORE_OVERTIME | Short Work | Beat an elite or a boss before overtime. | Visible | BEFORE_OVERTIME.png | BEFORE_OVERTIME_locked.png |
| GIANT_ALLY | Big Friend | Win a battle with the Sleeping Giant on your side. | Spoiler | GIANT_ALLY.png | GIANT_ALLY_locked.png |
| MANY_FACTIONS | Motley Crew | Win a run with 8 factions in your deck. | Visible | MANY_FACTIONS.png | MANY_FACTIONS_locked.png |
| NO_TOWER_UPGRADE | Bare Walls | Beat the last boss without upgrading your tower. | Visible | NO_TOWER_UPGRADE.png | NO_TOWER_UPGRADE_locked.png |
| FLAWLESS | Flawless | Win a run without losing a life. | Visible | FLAWLESS.png | FLAWLESS_locked.png |
| FACTIONS_5 | Friends in All Places | Win runs with 5 different main factions. | Visible | FACTIONS_5.png | FACTIONS_5_locked.png |
| COMMANDERS_3 | Change of Command | Win runs with 3 different commanders. | Visible | COMMANDERS_3.png | COMMANDERS_3_locked.png |
| COMMANDERS_ALL | High Command | Win a run with every commander. | Visible | COMMANDERS_ALL.png | COMMANDERS_ALL_locked.png |
| TIER_1 | Raising the Stakes | Win a run on Tier I or higher. | Visible | TIER_1.png | TIER_1_locked.png |
| TIER_5 | Top of the World | Win a run on Tier V. | Visible | TIER_5.png | TIER_5_locked.png |
| LOOP_2 | Once More Around | Reach Loop 2 in Endless. | Visible | LOOP_2.png | LOOP_2_locked.png |
| LOOP_4 | No End in Sight | Reach Loop 4 in Endless. | Visible | LOOP_4.png | LOOP_4_locked.png |
| COOP_BATTLE | Better Together | Win a co-op battle. | Visible | COOP_BATTLE.png | COOP_BATTLE_locked.png |
| COOP_RUN | United Front | Win a co-op run. | Visible | COOP_RUN.png | COOP_RUN_locked.png |
<!-- /table -->

**Never change or reuse an API name** once players have the game: what they earned hangs on it. Names, texts and pictures can change.

## A new one

1. Add it to `godot/data/achievements.json` and its rule to `of_battle()` or `of_run()`. What a battle has to tell for it goes into `Chronicle.facts()`.
2. Draw it: a function of its name in `tools/achievements/icons.py`, in the relics' look (`relic-icons.md`): one big object, flat colour in hard steps, a pen heavier below and to the right, light from the upper left. Run it, import, and set `mipmaps/generate=true` in the two new `.import` files.
3. Add its case to `achievements_test.gd`, run `steamworks.py`, and enter it on the site.
