# Run history: past runs and lifetime stats

Run history is the screen on the title screen that lists past runs and lifetime totals. It was first called the Chronicle; the owner renamed it Run history, and players only see that name. The code file and the save file keep the old word so saved records carry over. Nothing here is a design decision: what it records and shows can change.

- Godot: `godot/ui/core/chronicle.gd` keeps the same records in `user://chronicle.json`, called by `main.gd` as a run goes on.
- Test: `godot/ui/tests/ui_run_test.gd` plays runs through the screens and checks that the records add up.
- Storage: `user://chronicle.json`, one JSON object.

## Data format (version 1)

Plain JSON with `snake_case` keys, read with `JSON.parse_string()`. Every number is a whole number (Godot's JSON reader gives them back as floats: cast with `int()`). Times are UTC ISO 8601 strings. Building ids are the base ids from `godot/data/game_data.json` (`h_fire`), never the run's variant ids (`h_fire#-#Humans#Fire`); `head_start` is how many levels higher the building starts battles: from upgrades before 2026-12-24, and since then only in an Endless run, from upgrading a Perfect one.

```
{
  "format": "tugofwar.chronicle",   // always this
  "version": 1,                     // bump when a field changes meaning; add fields freely without a bump
  "runs":   [RunRecord],            // finished runs, newest first, at most 100
  "active": RunRecord | null,       // the run in progress (result "in_progress")
  "totals": Totals                  // lifetime, never trimmed
}
```

### RunRecord

| Field | Type | Meaning |
|---|---|---|
| `id` | string | `run-<seed>-<start ms>`. Stable: other systems (Echoes, Steam) can point at a run with it. |
| `seed` | int | The run's map seed (`Run.newRun(seed)`). |
| `mode` | string | `solo`: co-op runs are not recorded. |
| `players` | int | 1 |
| `tier` | int | The difficulty tier, 0 for the normal game (added 2026-12-22; missing in older records means 0). |
| `endless` | bool | An Endless run (added 2026-12-25; missing in older records means false). See "Endless runs". |
| `won` | bool | True when the run was won and then went on in Endless (added 2026-12-31). |
| `commander` | string | The id of the commander who led it (added 2026-12-23; `""` or missing: none). |
| `partial` | bool | True when the run started before Run history was recording it. |
| `started_at`, `ended_at` | string | ISO time; `ended_at` is `""` until the run ends. |
| `play_seconds` | int | Seconds with the run open. |
| `result` | string | `in_progress`, `won`, `lost`, or `abandoned` (a new run was started over it). |
| `end_reason` | string | `boss_won`, `boss_lost`, `no_lives`, `new_run`, or `""`. |
| `floor_reached`, `floors_total` | int | Highest floor visited (1-based) and the map's floor count. "How far". An Endless run's floors count on from map to map, and its `floors_total` is 0: there is no last one. |
| `battles_won`, `battles_lost` | int | Normal, elite and both bosses' battles together. |
| `elites_won`, `elites_fought` | int | |
| `boss_fought` | bool | |
| `lives_left` | int | |
| `crowns_earned` | int | From `run.stats.crownsEarned`. |
| `relics` | [string] | Relic ids held at the end. |
| `kills`, `damage` | int | Your units' kills and all damage dealt (tower shots included) over the run's battles. |
| `tower_upgrades` | int | In-battle tower upgrades bought, summed over battles. |
| `overtime_battles` | int | Battles that reached overtime (`CFG.overtimeFrom`). |
| `build` | `{faction, element}` | The faction and element with the most buildings in the pool. "Build used". Aether counts for itself (until 2026-12-30 it was left out). |
| `pool` | [`{building, head_start, faction, element, rank}`] | The pool at the last battle or the end (`head_start`: how many levels higher it starts battles, 0 for none; a commander's levels, like Ser Odrane's, are not in it; tags after tag changes; `rank`: its roll, 0 Bad to 6 Perfect, added 2027-01-02). Records made before 2026-12-19 have `version` (`""`, `A` or `B`, the removed run upgrades) instead. |
| `buildings` | `{id: {brought, kills, damage, best_level}}` | Per building over the run. |
| `battles` | [BattleRecord] | In order. |

### BattleRecord

| Field | Type | Meaning |
|---|---|---|
| `floor` | int | 1-based; counted on over an Endless run's maps. |
| `type` | string | `battle`, `elite`, `midboss` or `boss`. |
| `enemy` | string | The enemy's name. |
| `won`, `quit`, `reloaded` | bool | `quit`: the player quit (counts as a loss). `reloaded`: the game was closed mid-battle and the run continued, so no stats. |
| `rounds` | int | Round the battle ended in; 0 when unknown. |
| `kills`, `damage` | int | As above, for this battle. |
| `tower_life_left` | int | Your tower's life at the end, percent of its maximum. |
| `tower_upgrades` | int | Tower upgrades bought in this battle. |
| `overtime` | bool | Reached overtime. |
| `loadout` | [string] | Building ids brought. |
| `best_building` | string | The building that dealt the most damage, or `""`. |
| `per_building` | `{id: {kills, damage, best_level}}` | |
| `base`, `used` | int | Buildings in your base at the end, and all that fought, sold ones too. This row and the next are what achievements go by (`Chronicle.facts()`), added 2027-01-02. |
| `bonus`, `mine`, `air`, `unique`, `full`, `giant`, `dare`, `twists` | | Your highest faction or element bonus (0, 2, 4, 6), the gold mine's level, only flyers, a Unique in the base, tower at full health, the Sleeping Giant on your side, the challenge's id or `""`, the battle twists' ids. |

### Totals

Run counts: `runs_started`, `runs_won`, `runs_lost`, `runs_abandoned`. Battles: `battles_won`, `battles_lost`, `battles_quit`, `elites_won`, `bosses_beaten` (last bosses; the mid-run boss is only among the battles, by its `type`). Sums: `kills`, `damage`, `crowns_earned`, `relics_found`, `tower_upgrades`, `play_seconds`. Battle counts, `kills`, `damage` and `tower_upgrades` go in after each battle; `crowns_earned`, `relics_found`, `play_seconds` and `best_floor` go in when a run ends, so add `active` on top to show a live figure (the Run history screen does). Bests: `best_floor`, `fastest_win_seconds` (0 = no win yet), `win_streak` (current), `best_win_streak`, `max_building_level`. Feats: `flawless_wins` (won with all 3 lives), `top_tier_won` (the highest difficulty tier won on, 0 for none), `overtime_wins` (battles won in overtime), `comeback_wins` (battles won with your tower at 10% life or less). Breakdowns: `commanders` (`{id: {won, top_tier}}`; `godot/ui/core/progress.gd` reads it), `wins_by_faction` and `wins_by_element` (`{tag: runs won}`, by the run's `build`), `endless` (`{id: {runs, floor, won, seed}}`: for each commander the Endless runs that ended and the best one's floor, battles won and seed; `progress.gd` reads it), and `buildings` (`{id: {brought, wins_with, kills, damage, runs}}`).

The achievements (`achievements.md`) go by these records and totals.

## Endless runs

An Endless run can only end one way, so it is no run lost: its `result` is `lost` (or `abandoned`) and its `end_reason` `no_lives` (or `new_run`), but it stays out of `runs_won`, `runs_lost`, `runs_abandoned`, the win streaks and `best_floor`. It counts in `runs_started`, and its battles, kills, crowns and time count like any other's. Each last boss beaten in it adds one to `bosses_beaten`. The best floors that the Commander screen shows are `progress.gd`'s own, noted as a run goes on; `totals.endless` is what they are read back from when that file is lost.

A run that was won and then went on in Endless is one record. It is counted as won when the boss falls; going on opens it again (`go_on`: `endless` and `won` are true, `counted` holds the crowns, relics and seconds the totals have already), and when it ends its `result` is `won` again, whatever ended it, and only what came since is added. Its floor counts in `totals.endless`.

## Known limits

- Kills count only kills by units of buildings still standing when the battle ends; a sold building's kills are lost, and tower shots credit no kills (that is how `sim.gd` counts them).
- Records live on one device: in `user://chronicle.json`. The Clear history button on the screen deletes them (it asks first), but not the achievements.
- A run started before this was added is recorded from its next battle, marked `partial`.
