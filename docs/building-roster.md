# Building roster (generated from godot/data/game_data.json)

Do not edit by hand: run `godot --headless --path . -s godot/bots/make_roster.gd`. Every number is a placeholder chosen so the game plays; none is a design decision. All 48 buildings are unreviewed first drafts (40 spawners and 8 auras; the economy buildings were replaced by spawners on 2026-12-19, and the gold mine is the only income booster). Every building has two upgrade paths, picked at level 4 in battle (Evan approved the draft on 2026-12-19); their numbers are placeholders.

## Placeholders for every battle
- Round length 20 seconds. Starting gold 150. Base income 40 in round 1, growing by 5 every round.
- Gold mine: +15 gold a round per level, up to level 8; upgrade costs 60 then +30 per level.
- Tower: 4000 life, 30 damage every 0.7 seconds, range 28. Upgrade: +600 life and +10 damage for the first level, each later level giving 70% of the one before; costs 40 a level, up to level 6.
- The tower's element, picked at level 1: it counts as one building of that element, and its shots carry the effect. Fire: Shots splash 30% damage to up to 2 enemies beside the target. Frost: Shots slow the target by 30%. Storm: Shots have a 25% chance to arc to 2 more enemies. Earth: Shots shield your unit nearest the target. Shadow: Shots make the target miss 50% of its attacks. Light: Shots heal your most hurt unit near the tower.
- The tower's faction, picked at level 3 out of those you brought: it counts as one building of that faction.
- Structure armor: Siege deals 150% to towers, everything else 100%.
- Lane: 100 long and 14 wide. Units have body size and cannot overlap on the same layer (ground or air).
- Grid: 7 by 7. The centre 5 by 5 is open at the start; 3 more tiles open each round in a fixed order.
- Building levels: no cap. Each level adds 40% of base unit health and damage, plus a third of one unit's worth spread over the spawner's units; upgrades add no units. Level cost is 60% of base price, rising by 80% per level. Auras give affected units +10% health and damage per level.
- Upgrade paths: level 4 (or arriving at it) picks path A or B for the battle. After the pick each level also adds 25% of the path's number (placeholder); paths marked "does not grow" have no number to scale. Splash, chain and area effects stay within the 3-enemy splash cap.
- Head starts (run layer): the run's upgrades make a building arrive one level higher in every battle; they stack on one building up to 2 levels.
- Copy cost: +25% of base price for each copy already in the base. Selling refunds in full in the phase placed, 50% later.
- You bring every building you own, each to be placed once.

## Count bonuses and level-6 perks
- Humans, Discipline: units take 20% less damage. Level 4, the whole army: 35%. Level 6: Veterans: survivors gain +6% health and damage every round.
- Elves, Swiftness: units move and attack 25% faster. Level 4, the whole army: 45%. Level 6: Double Strike: every third attack hits twice.
- Dwarves, Master Craft: building upgrades cost 30% less. Level 4, the whole army: 45%. Level 6: Masterwork: every building you place arrives at level 2.
- Orcs, Warband: spawners produce 1 extra unit. Level 4, the whole army: units 20% stronger. Level 6: War Drums: every third round spawners trigger twice.
- Undead, Reanimation: 30% chance a dead unit rises as a skeleton. Level 4, the whole army: 55%. Level 6: Bone Colossus: every 30 deaths on the lane builds a giant.
- Demons, Terror: enemies near your units deal 20% less damage. Level 4, the whole army: 35%. Level 6: Hellgate: every third round a greater demon joins your front line.
- Beastkin, Open Range: each empty tile next to a spawner gives its units 3% more damage, up to 24%. Level 4, the whole army: 6%, up to 48%. Level 6: Stampede: every third round your units move and attack twice as fast for the first 5 seconds.
- Automata, Assembly Line: each copy of a building in your base gives all its copies 8% more health and damage. Level 4, the whole army: 16%. Level 6: Overclock: the first copy you place each battle arrives at the level of the one you have.
- Fire, Wildfire: attacks splash 30% damage to up to 2 enemies beside the target. Level 4, the whole army: 55%. Level 6: Conflagration: splash kills explode.
- Frost, Chill: attacks slow enemies by 30%. Level 4, the whole army: 50%. Level 6: Shatter: 5 chills freeze an enemy; frozen enemies take double damage.
- Storm, Chain Lightning: 25% chance attacks arc to 2 more enemies. Level 4, the whole army: 45%. Level 6: Thunderhead: lightning strikes the healthiest enemy every 3 seconds.
- Earth, Stoneskin: units spawn with a shield worth 25% of their health. Level 4, the whole army: 45%. Level 6: Living Stone: shields regrow every round.
- Shadow, Evasion: units dodge 20% of attacks. Level 4, the whole army: 35%. Level 6: Ambush: after a dodge the next attack deals double damage.
- Light, Divine Shield: the first killing blow on each unit is survived. Level 4, the whole army: and unhurt for 3 seconds after. Level 6: Radiant Burst: surviving a killing blow heals allies and hurts enemies nearby.

## Humans

**Ember Range** (Fire, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 2 x Ember Archer, ranged, Piercing damage, Medium armor. Health 70, damage 7 every 1.2s, range 16, speed 6.
- Ability: Mark: arrows mark targets; melee units deal 30% more damage to marked enemies.
- Path A, Opening volley: At round start the archers fire one volley at every enemy in range (up to 3). Grows 25% of 1 per level after 4.
- Path B, Fire arrows: Mark also burns the target for 3 seconds. Grows 25% of 3 per level after 4.

**Winterguard Keep** (Frost, spawner, Gold, 7 tiles, 110 gold)
- Unit: 2 x Winterguard Knight, melee, Slashing damage, Heavy armor. Health 440, damage 26 every 1.3s, range 2.5, speed 5.5.
- Ability: Challenge: every 6 seconds a Knight bangs its shield, and up to 3 enemies in reach must attack it for 3 seconds.
- Path A, Frozen last stand: A Knight that dies freezes the enemies around it (up to 3) for 2 seconds. Grows 25% of 2 per level after 4.
- Path B, Shield wall: Knights take 30% less damage from ranged units and casters. Grows 25% of 0.3 per level after 4.

**Thunderhoof Stables** (Storm, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 1 x Thunder Rider, melee, Piercing damage, Heavy armor. Health 190, damage 17 every 1.2s, range 2.5, speed 9.
- Ability: Thunder charge: its first hit stuns the target for 1 second.
- Path A, Thunderclap: The charge stun also hits enemies within 2 m of the target (up to 3 in all). Grows 25% of 1 per level after 4.
- Path B, Ride through: After the charge, riders push through the front line to hit the back line. Does not grow.

**Pikeyard** (Earth, spawner, Bronze, 3 tiles, 50 gold)
- Unit: 2 x Pikeman, melee, Piercing damage, Heavy armor. Health 130, damage 8 every 1.1s, range 3.5, speed 5.5.
- Ability: Set spears: the first enemy to reach each Pikeman takes double damage and is knocked back 1.5 m. Pikemen can hit flying units.
- Path A, Bristling line: Set spears comes back every 5 seconds. Grows 25% of 5 per level after 4.
- Path B, Skyguard: Double damage to flyers. Grows 25% of 1 per level after 4.

**Spymaster's Lodge** (Shadow, aura, Silver, 2 tiles, 60 gold)
- Ability: Units from touching spawners are cloaked: enemies cannot target them until they first attack.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Scouting: At the start of each build phase, reveals one building in the enemy base. Grows 25% of 1 per level after 4.
- Path B, Wider net: The aura also reaches diagonal neighbours. Does not grow.

**Chapter of Dawn** (Light, spawner, Silver, 6 tiles, 75 gold)
- Unit: 1 x Paladin, melee, Slashing damage, Heavy armor. Health 420, damage 21 every 1.3s, range 2.5, speed 5.5.
- Ability: Consecrate: every 8 seconds a Paladin strikes the ground, and your units near it take 30% less damage for 3 seconds.
- Path A, Holy ground: Consecrate also heals allies on it 10% of their health. Grows 25% of 0.1 per level after 4.
- Path B, Avenger: When an ally near a Paladin dies, the Paladin deals double damage for 3 seconds. Grows 25% of 3 per level after 4.

## Dwarves

**Flamecaster Foundry** (Fire, spawner, Silver, 6 tiles, 75 gold)
- Unit: 1 x Firebrand, caster, Magic damage, Heavy armor. Health 210, damage 15 every 1s, range 6, speed 4.5.
- Ability: Flame spray: short range; each burst hits up to 3 enemies in front of it.
- Path A, Molten ground: Each burst leaves fire on the ground for 3 seconds (hits up to 3). Grows 25% of 3 per level after 4.
- Path B, Blast shield: Takes 40% less damage from units in front of it. Grows 25% of 0.4 per level after 4.

**Frostbreaker Hall** (Frost, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 1 x Frostbreaker, melee, Siege damage, Heavy armor. Health 260, damage 34 every 1.8s, range 2.5, speed 4.5.
- Ability: Sunder: enemies hit take 25% more damage from everything for 3 seconds.
- Path A, Shatterstrike: Hits also strike up to 2 enemies beside the target for 50%. Grows 25% of 0.5 per level after 4.
- Path B, Unstoppable: Immune to slows and stuns, and moves 30% faster. Grows 25% of 0.3 per level after 4.

**Lightning Rod** (Storm, aura, Bronze, 1 tile, 55 gold)
- Ability: Attacks of units from touching spawners always arc to one extra enemy for 25% damage.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Overcharge: The arc hits 2 extra enemies instead of 1. Grows 25% of 0.25 per level after 4.
- Path B, Grounding: Units of touching spawners take 25% less damage from Magic. Grows 25% of 0.25 per level after 4.

**Stonebreaker Gate** (Earth, spawner, Gold, 7 tiles, 110 gold)
- Unit: 1 x Earthshaker, melee, Siege damage, Heavy armor. Health 620, damage 37 every 1.7s, range 3, speed 4.5.
- Ability: Quake: every hit slows the enemies around the target (up to 3) for 2 seconds.
- Path A, Aftershock: Every third hit stuns all enemies around the target (up to 3) for 1 second. Grows 25% of 1 per level after 4.
- Path B, Living stone: Regrows a shield worth 20% of its health every round. Grows 25% of 0.2 per level after 4.

**Runecaster's Vault** (Shadow, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 1 x Runecaster, caster, Magic damage, Medium armor. Health 120, damage 24 every 2s, range 15, speed 4.5.
- Ability: Rune of Weakness: enemies hit deal 25% less damage for 3 seconds.
- Path A, Rune of Binding: Hits also slow the target by 30%. Grows 25% of 0.3 per level after 4.
- Path B, Spreading rune: The weakness rune also lands on 2 enemies near the target. Does not grow.

**Dawnfire Battery** (Light, spawner, Silver, 6 tiles, 95 gold)
- Unit: 1 x Dawn Cannon, siege, Siege damage, Heavy armor. Health 240, damage 45 every 4.5s, range 24, speed 3.5.
- Ability: Long range. Shots splash (up to 3 enemies). Breach shot: every 3rd shell at the enemy tower deals triple damage. Cannot hit flyers.
- Path A, Siege shells: Breach shot comes every 2nd shell. Does not grow.
- Path B, Flak: Can hit flyers. Does not grow.

## Elves

**Sunfire Circle** (Fire, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 2 x Flame Adept, caster, Magic damage, Unarmored armor. Health 40, damage 11 every 1.2s, range 14, speed 7.
- Ability: Burn: enemies hit keep taking damage for 3 seconds.
- Path A, Wildfire: Burn spreads to one enemy beside the target. Grows 25% of 1 per level after 4.
- Path B, Phoenix: The first Adept to die each round rises again at full health. Does not grow.

**Frostwing Aerie** (Frost, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 3 x Frostwing, flying, Slashing damage, Light armor. Health 55, damage 9 every 0.8s, range 3, speed 10.
- Ability: Dive: once the two front lines meet, flies over them to attack ranged units, casters and siege first. Until then it stays behind your front line.
- Path A, Frostbite: The dive (its first hit) freezes the target for 1 second. Grows 25% of 1 per level after 4.
- Path B, Sky screen: Frostwings go for enemy flyers first and deal double damage to them. Grows 25% of 1 per level after 4.

**Stormbow Lodge** (Storm, spawner, Silver, 5 tiles, 75 gold)
- Unit: 3 x Stormbow, ranged, Piercing damage, Light armor. Health 36, damage 7 every 0.9s, range 18, speed 7.
- Ability: Piercing shot: each arrow also hits the enemy behind the target for 60%.
- Path A, Storm arrows: The piercing shot hits 2 enemies behind the target. Grows 25% of 0.6 per level after 4.
- Path B, Longbow: 40% more range. Grows 25% of 0.4 per level after 4, until level 5.

**Heartwood Grove** (Earth, aura, Silver, 5 tiles, 60 gold)
- Ability: Units from touching spawners regenerate 2% of their health every second.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Deep roots: Regeneration rises from 2% to 4% of health a second. Grows 25% of 0.04 per level after 4.
- Path B, Barkskin: Units of touching spawners take 20% less damage from Piercing and Slashing. Grows 25% of 0.2 per level after 4.

**Nightblade Den** (Shadow, spawner, Bronze, 3 tiles, 50 gold)
- Unit: 3 x Nightblade, melee, Slashing damage, Medium armor. Health 90, damage 12 every 0.7s, range 2.5, speed 9.
- Ability: Finisher: double damage to enemies below 30% health.
- Path A, Vanish: After a kill, a Nightblade can't be targeted for 2 seconds. Grows 25% of 2 per level after 4.
- Path B, Bleed: Hits make the target lose another 20% of the hit over 3 seconds. Grows 25% of 0.2 per level after 4.

**Moonwell** (Light, aura, Gold, 8 tiles, 160 gold)
- Ability: Each round, the strongest spawner touching the Moonwell triggers a second time.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Full moon: Units from the second trigger get 20% more health. Grows 25% of 0.2 per level after 4.
- Path B, Twin wells: The second-strongest touching spawner triggers again too. Does not grow.

## Orcs

**Doomflinger Pit** (Fire, spawner, Gold, 7 tiles, 110 gold)
- Unit: 1 x Doomflinger, siege, Siege damage, Unarmored armor. Health 110, damage 42 every 3s, range 22, speed 4.
- Ability: Flings goblins: shots splash (up to 3 enemies), and every second shot drops a goblin fighter where it lands. Cannot hit flyers.
- Path A, Big goblins: Flung goblins have double health and damage. Grows 25% of 1 per level after 4.
- Path B, Burning pitch: Shots leave fire on the ground for 3 seconds (hits up to 3). Grows 25% of 3 per level after 4.

**Frostfang Kennels** (Frost, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 2 x Frost Wolf, melee, Slashing damage, Light armor. Health 140, damage 17 every 0.9s, range 2.5, speed 9.
- Ability: Howl: every 6 seconds a wolf howls, and wolves near it deal 30% more damage for 3 seconds.
- Path A, Pack hunt: The Howl drives every ally nearby, not just wolves. Does not grow.
- Path B, Hamstring: Bites slow the target by 30%. Grows 25% of 0.3 per level after 4.

**Wyvern Roost** (Storm, spawner, Silver, 5 tiles, 75 gold)
- Unit: 2 x Wyvern Rider, flying, Piercing damage, Light armor. Health 60, damage 10 every 1s, range 10, speed 8.
- Ability: Harpoon: every 3rd javelin at a flyer is a harpoon for triple damage.
- Path A, Dive bomb: Each rider's first javelin deals triple damage. Grows 25% of 2 per level after 4.
- Path B, Net throw: Hits on flyers pin them to the ground for 2 seconds, where melee can reach them. Grows 25% of 2 per level after 4.

**Grunt Warrens** (Earth, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 4 x Grunt, melee, Slashing damage, Unarmored armor. Health 65, damage 9 every 1s, range 2.5, speed 6.5.
- Ability: Bloodlust: each kill gives the Grunt +15% damage (up to +150%).
- Path A, Blood frenzy: The Bloodlust cap rises from +150% to +300%. Grows 25% of 3 per level after 4.
- Path B, War cry: When a Grunt gets a kill, nearby Grunts heal 10% of their health. Grows 25% of 0.1 per level after 4.

**Headhunter Camp** (Shadow, spawner, Silver, 6 tiles, 75 gold)
- Unit: 3 x Headhunter, ranged, Piercing damage, Light armor. Health 35, damage 9 every 1.1s, range 15, speed 6.5.
- Ability: Snipe: targets ranged units, casters and siege in range before anything else.
- Path A, Trophies: Each kill gives every Headhunter +5% damage for the rest of the battle. Grows 25% of 0.05 per level after 4.
- Path B, Poison darts: Hits deal another 30% of the damage over 3 seconds. Grows 25% of 0.3 per level after 4.

**Ironhide Stockade** (Light, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 3 x Ironhide, melee, Slashing damage, Heavy armor. Health 70, damage 6 every 1.2s, range 2.5, speed 5.5.
- Ability: Bristle: every 5 seconds its spikes rise for 2 seconds, and melee attackers take 60% of their damage back.
- Path A, Barbed hide: Bristle returns 120% instead of 60%. Grows 25% of 1.2 per level after 4.
- Path B, Taunt: Enemies in reach must attack an Ironhide first. Does not grow.

## Undead

**Cinder Crypt** (Fire, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 2 x Cinder Ghoul, melee, Slashing damage, Medium armor. Health 190, damage 15 every 1.2s, range 2.5, speed 5.
- Ability: Cinderburst: explodes when it dies, damaging up to 3 enemies around it.
- Path A, Bigger blast: Cinderburst reaches 50% farther and deals 50% more damage. Grows 25% of 0.5 per level after 4.
- Path B, Ash cloud: The explosion makes nearby enemies (up to 3) miss 30% of their attacks for 3 seconds. Grows 25% of 0.3 per level after 4.

**Bone Chill Obelisk** (Frost, aura, Silver, 1 tile, 60 gold)
- Ability: Units from touching spawners always rise once as a skeleton when they die.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Bone army: Skeletons that rise from touching spawners' units have double health. Grows 25% of 1 per level after 4.
- Path B, Grave chill: When a touching spawner's unit dies, enemies around it (up to 3) are slowed for 2 seconds. Grows 25% of 2 per level after 4.

**Barrow of Wights** (Storm, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 2 x Wight, melee, Slashing damage, Light armor. Health 160, damage 19 every 1.1s, range 2.5, speed 5.5.
- Ability: Life drain: heals for 30% of the damage it deals.
- Path A, Soul siphon: Life drain rises from 30% to 60%. Grows 25% of 0.6 per level after 4.
- Path B, Withering touch: Hits stop the target healing or regenerating for 3 seconds. Grows 25% of 3 per level after 4.

**Boneyard** (Earth, spawner, Silver, 6 tiles, 75 gold)
- Unit: 1 x Bonehurler, siege, Siege damage, Medium armor. Health 200, damage 45 every 3.4s, range 22, speed 3.5.
- Ability: Grave shot: splashes (up to 3 enemies), and every enemy it kills rises as a skeleton for you. Cannot hit flyers.
- Path A, Bone shrapnel: Skeletons it raises explode when they die (up to 3 enemies). Grows 25% of 20 per level after 4.
- Path B, Plague shot: The splash leaves a poison cloud for 3 seconds (hits up to 3). Grows 25% of 3 per level after 4.

**Wraithspire** (Shadow, spawner, Gold, 6 tiles, 110 gold)
- Unit: 2 x Wraith, flying, Magic damage, Unarmored armor. Health 90, damage 10 every 1.2s, range 8, speed 7.
- Ability: Soul harvest: every kill by a Wraith makes all future Wraiths 2% stronger for the rest of the battle.
- Path A, Endless hunger: Each kill makes future Wraiths 4% stronger instead of 2%. Grows 25% of 0.04 per level after 4.
- Path B, Phase: Wraiths dodge 30% of Piercing and Slashing attacks. Grows 25% of 0.3 per level after 4.

**Pale Sanctum** (Light, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 1 x Pale Priest, caster, Magic damage, Unarmored armor. Health 90, damage 12 every 1.6s, range 14, speed 5.
- Ability: Mend: every attack also heals the most wounded ally nearby.
- Path A, Mass mend: Each heal also heals 2 more allies for half as much. Grows 25% of 0.5 per level after 4.
- Path B, Dark rite: Healed allies deal 20% more damage for 2 seconds. Grows 25% of 0.2 per level after 4.

## Demons

**Brimstone Altar** (Fire, aura, Silver, 4 tiles, 60 gold)
- Ability: Pact: units from touching spawners deal 35% more damage but have 20% less health.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Hellfire: The damage bonus rises from 35% to 55%, and the health cost stays. Grows 25% of 0.55 per level after 4.
- Path B, Bound pact: The damage bonus drops to 25%, with no health cost. Grows 25% of 0.25 per level after 4.

**Rimefiend Gallery** (Frost, spawner, Silver, 5 tiles, 75 gold)
- Unit: 1 x Rimefiend, ranged, Piercing damage, Light armor. Health 110, damage 26 every 1.5s, range 17, speed 6.
- Ability: Ice spikes: every hit slows the target by 30%.
- Path A, Frozen solid: Every 4th hit freezes the target for 1.5 seconds. Grows 25% of 1.5 per level after 4.
- Path B, Ice lance: Hits also strike the enemy behind the target for 60%. Grows 25% of 0.6 per level after 4.

**Tempest Throne** (Storm, spawner, Gold, 7 tiles, 110 gold)
- Unit: 1 x Storm Tyrant, caster, Magic damage, Unarmored armor. Health 180, damage 36 every 2.2s, range 16, speed 5.
- Ability: Tempest: every attack splashes (up to 3 enemies), and each attack is 10% stronger than the last.
- Path A, Eye of the storm: The Tempest build-up carries over between rounds. Does not grow.
- Path B, Static shield: Takes 30% less damage once it has built up 5 times. Grows 25% of 0.3 per level after 4.

**Gargoyle Perch** (Earth, spawner, Bronze, 1 tile, 50 gold)
- Unit: 1 x Gargoyle, flying, Siege damage, Heavy armor. Health 170, damage 28 every 1.8s, range 3, speed 7.
- Ability: Tower dive: waits behind your front line until it reaches the enemy tower's range, then ignores enemy units and flies straight for the tower.
- Path A, Stone form: Takes 50% less damage until it starts its dive. Grows 25% of 0.5 per level after 4.
- Path B, Crushing dive: Its first hit on the tower deals triple damage. Grows 25% of 2 per level after 4.

**Imp Warren** (Shadow, spawner, Bronze, 5 tiles, 50 gold)
- Unit: 3 x Shade Imp, melee, Slashing damage, Unarmored armor. Health 100, damage 14 every 0.8s, range 2.5, speed 8.5.
- Ability: Snare: each Imp lays a snare a round. It hurts the first ground enemy to step in and holds it for 1.5 seconds. Up to 6 stay on the road.
- Path A, Wide snares: A snare catches up to 3 enemies around it. Does not grow.
- Path B, Soul feast: An Imp heals 20% of its health when an enemy dies near it. Grows 25% of 0.2 per level after 4.

**Fallen Bastion** (Light, spawner, Bronze, 5 tiles, 60 gold)
- Unit: 1 x Fallen Lancer, melee, Piercing damage, Heavy armor. Health 210, damage 24 every 1.4s, range 2.5, speed 6.5.
- Ability: Chain hook: once a round, when the front lines have met, drags the strongest ranged unit, caster or siege within 16 m to its feet. Bosses can't be dragged.
- Path A, Second throw: The hook comes back every 8 seconds. Grows 25% of 8 per level after 4.
- Path B, Hard landing: Whoever it drags in is stunned for 1.5 seconds. Grows 25% of 1.5 per level after 4.

## Beastkin

**Cinderfox Burrow** (Fire, spawner, Bronze, 3 tiles, 50 gold)
- Unit: 3 x Cinderfox, melee, Slashing damage, Medium armor. Health 110, damage 10 every 0.9s, range 2.5, speed 8.
- Ability: Ember trail: near enemies it leaves burning ground behind it.
- Path A, Lingering embers: The trail burns 2 seconds longer. Grows 25% of 2 per level after 4.
- Path B, Last spark: A Cinderfox that dies leaves a fire that burns for 3 seconds. Grows 25% of 3 per level after 4.

**Rimehorn Pasture** (Frost, spawner, Gold, 8 tiles, 110 gold)
- Unit: 1 x Rimehorn, melee, Piercing damage, Heavy armor. Health 800, damage 36 every 1.7s, range 3, speed 5.
- Ability: Trample: walks through enemies with less than a third of its health and slows them for 2 seconds.
- Path A, Frozen hooves: The first time it tramples an enemy, that enemy freezes for 1 second. Grows 25% of 1 per level after 4.
- Path B, Crushing hooves: The first time it tramples an enemy, it also deals 80% of its damage to it. Grows 25% of 0.8 per level after 4.

**Stormcrow Rookery** (Storm, spawner, Silver, 6 tiles, 75 gold)
- Unit: 4 x Stormcrow, flying, Piercing damage, Unarmored armor. Health 50, damage 7 every 0.8s, range 3, speed 9.5.
- Ability: Mob: deals 10% more damage for each other Stormcrow on the same target.
- Path A, Murder of crows: Mob rises from 10% to 18%. Grows 25% of 0.18 per level after 4.
- Path B, Eye peck: Enemies hit miss 20% of their attacks for 3 seconds. Grows 25% of 0.2 per level after 4.

**Burrowback Sett** (Earth, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 1 x Burrowback, melee, Slashing damage, Heavy armor. Health 295, damage 20 every 1.3s, range 2.5, speed 5.5.
- Ability: Tunnel: once the front lines meet, digs under the enemy front line and comes up behind it.
- Path A, Cave-in: Coming up stuns the enemies around it (up to 3) for 1.5 seconds. Grows 25% of 1.5 per level after 4.
- Path B, Packed earth: Comes up with a shield worth 40% of its health. Grows 25% of 0.4 per level after 4.

**Duskpanther Thicket** (Shadow, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 1 x Duskpanther, melee, Slashing damage, Medium armor. Health 180, damage 21 every 1s, range 2.5, speed 8.5.
- Ability: Pounce: its first hit on each enemy deals double damage.
- Path A, Long leap: Pounces on new enemies from up to 7 m away. Does not grow.
- Path B, Savage pounce: Pounce deals triple damage. Grows 25% of 1 per level after 4.

**Sunmane Rock** (Light, aura, Silver, 2 tiles, 60 gold)
- Ability: Pride: units from touching spawners have 4% more health and damage for each different spawner it touches.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Great pride: The bonus rises from 4% to 7% for each different spawner. Grows 25% of 0.07 per level after 4.
- Path B, Swift pride: Units also attack 3% faster for each different spawner. Grows 25% of 0.03 per level after 4.

## Automata

**Furnace Works** (Fire, spawner, Gold, 8 tiles, 110 gold)
- Unit: 1 x Furnace Golem, melee, Siege damage, Heavy armor. Health 640, damage 38 every 1.8s, range 3, speed 4.5.
- Ability: Meltdown: below 30% health it deals double damage but burns itself.
- Path A, Overheat: Meltdown starts below 50% health. Does not grow.
- Path B, Core blast: Explodes when it dies for 150 damage (up to 3 enemies). Grows 25% of 150 per level after 4.

**Coldsteel Press** (Frost, spawner, Bronze, 4 tiles, 50 gold)
- Unit: 2 x Coldsteel Sentry, ranged, Piercing damage, Medium armor. Health 75, damage 8 every 1.1s, range 15, speed 5.
- Ability: Lock on: each shot in a row at the same enemy deals 10% more damage, up to 100%.
- Path A, Frost rounds: Every 5th shot in a row at the same enemy freezes it for 1 second. Grows 25% of 1 per level after 4.
- Path B, Quick relock: A new target keeps half of the lock. Does not grow.

**Sparkwright Shop** (Storm, spawner, Silver, 6 tiles, 75 gold)
- Unit: 2 x Spark Drone, flying, Magic damage, Light armor. Health 80, damage 15 every 1.2s, range 9, speed 7.
- Ability: Relay: for each other drone nearby, its hits jump to one more enemy (up to 3 in all) for 50% damage.
- Path A, Strong relay: Jumps deal 80% damage instead of 50%. Grows 25% of 0.8 per level after 4.
- Path B, Short circuit: Every 4th hit stuns the target for 0.8 seconds. Grows 25% of 0.8 per level after 4.

**Cobble Mill** (Earth, spawner, Bronze, 3 tiles, 50 gold)
- Unit: 3 x Cobblekin, melee, Siege damage, Heavy armor. Health 95, damage 9 every 1.2s, range 2.5, speed 5.5.
- Ability: Reassemble: when two Cobblekin fall close together, one rises again at full health.
- Path A, Solid bond: The one that rises has 60% more health and damage. Grows 25% of 0.6 per level after 4.
- Path B, Loose stones: Rising stuns the enemies around it (up to 3) for 1 second. Grows 25% of 1 per level after 4.

**Mirrorworks** (Shadow, spawner, Silver, 6 tiles, 75 gold)
- Unit: 1 x Decoy, melee, Slashing damage, Heavy armor. Health 480, damage 17 every 1.3s, range 2.5, speed 6.
- Ability: Lure: enemies that attack from range must shoot a Decoy in reach first.
- Path A, Mirror shards: Ranged attackers take 30% of their damage back. Grows 25% of 0.3 per level after 4.
- Path B, Smoke and glass: When a Decoy dies, your units near it can't be targeted for 2 seconds. Grows 25% of 2 per level after 4.

**Beacon Relay** (Light, aura, Bronze, 1 tile, 55 gold)
- Ability: Charged shells: the first unit each touching spawner sends in a round gets a shield worth 40% of its health.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Spare shells: The first 2 units get the shield. Does not grow.
- Path B, Live shells: Units deal 25% more damage while they have a shield. Grows 25% of 0.25 per level after 4.

## Summoned units
- The Headsman: melee, Slashing damage, Heavy armor. Health 700, damage 55 every 1.6s.
- The Ashen Warlord: melee, Slashing damage, Heavy armor. Health 1, damage 60 every 1.4s.
- Skeleton: melee, Slashing damage, Unarmored armor. Health 40, damage 5 every 1.1s.
- Flung Goblin: melee, Slashing damage, Unarmored armor. Health 30, damage 5 every 1s.
- Bone Colossus: melee, Siege damage, Heavy armor. Health 900, damage 45 every 1.6s.
- Greater Demon: melee, Magic damage, Heavy armor. Health 700, damage 50 every 1.5s.
