# Word list for everything players read

Evan, 2026-12-24: "Readability is important. Some of the help text, event text, etc is confusing and sometimes uses wording that is
not commonly used in games like this. Being intuitive is important because I don't like very much text in my games."

One word for one thing, on every screen. The words are the ones Slay the Spire, Teamfight Tactics, Legion TD 2 and Backpack Battles
use. `docs/screen-rules.md` still holds; this page is about the words themselves.

## How to write a line

1. **Effect first, with its number.** "+35% damage, −20% health", not "Units strike harder but are frailer".
2. **Say who gets it.** "Fire units: ..." or "All your units: ...", never just "units" when only some get it.
3. **One short sentence, two at most.** An ability, a path, a relic, a twist or an event's side fits in about 60 characters.
4. **No flavour in a rule.** The name carries the flavour ("The Burning Hourglass"); the line under it is only the rule.
5. **Figures and symbols:** `3`, `×2 damage`, `+20%`, `−20%`, `6s`, `max 5`. Not "three", "double", "a twelfth", "6 seconds".
6. **Cut what the icon, the picture, the colour or the title already says.** No "in reach", "m", "of the battle" unless it changes a choice.
7. **Every number is the game's own.** `godot/tests/cards_test.gd` compares texts with the rules: add new texts to it.

## The game's name

**Not Another Step** (Evan, 2026-12-30), with those capitals, everywhere players see it. Not "Tug Of War", its name before. "Tug of war" in small letters may still say how it plays.

## The words

| Use | For | Not |
|---|---|---|
| health | units' and towers' | life, HP, wounded |
| lives | the hearts of a run, only | |
| damage, attack speed, range, speed | stats | strength, stronger (say "+20% health and damage") |
| spawn | a building makes units each round | send, trigger, arrive, produce, bring |
| building | everything you place. If it matters that it makes units: "building that spawns units" | spawner |
| land | a piece of four tiles that your base grows by: bought at a market for the run, or in a build phase for the battle | plot, territory, expansion |
| tiles | how big a base, a building or a piece of land is | squares, cells, slots |
| adjacent | tiles that share a side | touching, next to, beside |
| units from adjacent buildings | who an aura helps | touching spawners' units |
| upgrade, level (`Lv 3`) | in battle | temper, strengthen, head start |
| reroll for better stats | an upgrade between battles. Where you pick it, the card shows the numbers: "182 → 247". The Oath of Three's says "Rerolls to Great or better", in its colour | starts at Lv 2, temper |
| starts battles at Lv 2 | Ser Odrane's buildings, and Perfect ones upgraded in an Endless run, only | arrives a level higher |
| unlock | a difficulty tier you can now pick | open |
| gold | earned and spent in a battle | |
| income | the gold a player gets every round, without bounties. `+650` beside the gold is enough | per round, salary |
| bounty | the gold a unit is worth to the other side when it dies, and a tower at 75%, 50% and 25% health. A tower's kill pays half. On screen the coin and the number do | reward, loot, kill gold |
| crowns | earned and spent on the map | |
| round, build phase, combat, battle, run | round = one build phase and one combat | fight (only as a button), wave (enemies come in rounds) |
| saved run, resume | a co-op run on the host's computer, and going on with it (Evan's word) | load |
| rejoin | going back into a co-op run that is being played | reconnect |
| disconnected, left | a player's connection is lost; a player went on purpose | timed out, dropped |
| the AI plays for Sam | the game takes a missing player's part (Evan's word) | bot, stand-in, autopilot |
| battle, market, event, Forge, reward | a place on the map, by what it is: "in the market", "before this event". For any of them: "the glowing icon", "where to go next" | stop, node, encounter |
| deck, copy, reroll, relic, elite, boss, event, market | as in other games | pool, dare, shop (except the starting shop) |
| challenge | an event with a harder battle and a prize | dare, bargain, oath |
| Random | the pick that gives you any commander as the run starts | surprise, mystery |
| Forge, Challenge | the places on the map where you upgrade a building and where a named challenge waits | Tempering Anvil, Proving Ground |
| Bad, Poor, Average, Good, Great, Superb, Perfect | a roll, worst to best | Cracked, Dull, Fair, Fine, Choice, Masterful, Flawless |
| Unique | a building there is only one of in a run, without a roll | legendary, relic building |
| Hero | a building that spawns one unit with an ability more at each level up to 5, and that unit | champion (the Dais's) |
| XP | what a Hero gains as enemies die nearby: "70/180 XP". He "levels up" by himself; buildings are upgraded | experience, EXP, renown |
| (Heroes: +50% health and damage) | after an effect that spawns more units: there is only ever one of a hero, and he gets this instead. "(no Heroes)" where he gets nothing. The same words everywhere, with a capital H | except Heroes, doesn't affect Heroes |
| Endless, Loop 2, Floor 17 | the run without an end: which of its maps, and how far along, counted over all of them | cycle, act, stage |
| Continue in Endless | the button that takes a won run on | Keep going, Infinite |
| achievement | what Steam calls one. "Unlocked" on its note, and a hidden one is "Hidden" until then | trophy, feat |
| boon | an Endless run's prize that adds up: Vigor, Might, Haste, War Chest, Tribute. How many: `×3` on its picture | blessing, buff |
| 12.3k, 1.23m | a unit's health and damage from 10,000 up; a total from 1,000,000 up | |
| damage dealt, damage taken, healing, kills | the battle report's four numbers. A tower's "damage taken" is "health lost" | healed, life healed |
| bonus damage | what an aura added to other buildings' units | support |
| bonus | what 2, 4 or 6 different buildings of a faction or element give (Automata copies count for theirs), or 1, 2 or 3 Aether ones | tag |
| trait | the one special a building can be found with, or get from The Alchemist's Vat: Thorns, Shielded, Volatile, Freezing, Vampiric, Splitting. Its name is enough on a card | quirk, affix, modifier |
| outpost | the place halfway in The Outpost's battle. You "take", "hold" and "lose" it | flag, point, camp, checkpoint |
| blade | the sword in The Golden Blade's battle. A unit "takes" and "has" it; you "give" a building the blade | weapon, relic, artifact |
| small copy | what a unit with Splitting leaves two of when it dies | half, clone, piece, spawnling |
| teammate | the other players in co-op | partner, ally (allies are units) |
| allies, enemies | units | friends, foes |
| Fighter, Tank, Assassin, Glass cannon, Splash, Siege, Swarm, Support, Control, Anti-air, Scaling | what a unit is good for: one word beside its name (`docs/roles.md`) | bruiser, bulwark, nuker, AoE |
| crushed | an enemy that takes more damage from Crushing Depths, in a unit's panel: "Crushed +50%" | pressured, soaked |
| front line, back line | back line = ranged, caster and siege units | |

## Keywords

Use the word everybody knows, then the number. The same word on the card, the status icon and the tooltip.

| Word | Means | Was |
|---|---|---|
| Stun | can't move or attack | hold, pin, stagger |
| Freeze | a stun from Frost | freezes solid |
| Slow | moves and attacks slower | |
| Burn | damage over time | |
| Bleed, Poison | the same, from hits | |
| Vulnerable | takes more damage | Sunder, armour cracked |
| Weak | deals less damage | Weakness, Terror's effect |
| Strong vs, Weak vs, Even vs, Can't hit | how one unit does against another: one word, no percentage | −40%, +60% |
| Blind | misses some attacks | |
| Teleport | stands somewhere else at once | blink, warp, Shadowstep (only as an ability's name) |
| Taunt | enemies must attack it | Challenge, Lure, bangs its shield |
| Stealth | can't be targeted until it attacks | Cloak |
| Thorns | attackers take part of their damage back | Bristle, spikes |
| Lifesteal | heals for part of the damage it deals | Life drain |
| Regeneration | heals over time | Regrowth |
| Shield | absorbs damage before health | |
| Splash | also hits enemies near the target. Every splash hits 3 enemies at most | |
| Chain | jumps to more enemies | arc, relay, jump |
| Pierce | also hits the enemy behind | |
| Execute | more damage to enemies on low health | Finisher |
| Revive | comes back after dying | rise, reassemble |
| Knockback | pushes back | |
| Pull | drags an enemy toward the one who does it | Hook, Grasp (only as abilities' names) |
| Forced to land | a flyer fights on the ground for a moment, where every unit can hit it. On its status: Grounded | knocked down, brought down |
| Dodge | an attack does nothing to it | evade, miss |
| Aura | an effect on units from adjacent buildings | |

## Bonuses at 2, 4 and 6

At 2 only units (or buildings) of that faction or element get it. At 4 and 6 your whole army does. Each step says so in its first words:
**2** "Fire units: ...", **4** "All your units: ...".

## Names

Names of buildings, units, relics, events, twists, difficulty tiers, factions, elements and stops stay as they are. Ask Evan before renaming one.
