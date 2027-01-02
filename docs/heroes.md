# Hero buildings

Evan, 2026-12-29: "I want to create a set of new gold rarity buildings called hero buildings. These buildings only spawn a single unit and that unit has
abilities that unlock each level up to level 5." and "Make one per faction". 2026-12-30, to a lineup of eight with their abilities: "Build all 8". Kaelith and Nereza came with the Dragonkin and the Tidefolk (2026-12-31).

His: Gold, one unit, an ability at each level up to 5, one a faction. The heroes, their names, abilities, numbers and the rules below are Claude's.

- The data is `HERO_BUILDINGS` in `godot/data/game_data.json`; each ability `gives` traits. Rules that are the heroes' own are in `godot/sim/hero_abilities.gd` (Kaelith's and Nereza's in `godot/sim/dragon_tide.gd`),
  the rest are traits other units have too. What the screens say is in `godot/ui/core/heroes.gd`. `docs/building-roster.md` lists every ability.
- **He earns his levels** (Evan, 2027-01-02: "Hero units should not be able to be leveled up like other units by leveling the building. Hero units instead gain experience points over time
  as enemy units die around them. The experience points accumulate as level ups. When the Hero levels up they restore some hit points because they gain more max hp. After a Hero dies, it
  spawns again at the same experience level that it was at when it died, so heros will accumulate power over time in battle"). The rules are in `godot/sim/hero_xp.gd`. Claude's choices:
  - Every enemy that dies within 16 m of him counts (`heroXpR`, as far as the ranged heroes strike and a little more), whoever killed it, and his own kills from any distance.
  - An enemy is worth its bounty, so a better unit teaches him more, and a hero who comes late catches up on the bigger armies of later rounds. One without a bounty (a Skeleton, a free spawn) is
    worth `heroXpLeast`. Two heroes near the same enemy both get all of it.
  - Level 2 takes `heroXp`, and each level after it `heroXpStep` more than the last. There is no last level, but the 5th teaches the last ability.
  - A level comes in the middle of the fight: more health, and as much more of what he has left; more damage; the ability, at once.
  - It lasts for the battle, and the next one starts him over. Picking up his building, or selling and placing it again, takes nothing away.
  - His building's level is always his own, so what goes by a building's level goes by his: the bounty for him, Overclock. A head start counts as if he had earned it (Ser
    Odrane, The Oath of Three, a Perfect building in an Endless run). What makes upgrades cheaper, dearer or free does nothing for him. Balanced Scales doesn't look at him.
- **He comes back.** A hero who fell is back in the next round. One who still stands is healed and fights on from where he is.
  The shields he would arrive with (Beacon Relay's, Unbroken's, Shielded) come back too, never on top of what is left of them.
- **There is only one.** Whatever would send one more unit (War Drums, Moonwell, a relic) gives him 50% more health and damage instead, and never makes him weaker (Last Horn's half health isn't his). His building sold and placed again, he is the same hero. A run is offered each hero
  once, and nothing copies one (Pell, the Glass Duel's prize, the Casting Floor, Splitting, Fenja's taming).
  The Champion's Dais passes him by, for the strongest other building beside it (Evan, 2027-01-02: "Yes, skip heroes").
  Every text of an effect that spawns more units says so, in the same words: "(Heroes: +50% health and damage)" (Evan, 2027-01-02: "it isn't really mentioned as an exception on the
  effects that can cause multiple units to spawn"). `heroes_test.gd` plays each one out and reads its text. Enemies never have one, but for your own in the Glass Duel.
- **Widow's Lantern** brings him back as the hero he was, at once. What he can do once a round (Rebuild, Rebirth, Too angry to die, Kaelith's Wings) stays used up, and Kaelith's Dragon form goes on.
- **No upgrade paths.** The ability of level 4 takes that place.
- **He grows less with a level than others** (`CFG.heroGrow`), because each level brings an ability and costs no gold. (Until 2027-01-02 gold bought his levels, 35% cheaper than
  another building's: Evan, 2026-12-30, "Yes, cheaper levels".)
- **He stays where he stands when a round ends**, also the fragile ones. Walking back to the front line: "Not yet" (Evan, 2026-12-30).
- **They share the Gold places** in shops and rewards with the other Gold buildings, so Gold comes as often as before.
- **Elements.** Every faction but the Orcs had one element in which it only has an aura. Its hero has that element. The Orc's is Earth.

| Building | Hero | Role | Made for |
|---|---|---|---|
| The Masked House | Corvin Vale | Assassin | the enemy back line, one kill after another |
| The Storm Anvil | Brunna Thunderhand | Control | holding a crowd in place |
| The Elder Oak | Linnea Greenbough | Support | an army of strong units around her: alone she does little |
| Stonejaw Hall | Drogath Stonejaw | Fighter | long battles, when he gets the kills |
| The Rime Crypt | Morthen Coldgrave | Splash | groups that stand together |
| The Pyre Stage | Ixara Flamedancer | Glass cannon | damage, behind a front line that holds |
| Sunfeather Eyrie | Saela Sunfeather | Anti-air | flyers, and leading her own |
| The Gilded Vault | Aurum | Tank | standing in front: little damage |
| The Ember Throne | Kaelith Embermaw | Scaling | fighting on while hurt: he deals more damage the less health he has |
| The Drowned Gate | Nereza Deepcaller | Control | pulling the enemy back line apart, behind a front line that holds |

## Balance

A hero who isn't killed pays the enemy no bounty and keeps his place, so he snowballs: fixed battles say little about him. Tune heroes in whole runs
(`godot/bots/sims.gd` with `force=ID upgrade_to=ID`), a new seed for every run.

Since 2027-01-02, with levels from experience: solo Normal runs that start with the hero (`force=ID upgrade_to=ID tower=1 tower_from=2`, nobody leading), 40 for each
hero and a seed of its own for every run (within 15 points for one hero, 5 for all). "Before" had levels bought with gold, on the same maps. The numbers moved a little
after this for Drogath and Kaelith (up), Nereza and Ixara (down).

| Hero | Before | Now | Hero | Before | Now |
|---|---|---|---|---|---|
| Corvin Vale | 48% | 45% | Ixara Flamedancer | 35% | 52% |
| Brunna Thunderhand | 52% | 48% | Saela Sunfeather | 30% | 42% |
| Linnea Greenbough | 15% | 45% | Aurum | 38% | 48% |
| Drogath Stonejaw | 48% | 30% | Kaelith Embermaw | 75% | 38% |
| Morthen Coldgrave | 52% | 48% | Nereza Deepcaller | 50% | 55% |
| **All ten** | 44% | 45% | | | |

- A hero reaches level 2 in round 4 or 5, level 3 in round 6, level 4 in round 7 or 8 and level 5 in round 9, in the fights that last so long: 72% of them get to
  level 5, a third to level 7. A battle lasts 11 rounds.
- Before, gold took him to level 5 in about 80% of fights. That gold (most of an income for several rounds) now goes to other buildings, so with his old numbers 82% of
  runs were won. He is weaker at first (between half and three quarters of his old health and damage, `HERO_BUILDINGS`) and a level adds a third of what it adds to other units: twice his first numbers at level 5, three times at level 7.
- He matters: with hardly any health and damage of his own (60 and 1) Aurum wins 2 of 40.
- Tried: `heroGrow` 0.35 with 0.75 of the old numbers 55% of 400, and 0.25 with the old numbers 62% of 100.
- Drogath and Kaelith have less than `tankHp` health now, so they no longer come onto the lane ahead of the others. Aurum and Brunna do.
- Two and three players, everyone with the same hero, usual test players, the same maps: two players won 36% of 361 battles before and 37% of 358 now (5 and 7 of 80 runs),
  three 30% of 122 and 31% of 123 (3 and 3 of 30 runs). Such players win few co-op runs since 2026-12-31; see `docs/run-layer.md`. Not measured with four.
- Ordinary solo runs, 15 for each of the ten commanders, where a hero only comes if one is offered and bought: 32% of 150 before and 33% now on the same maps (with the richer
  gold mine in both). A run in six used a hero and won 10 and 12 times of 26.

Older: solo Normal runs won when a run started with the building and had it upgraded between battles, 80 runs each, seeds 7500 to 7680 (2026-12-30; within 11 points
either way). Ordinary runs on maps of the same kind: 32% of 120. Other Gold buildings forced the same way: Wraithspire 42%, Winterguard Keep 25%, Stonebreaker Gate 12%, Furnace Works 5%.
Corvin 35%, Brunna 24%, Linnea 40%, Drogath 37%, Morthen 31%, Ixara 37%, Saela 39%, Aurum 32%.

With all eight on offer, solo Normal runs won 24% of 450 against 28% on the same maps without them: within chance. A hero was used in 15% of 900 runs, and those
runs won as often (47%) as runs that used another Gold building.
