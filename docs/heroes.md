# Hero buildings

Evan, 2026-12-29: "I want to create a set of new gold rarity buildings called hero buildings. These buildings only spawn a single unit and that unit has
abilities that unlock each level up to level 5." and "Make one per faction". 2026-12-30, to a lineup of eight with their abilities: "Build all 8". Kaelith and Nereza came with the Dragonkin and the Tidefolk (2026-12-31).

His: Gold, one unit, an ability at each level up to 5, one a faction. The heroes, their names, abilities, numbers and the rules below are Claude's.

- The data is `HERO_BUILDINGS` in `godot/data/game_data.json`; each ability `gives` traits. Rules that are the heroes' own are in `godot/sim/hero_abilities.gd` (Kaelith's and Nereza's in `godot/sim/dragon_tide.gd`),
  the rest are traits other units have too. What the screens say is in `godot/ui/core/heroes.gd`. `docs/building-roster.md` lists every ability.
- **He comes back.** A hero who fell is back in the next round. One who still stands is healed, learns what his building has learnt since, and fights on from where he is.
  The shields he would arrive with (Beacon Relay's, Unbroken's, Shielded) come back too, never on top of what is left of them.
- **There is only one.** Whatever would send one more unit (War Drums, Moonwell, a relic) gives him 50% more health and damage instead, and never makes him weaker (Last Horn's half health isn't his). His building sold and placed again, he is the same hero. A run is offered each hero
  once, and nothing copies one (Pell, the Glass Duel's prize, the Casting Floor, Splitting, Fenja's taming).
  The Champion's Dais passes him by, for the strongest other building beside it (Evan, 2027-01-02: "Yes, skip heroes").
  Every text of an effect that spawns more units says so, in the same words: "(Heroes: +50% health and damage)" (Evan, 2027-01-02: "it isn't really mentioned as an exception on the
  effects that can cause multiple units to spawn"). `heroes_test.gd` plays each one out and reads its text. Enemies never have one, but for your own in the Glass Duel.
- **Widow's Lantern** brings him back as the hero he was, at once. What he can do once a round (Rebuild, Rebirth, Too angry to die, Kaelith's Wings) stays used up, and Kaelith's Dragon form goes on.
- **No upgrade paths.** The ability of level 4 takes that place.
- **He grows less with a level than others** (`CFG.heroGrow`), because each level brings an ability. With the full growth, runs that started with a hero won about 80%.
- **His levels cost less than others'** (`CFG.heroUp`, 35% less; Evan, 2026-12-30, on critic pass 27's third suggestion: "Yes, cheaper levels"), so that players see the abilities each
  level brings. In critic pass 27's hand runs nobody who had to find a hero got him past level 3. For it he grows a little less with each level (`heroGrow` 0.4, was 0.55). 160 runs that begin
  with a hero, the same maps before and after: level 5 in 83% of fights (68%), in round 8.3 (10.1), and 43% of runs won (38%, within chance). Ordinary solo runs: 24.4% of 270 won, 24.1% on the
  same maps before.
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

Kaelith and Nereza are not in these numbers yet.

Solo Normal runs won when a run starts with the building and has it upgraded between battles, 80 runs each, seeds 7500 to 7680 (2026-12-30; within 11 points either way).
Ordinary runs on maps of the same kind: 32% of 120. Other Gold buildings forced the same way: Wraithspire 42%, Winterguard Keep 25%, Stonebreaker Gate 12%, Furnace Works 5%.

| Hero | Won | Hero | Won |
|---|---|---|---|
| Corvin Vale | 35% | Morthen Coldgrave | 31% |
| Brunna Thunderhand | 24%, then a little stronger | Ixara Flamedancer | 37% |
| Linnea Greenbough | 40%, then a little weaker | Saela Sunfeather | 39% |
| Drogath Stonejaw | 37% | Aurum | 32% |

The test player rates every hero the same (`ValueBot.power`), since half of what they are is what they learn.

With all eight on offer, solo Normal runs won 24% of 450 against 28% on the same maps without them: within chance. A hero was used in 15% of 900 runs, and those
runs won as often (47%) as runs that used another Gold building.
