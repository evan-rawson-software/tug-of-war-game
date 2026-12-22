# Balance pass 1 (2026-12-18)

> A dated record. Later passes and decisions changed most of what it measured (levels, economy buildings, partners, shapes, the new spawners), and some names: the Dawn Cannon building is now the Dawnfire Battery. Today's numbers are in `docs/building-roster.md`.

Measured with the smart bot (2,000 runs baseline, 300 forced runs per building, 400 runs per relic; scripts and raw output in the working folder, not the repo). Nothing changed yet: each proposed change goes to Evan one at a time.

## Baseline
- Run win rate 50% (±2). Reached the boss in 72% of runs; the boss caused 44% of lost runs.
- Battle wins by tier: early 76%, mid 85%, late 83%, elite 72%, boss 69%.
- Battles average 12.2 rounds; 91% reach overtime (round 8).

## Outliers and the tested changes
| Item | Problem | Recommended (measured) | Alternative (measured) |
|---|---|---|---|
| Dawn Cannon (d_light) | best carry: 76% forced runs vs 43% spawner average | cost 75 to 90 and damage 55 to 42: 63% | damage 55 to 36: 67% |
| Fallen Bastion (de_light) | the bot's carry in 55% of battles, 80% of the damage | unit health 260 to 210: 60% | cost 50 to 60: 63%, spreads the carry role most |
| Divine Shield / Dawn Prism | Dawn Prism +13 points, the only tag relic outside the noise | divineTime 1.5 to 0.5: Prism +5 over baseline | divineTime 0: Prism 45%, overshoots |
| Lone Banner | +14 points over baseline | extra units every 6 rounds instead of 3: +3 | every 5 rounds: +9 |
| Frostbreaker Hall (d_frost) | 19% forced; slowest melee unit (speed 4.5) | speed 6.5: 46% | speed 6 and health 320: 45% |
| Winterguard Keep (h_frost) | 18% forced, low-damage tank | 3 units a spawn: 23% (best found) | cost 80: 20% |

Not fixable with a number: Lattice Compass does nothing measurable; Moonwell is strong through its retrigger rule, not its cost.

## Structural findings
- 3×3 buildings can't be placed before round 8 unless the centre stays empty (7×7 board, centre 3×3, 3 tiles a round).
- A few stalemates: 13 of 15,959 battles lasted 45 rounds or more with neither tower touched.
- A Gargoyle-only base wins 57% alone by diving the tower.
