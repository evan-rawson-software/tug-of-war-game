# Building roster (generated from src/data.js)

Do not edit by hand: run `node tools/gen-roster.js`. Every number is a placeholder chosen so the demo plays; none is a design decision. All 36 buildings are unreviewed first drafts. Run-upgrade paths (A and B) are drafted for Humans only and are not in the demo.

## Demo placeholders
- Round length 20 seconds. Starting gold 150. Base income 40 in round 1, growing by 5 every round.
- Gold mine: +15 gold a round per level, up to level 8; upgrade costs 60 then +30 per level.
- Tower: 4000 life, 30 damage every 0.7 seconds, range 28. Upgrade: +600 life and +10 damage for the first level, each later level giving 70% of the one before; costs 80 then +40 per level, up to level 6.
- Structure armor: Siege deals 150% to towers, everything else 100%.
- Lane: 100 long and 14 wide. Units have body size and cannot overlap on the same layer (ground or air).
- Grid: 7 by 7. The centre 3 by 3 is open at the start; 3 more tiles open each round in a fixed order.
- Building levels: no cap. Each level adds 40% of base unit health and damage, plus a third of one unit's worth spread over the spawner's units; upgrades add no units. Level cost is 60% of base price, rising by 40% per level. Economy buildings gain 50% gold per level; auras give affected units +10% health and damage per level.
- Copy cost: +25% of base price for each copy already in the base. Selling refunds in full in the phase placed, 50% later.
- Loadout: 6 buildings. Enemy in the demo: two random factions, a pool of 6, reaction delay 1 round, mistake rate 15%.

## Count bonuses and level-6 perks (demo numbers)
- Humans, Discipline: units take 20% less damage. Level 6: Veterans: survivors gain +6% health and damage every round.
- Elves, Swiftness: units move and attack 25% faster. Level 6: Double Strike: every third attack hits twice.
- Dwarves, Master Craft: building upgrades cost 30% less. Level 6: Masterwork: every building you place arrives at level 2.
- Orcs, Warband: spawners produce 1 extra unit. Level 6: War Drums: every third round spawners trigger twice.
- Undead, Reanimation: 30% chance a dead unit rises as a skeleton. Level 6: Bone Colossus: every 30 deaths on the lane builds a giant.
- Demons, Terror: enemies near your units deal 20% less damage. Level 6: Hellgate: every third round a greater demon joins your front line.
- Fire, Wildfire: attacks splash 30% damage to up to 2 enemies beside the target. Level 6: Conflagration: splash kills explode.
- Frost, Chill: attacks slow enemies by 30%. Level 6: Shatter: 5 chills freeze an enemy; frozen enemies take double damage.
- Storm, Chain Lightning: 25% chance attacks arc to 2 more enemies. Level 6: Thunderhead: lightning strikes the healthiest enemy every 3 seconds.
- Earth, Stoneskin: units spawn with a shield worth 25% of their health. Level 6: Living Stone: shields regrow every round.
- Shadow, Evasion: units dodge 20% of attacks. Level 6: Ambush: after a dodge the next attack deals double damage.
- Light, Divine Shield: the first killing blow on each unit is survived. Level 6: Radiant Burst: that moment heals allies and hurts enemies nearby.

## Humans

**Ember Range** (Fire, spawner, Bronze, 1x2, 50 gold)
- Unit: 2 x Ember Archer, ranged, Piercing damage, Medium armor. Health 70, damage 7 every 1.2s, range 16, speed 6.
- Ability: Mark: arrows mark targets; your melee units deal 30% more damage to marked enemies.
- Partner effect: A touching Fire building of another faction has its units apply Mark too.
- Run upgrade A: At round start the archers fire one volley that hits every enemy in range.
- Run upgrade B: One more archer per spawn.

**Winterguard Keep** (Frost, spawner, Gold, 3x3, 110 gold)
- Unit: 2 x Winterguard Knight, melee, Slashing damage, Heavy armor. Health 320, damage 12 every 1.3s, range 2.5, speed 5.5.
- Ability: Guard: enemies in reach must attack a Knight before any other unit.
- Partner effect: Units of a touching Frost building of another faction take 20% less damage.
- Run upgrade A: A Knight that dies freezes the enemies around it for a moment.
- Run upgrade B: Knights gain more health.

**Crossroads Market** (Storm, economy, Bronze, 1x1, 40 gold)
- Ability: Pays 5 gold each round for each different faction among your placed buildings.
- Partner effect: A touching Storm building of another faction counts as two factions.
- Run upgrade A: Also pays for each different element.
- Run upgrade B: More gold per faction.

**Pikeyard** (Earth, spawner, Bronze, 1x2, 50 gold)
- Unit: 2 x Pikeman, melee, Piercing damage, Heavy armor. Health 130, damage 8 every 1.1s, range 3.5, speed 5.5.
- Ability: Reach: Pikemen can hit flying units.
- Partner effect: Melee units from a touching Earth building of another faction gain Reach.
- Run upgrade A: Pikemen brace and deal double damage to anything that walks into them.
- Run upgrade B: Pikemen gain more health.

**Spymaster's Lodge** (Shadow, aura, Silver, 1x1, 60 gold)
- Ability: Units from touching spawners are cloaked: enemies cannot target them until they first attack.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Partner effect: If a touching spawner is a Shadow building of another faction, its units' first attack is a critical hit.
- Run upgrade A: At the start of each build phase, reveals one building in the enemy's hidden base.
- Run upgrade B: The aura also reaches diagonal neighbours.

**Tithe Chapel** (Light, economy, Silver, 1x2, 60 gold)
- Ability: Pays 1 gold for each of your units that survived the round (up to 60).
- Partner effect: Survivors from a touching Light building of another faction count double.
- Run upgrade A: Survivors also heal a little when the round starts.
- Run upgrade B: More gold per survivor.

## Dwarves

**Rune Forge** (Fire, economy, Silver, 2x1, 60 gold)
- Ability: At the end of each round, refunds 40% of the gold you spent on building upgrades that phase.
- Partner effect: Upgrades of a touching Fire building of another faction cost 25% less.

**Frostbreaker Hall** (Frost, spawner, Bronze, 2x1, 50 gold)
- Unit: 1 x Frostbreaker, melee, Siege damage, Heavy armor. Health 260, damage 34 every 1.8s, range 2.5, speed 4.5.
- Ability: Sunder: enemies hit take 25% more damage from everything for 3 seconds.
- Partner effect: Units of a touching Frost building of another faction gain Sunder.

**Lightning Rod** (Storm, aura, Bronze, 1x1, 40 gold)
- Ability: Attacks of units from touching spawners always arc to one extra enemy for 40% damage.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Partner effect: If a touching spawner is a Storm building of another faction, its units' first hit also stuns.

**Motherlode** (Earth, economy, Gold, 3x3, 100 gold)
- Ability: Pays 6 gold, plus 4 more for every round it has stood. Selling it resets the count.
- Partner effect: Each touching Earth building of another faction adds 4 gold per round.

**Runecaster's Vault** (Shadow, spawner, Bronze, 1x2, 50 gold)
- Unit: 1 x Runecaster, caster, Magic damage, Medium armor. Health 150, damage 30 every 2s, range 15, speed 4.5.
- Ability: Rune of Weakness: enemies hit deal 25% less damage for 3 seconds.
- Partner effect: Units of a touching Shadow building of another faction gain Rune of Weakness.

**Dawn Cannon** (Light, spawner, Silver, 2x2, 75 gold)
- Unit: 1 x Dawn Cannon, siege, Siege damage, Heavy armor. Health 240, damage 55 every 3.5s, range 24, speed 3.5.
- Ability: Long range. Shots splash (up to 3 enemies), and deal 50% more damage to the enemy tower. Cannot hit flyers.
- Partner effect: Units of a touching Light building of another faction deal 50% more damage to the tower.

## Elves

**Sunfire Circle** (Fire, spawner, Bronze, 1x2, 50 gold)
- Unit: 2 x Flame Adept, caster, Magic damage, Unarmored armor. Health 40, damage 11 every 1.2s, range 14, speed 7.
- Ability: Burn: enemies hit keep taking damage for 3 seconds.
- Partner effect: Units of a touching Fire building of another faction gain Burn.

**Frostwing Aerie** (Frost, spawner, Bronze, 2x1, 50 gold)
- Unit: 2 x Frostwing, flying, Slashing damage, Light armor. Health 55, damage 9 every 0.8s, range 3, speed 10.
- Ability: Dive: once the two front lines meet, flies over them to attack ranged units, casters and siege first. Until then it stays behind your front line.
- Partner effect: Units of a touching Frost building of another faction move 25% faster.

**Stormbow Lodge** (Storm, spawner, Silver, 1x2, 75 gold)
- Unit: 3 x Stormbow, ranged, Piercing damage, Light armor. Health 45, damage 10 every 0.9s, range 18, speed 7.
- Ability: Piercing shot: each arrow also hits the enemy behind the target for 60%.
- Partner effect: Units of a touching Storm building of another faction gain Piercing shot.

**Heartwood Grove** (Earth, aura, Silver, 2x1, 60 gold)
- Ability: Units from touching spawners regenerate 2% of their health every second.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Partner effect: If a touching spawner is an Earth building of another faction, its units also have 20% more health.

**Nightblade Den** (Shadow, spawner, Bronze, 1x1, 50 gold)
- Unit: 2 x Nightblade, melee, Slashing damage, Medium armor. Health 60, damage 9 every 0.7s, range 2.5, speed 9.
- Ability: Finisher: double damage to enemies below 30% health.
- Partner effect: Units of a touching Shadow building of another faction gain Finisher.

**Moonwell** (Light, aura, Gold, 3x3, 100 gold)
- Ability: Each round, the strongest spawner touching the Moonwell triggers a second time.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Partner effect: Every touching Light spawner of another faction is triggered again as well.

## Orcs

**Doomflinger Pit** (Fire, spawner, Gold, 3x3, 110 gold)
- Unit: 1 x Doomflinger, siege, Siege damage, Unarmored armor. Health 110, damage 42 every 3s, range 22, speed 4.
- Ability: Flings goblins: shots splash (up to 3 enemies), and every second shot drops a goblin fighter where it lands. Cannot hit flyers.
- Partner effect: A touching Fire spawner of another faction produces 1 extra unit.

**Frostfang Bazaar** (Frost, economy, Bronze, 1x1, 40 gold)
- Ability: Pays 5 gold each round for each different element among your placed buildings.
- Partner effect: A touching Frost building of another faction counts as one extra element.

**Wyvern Roost** (Storm, spawner, Silver, 2x1, 75 gold)
- Unit: 2 x Wyvern Rider, flying, Piercing damage, Light armor. Health 60, damage 10 every 1s, range 10, speed 8.
- Ability: Sky hunters: flying javelin throwers that deal 75% more damage to other flyers.
- Partner effect: Touching a Storm building of another faction: this Roost produces 1 extra rider.

**Grunt Warrens** (Earth, spawner, Bronze, 1x2, 50 gold)
- Unit: 4 x Grunt, melee, Slashing damage, Unarmored armor. Health 45, damage 6 every 1s, range 2.5, speed 6.5.
- Ability: Bloodlust: each kill gives the Grunt +15% damage (up to +150%).
- Partner effect: Units of a touching Earth building of another faction gain Bloodlust.

**Headhunter Camp** (Shadow, spawner, Silver, 1x2, 75 gold)
- Unit: 3 x Headhunter, ranged, Piercing damage, Light armor. Health 35, damage 9 every 1.1s, range 15, speed 6.5.
- Ability: Snipe: targets ranged units, casters and siege in range before anything else.
- Partner effect: The first attack of units from a touching Shadow building of another faction is a critical hit.

**Ironhide Stockade** (Light, spawner, Bronze, 2x1, 50 gold)
- Unit: 3 x Ironhide, melee, Slashing damage, Heavy armor. Health 70, damage 6 every 1.2s, range 2.5, speed 5.5.
- Ability: Spiked armor: melee attackers take 25% of their damage back.
- Partner effect: Units of a touching Light building of another faction gain Spiked armor.

## Undead

**Cinder Crypt** (Fire, spawner, Bronze, 1x2, 50 gold)
- Unit: 2 x Cinder Ghoul, melee, Slashing damage, Medium armor. Health 130, damage 9 every 1.2s, range 2.5, speed 5.
- Ability: Cinderburst: explodes when it dies, damaging up to 3 enemies around it.
- Partner effect: Units of a touching Fire building of another faction also explode when they die.

**Bone Chill Obelisk** (Frost, aura, Silver, 1x1, 60 gold)
- Ability: Units from touching spawners always rise once as a skeleton when they die.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Partner effect: If a touching spawner is a Frost building of another faction, its units also slow what they hit.

**Barrow of Wights** (Storm, spawner, Bronze, 2x1, 50 gold)
- Unit: 2 x Wight, melee, Slashing damage, Light armor. Health 110, damage 10 every 1.1s, range 2.5, speed 5.5.
- Ability: Life drain: heals for 30% of the damage it deals.
- Partner effect: Units of a touching Storm building of another faction gain Life drain.

**Bonehurler** (Earth, spawner, Silver, 2x2, 75 gold)
- Unit: 1 x Bonehurler, siege, Siege damage, Medium armor. Health 200, damage 45 every 3.4s, range 22, speed 3.5.
- Ability: Grave shot: splashes (up to 3 enemies), and every enemy it kills rises as a skeleton for you. Cannot hit flyers.
- Partner effect: Units of a touching Earth building of another faction have 20% more health.

**Wraithspire** (Shadow, spawner, Gold, 3x3, 110 gold)
- Unit: 2 x Wraith, flying, Magic damage, Unarmored armor. Health 120, damage 14 every 1.2s, range 8, speed 7.
- Ability: Soul harvest: every kill by a Wraith makes all future Wraiths 2% stronger for the rest of the battle.
- Partner effect: Kills by units of a touching Shadow building of another faction feed the harvest too.

**Pale Sanctum** (Light, spawner, Bronze, 1x2, 50 gold)
- Unit: 1 x Pale Priest, caster, Magic damage, Unarmored armor. Health 90, damage 12 every 1.6s, range 14, speed 5.
- Ability: Mend: every attack also heals the most wounded ally nearby.
- Partner effect: Units of a touching Light building of another faction regenerate health.

## Demons

**Brimstone Altar** (Fire, aura, Silver, 1x1, 60 gold)
- Ability: Pact: units from touching spawners deal 35% more damage but have 20% less health.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Partner effect: If a touching spawner is a Fire building of another faction, its units keep their full health.

**Rimefiend Gallery** (Frost, spawner, Silver, 1x2, 75 gold)
- Unit: 1 x Rimefiend, ranged, Piercing damage, Light armor. Health 110, damage 26 every 1.5s, range 17, speed 6.
- Ability: Ice spikes: every hit slows the target by 30%.
- Partner effect: Units of a touching Frost building of another faction also slow what they hit.

**Tempest Throne** (Storm, spawner, Gold, 3x3, 110 gold)
- Unit: 1 x Storm Tyrant, caster, Magic damage, Unarmored armor. Health 180, damage 36 every 2.2s, range 16, speed 5.
- Ability: Tempest: every attack splashes (up to 3 enemies), and each attack is 10% stronger than the last.
- Partner effect: Attacks of units from a touching Storm building of another faction arc to one extra enemy.

**Gargoyle Perch** (Earth, spawner, Bronze, 1x1, 50 gold)
- Unit: 1 x Gargoyle, flying, Siege damage, Heavy armor. Health 170, damage 28 every 1.8s, range 3, speed 7.
- Ability: Tower dive: waits behind your front line until it reaches the enemy tower's range, then ignores enemy units and flies straight for the tower.
- Partner effect: Units of a touching Earth building of another faction deal 50% more damage to the tower.

**Soul Market** (Shadow, economy, Bronze, 1x1, 40 gold)
- Ability: Pays 2 gold for each of your units that died last round (up to 50).
- Partner effect: Deaths of units from a touching Shadow building of another faction pay double.

**Fallen Bastion** (Light, spawner, Bronze, 2x1, 60 gold)
- Unit: 1 x Fallen Lancer, melee, Piercing damage, Heavy armor. Health 210, damage 24 every 1.4s, range 2.5, speed 6.5.
- Ability: Lance charge: its first attack deals triple damage.
- Partner effect: The first attack of units from a touching Light building of another faction is a critical hit.

## Summoned units
- Skeleton: melee, Slashing damage, Unarmored armor. Health 40, damage 5 every 1.1s.
- Flung Goblin: melee, Slashing damage, Unarmored armor. Health 30, damage 5 every 1s.
- Bone Colossus: melee, Siege damage, Heavy armor. Health 900, damage 45 every 1.6s.
- Greater Demon: melee, Magic damage, Heavy armor. Health 700, damage 50 every 1.5s.
