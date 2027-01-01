# Unit roles

Evan, 2026-12-27: "Do a balance pass on all of the buildings. I want them to be balanced but I dont want them all to have the same stats.
Some buildings should have units that are all around good, some are defensive and have high health but low damage, some are glass cannons
that have high damage and low health. Just make sure that no ranged units gets too defensive since they are back line units and a defensive
back line unit would never get picked. Also if a front line melee unit is a glass cannon, they should get some kind of damage mitigation
ability such as automatically teleports when hit once per 5 seconds or is untargetable for some reason. This would fit well with the elves
faction probably. Basically I want units to fill roles so players have a reason to select a building other than its quality and its damage
and armor types"

What is his: that units have roles, the three kinds he names, no defensive ranged units, and a way out of a blow for frail melee units. The
list of roles, who has which, the names and all numbers are Claude's: placeholders to change after a playtest.

Each building that spawns units has a `role` in `godot/data/game_data.json`. It is an icon on every building card, in shops and in battle, and
the icon with one word beside the unit's name on the building's sheet, in the battle's details panel and in a build card's tooltip (`ROLES` in
`godot/ui/core/card_text.gd` has the words and their tooltips). It does one thing by itself: Tanks come onto the lane ahead of the others (`Sim.tanky`, below). `godot/tests/roles_test.gd` holds the rules below; `-- list` prints every unit's numbers.

| Role | Stands for | Who |
|---|---|---|
| Fighter | even health and damage | Pikeman, Frostbreaker, Frost Wolf, Wight, Furnace Golem; Blank, Chimera, White Stag, Wavebreaker |
| Tank | the most health for its price and the least damage | Winterguard Knight, Rimehorn, Ironhide, Cobblekin, Decoy, Hoardguard, Shellback |
| Assassin | a lot of damage, little health, and a way to stay alive or to reach the back line | Nightblade (Shadowstep: teleports to the back line, dodges), Duskpanther (Pounce), Burrowback (Tunnel), Frostwing (flies, dives), Icefin (Cold ambush: teleports to the back line) |
| Glass cannon | the most damage from behind, the least health | Stormbow, Flame Adept, Headhunter, Coldsteel Sentry, Sunspear, Steamcaller |
| Splash | hits groups | Firebrand, Storm Tyrant, Spark Drone, Cinder Ghoul (when it dies), Cinderfox (burning ground), Rimescale (pierces) |
| Siege | made to break towers | Dawn Cannon, Doomflinger, Bonehurler, Gargoyle (flies; Tower breaker: ×2 damage to towers), Harpoon Cannon |
| Swarm | many cheap bodies | Grunt, Stormcrow, Kobold; Clansman, Pauper |
| Support | makes the rest of the army better | Ember Archer (Mark), Paladin (Consecrate), Runecaster (Weak), Pale Priest (heals), Moonray (flies, heals); Spiresinger, Trapper |
| Control | stuns, slows, drags | Thunder Rider, Earthshaker, Rimefiend, Shade Imp, Fallen Lancer |
| Anti-air | best against flyers | Wyvern Rider, Thunderdrake (flies, forces flyers to land) |
| Scaling | stronger the longer a battle goes | Wraith; Stone Titan, Coinwyrm, the Golden Egg's Dragon |

## The icons

Evan, 2026-12-29: "Build it", to an icon for the unit's role on building cards in the shop and in battle, so a shelf can be compared without
opening every sheet. Claude's choices: one dark banner with a gold edge for all of them, so the shape says "role" and the white mark says which
(damage types are square, armor is a shield, factions and elements are round); no color per role, since color already says faction, element and
roll; top left on a shop card, over the name on a battle card; nothing on an aura, which has no unit. `godot/battle_ui/tools/role_icons.py`
draws them.

| Role | Mark | Role | Mark |
|---|---|---|---|
| Fighter | crossed swords | Swarm | three people |
| Tank | a shield | Support | a plus |
| Assassin | a dagger | Control | a swirl |
| Glass cannon | cross hairs | Anti-air | a bird over an arrow |
| Splash | a burst | Scaling | rising bars |
| Siege | a cracked tower | | |

## For new buildings: assassins

Evan, 2026-12-28: "Possible archetype for some buildings moving forward: assassin, these are glass cannon melee units that teleport to the
enemy back line to try to kill their squishy ranged units". The Nightblade does it since then ("Yes, Nightblade too"): once the front lines
have met it stands behind the nearest ranged, caster or siege enemy on its lane, another one than the other Nightblade's, and strikes the
back line first from there on. It does so once a round, waits when the enemy has nobody back there, and keeps its dodge. The rule is the
trait `sneak` (`Abilities.sneak`), so a new building only needs the trait. A new assassin needs a way to live there too (`WAY_OUT` in the
test): a dodge, a second out of sight, or a tunnel. The Icefin (2026-12-31) is the first one made to this: its way out is the second after its first hit in which
nothing can target it.

## The numbers behind it

- **Everybody fights units.** Evan, 2026-12-29: "I dont like a unit that only attacks the tower". No unit passes enemies by to reach the tower.
- **Nobody who fights from behind is built to last.** A ranged, caster or siege unit falls to its own damage within 10 seconds and brings less
  than 92 health for 500 gold (a Fighter: 13 to 20 seconds is usual, 160 to 250 health).
- **A frail melee unit has a way out.** One that would fall to its own damage within 7.5 seconds needs Shadowstep, Pounce's second or
  Tunnel. Swarms are the exception: there are four of them.
- **A tank** lasts over 25 seconds against its own damage and brings over 240 health for 500 gold.
- **Tanks first, and one speed** (Evan, 2027-01-01: "just spawn the tanks in front and make them all the same movement speed"). Everybody on foot
  walks at `CFG.walk`; flyers have their own speed. Tanks come out `tankAhead` m ahead of the rest. So do the other big bodies that fight up close
  (500 health or more at level 1: Earthshaker, Furnace Golem, Stone Titan, Brunna, Drogath, Kaelith), which is Claude's choice.
- **Paths keep to the role.** A path may bend it (Shieldwall on a Pikeman), but none makes a back line unit tougher.
