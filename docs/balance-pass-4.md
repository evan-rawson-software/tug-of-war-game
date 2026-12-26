# Balance pass 4 (2026-12-22)

> A dated record. Later passes and decisions changed many of these numbers. Today's are in `docs/building-roster.md` and `docs/numbers.md`.

Evan: "When everything is done, do a balance pass and then have the critic play it." and, on upgrade prices, "Yes, twice as fast". He was asleep for the rest, so every other number here is Claude's pick for him to review. All of it comes from bot test runs; none of it has been seen on a screen.

## What changed

| Change | Now | Before |
|---|---|---|
| Upgrade prices (both sides) | each level costs 80% of the building's price more than the one before: 30, 70, 110, 150 on a 50-gold building | 40% more: 30, 50, 70, 90 |
| Nightblade Den | 3 Nightblades, 90 health, 12 damage | 2, 60, 9 |
| Barrow of Wights | Wight 160 health, 15 damage | 110, 10 |
| Cinder Crypt | Cinder Ghoul 190 health, 15 damage, 60 damage when it bursts | 130, 9, 30 |
| Grunt Warrens | Grunt 65 health, 9 damage | 45, 6 |
| Frostwing Aerie | 3 Frostwings | 2 |
| Winterguard Keep | Winterguard Knight 440 health, 26 damage | 320, 12 |
| Runecaster's Vault | Runecaster 120 health, 24 damage | 150, 30 |
| Wraithspire | Wraith 90 health, 10 damage | 120, 14 |
| Stormbow Lodge | Stormbow 7 damage | 9 |
| Automata enemies | place each building once, like every enemy | brought a second copy of their cheapest Automata spawner |
| Last battle before the boss | the enemy's strongest spawner arrives one level up (`peakFrom` 13) | only the boss's did (14) |
| Boss rules | Swarm Lord's extra units have 50% health; Last Stand deals 1.9x damage | 45%, 1.8x |

The enemy uses the same buildings, so it gets every building change too. Two of these touch earlier picks of Evan's: Stormbow Lodge ("Lighter pair", 9 damage) and "Ease the ramp" (the last two rows put a little of the old difficulty back).

Since then (later on 2026-12-22, after critic pass 13) early enemies got lighter and the bonuses at 4 stronger: see `docs/design-decisions.md`. Every number below is from before that.

## Whole runs

The ordinary test bot, same seeds. The goal is 45 to 50% of runs won.

| Version | Runs won | Battles where one building does half the damage or more | Buildings placed | Rounds |
|---|---|---|---|---|
| Before (old upgrade prices, 600 runs) | 47.5% ±4.0 | 86% | 3.9 | 11.9 |
| Upgrade prices only (1,000 runs) | 53.5% ±3.1 | 53% | 4.9 | 12.8 |
| Prices, buildings and single Automata copies (1,000 runs) | 50.3% ±3.1 | 50% | 4.9 | 13.2 |
| **Everything (1,000 runs)** | **47.8% ±3.1** | **49%** | **4.9** | **13.2** |

Battles won with everything in: early 63%, mid 82%, late 88%, elites 68%, The Iron Regent 65%, the boss 72%. The opening fights are still the hardest part of a run for the bot, and the late ones the easiest.

Three of about 9,000 battles in the last row never ended (stopped at 60 rounds). That was already so before this pass.

**Automata enemies:** the bot beats enemies with Automata buildings in 71.2% of battles with their second copy (2,042 battles) and 71.5% without it (1,176).

## Every building as the main one

The building is in every deck with an average roll, gets every head start and leads the bot's spending. 200 runs each, so give or take about 7 points. "Before" already has the new upgrade prices. Only the nine changed buildings were measured again; "after" has every building change in but not the last two rows of the first table, and the bot buys as it did before.

**Bronze spawners** (average 53%, 56% with the changed ones)

| Building | Before | After |
|---|---|---|
| Runecaster's Vault | 77.5% | **60.5%** |
| Burrowback Sett | 69.0% |  |
| Pikeyard | 68.0% |  |
| Sunfire Circle | 66.0% |  |
| Imp Warren | 64.5% |  |
| Frostbreaker Hall | 60.5% |  |
| Ember Range | 60.5% |  |
| Ironhide Stockade | 60.5% |  |
| Frostfang Kennels | 59.5% |  |
| Duskpanther Thicket | 58.5% |  |
| Coldsteel Press | 58.0% |  |
| Pale Sanctum | 56.5% |  |
| Fallen Bastion | 55.0% |  |
| Gargoyle Perch | 52.0% |  |
| Thunderhoof Stables | 51.0% |  |
| Cobble Mill | 49.5% |  |
| Cinderfox Burrow | 46.0% |  |
| Frostwing Aerie | 37.0% | **45.5%** |
| Grunt Warrens | 32.5% | **42.5%** |
| Cinder Crypt | 27.5% | **49.5%** |
| Barrow of Wights | 27.5% | **43.5%** |
| Nightblade Den | 26.5% | **52.0%** |

**Silver spawners** (average 77%, 76% with the changed ones)

| Building | Before | After |
|---|---|---|
| Stormbow Lodge | 92.5% | **88.5%** |
| Boneyard | 84.5% |  |
| Dawnfire Battery | 82.0% |  |
| Headhunter Camp | 82.0% |  |
| Rimefiend Gallery | 79.5% |  |
| Mirrorworks | 75.5% |  |
| Chapter of Dawn | 74.0% |  |
| Wyvern Roost | 72.0% |  |
| Flamecaster Foundry | 71.5% |  |
| Sparkwright Shop | 68.5% |  |
| Stormcrow Rookery | 62.0% |  |

**Gold spawners** (average 72%, 75% with the changed ones)

| Building | Before | After |
|---|---|---|
| Wraithspire | 94.0% | **75.5%** |
| Tempest Throne | 85.5% |  |
| Rimehorn Pasture | 81.0% |  |
| Doomflinger Pit | 76.0% |  |
| Stonebreaker Gate | 71.5% |  |
| Furnace Works | 65.5% |  |
| Winterguard Keep | 31.5% | **70.5%** |

**Auras** (average 58%)

| Building | Before | After |
|---|---|---|
| Sunmane Rock | 69.5% |  |
| Beacon Relay | 63.0% |  |
| Moonwell | 61.0% |  |
| Lightning Rod | 60.5% |  |
| Spymaster's Lodge | 57.5% |  |
| Bone Chill Obelisk | 56.5% |  |
| Heartwood Grove | 51.0% |  |
| Brimstone Altar | 43.5% |  |

## Good to know

- **The test bot overspends on a buffed building.** It buys by raw health and damage, so a buffed weak building looks like a bargain and it pours gold in. That made earlier buffs look harmful. Changes are measured with the bot buying as it did before (`VIEW`, or `SPLIT` with `SIDES=pe`, in the harness). When it does chase the buffs, Nightblade Den wins 45%, Barrow of Wights 39% and Grunt Warrens 38%.
- **Silver still beats Gold** as the main building, though a Gold costs more. Levels are dearer now, which favours strong units at level 1.
- **Dwarf enemies are the toughest**: the bot won 60% of battles against them and 71 to 83% against the rest (measured before the building changes). Their upgrades cost 30% less, which counts for more now.
- It was measured with `h8.js` (project files, `tug-of-war/balance-harness-latest/harness/`), which ran on the browser demo's rules files. `godot/bots/sims.gd` now plays such runs in Godot (49.3% won of 1,000, seeds 1 to 1000, the number to compare with from here on; it breaks ties on the map a little differently, so it isn't the same 1,000 runs): `force=ID head_to=ID` for one building, `strong=true` for the better bot, and `patch=` changes numbers with the bot buying as before the change.
