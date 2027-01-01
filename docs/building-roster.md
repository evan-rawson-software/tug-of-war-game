# Building roster (generated from godot/data/game_data.json)

Do not edit by hand: run `godot --headless --path . -s godot/bots/make_roster.gd`. Most numbers are placeholders chosen so the game plays; `docs/numbers.md` says which ones Evan decided. The eight factions have 60 buildings (50 spawners and 10 auras); each commander's own building and the unique ones come after them. Every building but the heroes' has two upgrade paths, picked at level 4 in battle (Evan approved the draft on 2026-12-19).

## Numbers for every battle
- Round length 26 seconds. Starting gold 1500. Base income 400 in round 1, growing by 50 every round.
- Gold mine: +150 gold a round per level, up to level 8; upgrade costs 600 then +300 per level.
- Tower: 4000 life, 45 damage every 0.7 seconds, range 28. Upgrade: +600 life and +15 damage for the first level, each later level giving 70% of the one before; costs 400 a level, up to level 6.
- The tower's element, picked at level 1: it counts as one building of that element, and its shots carry the effect. Fire: Shots also hit up to 2 enemies beside the target for 30% damage. Frost: Shots slow the target by 30%. Storm: Shots have a 25% chance to hit 2 more enemies for 50% damage. Earth: Shots shield the ally nearest the target. Shadow: Shots make the target miss 50% of its attacks. Light: Shots heal the most hurt ally near the tower.
- The tower's faction, picked at level 3 out of those you brought: it counts as one building of that faction.
- Structure armor: Siege deals 150% to towers, everything else 100%.
- Lane: 120 long and 14 wide. Units have body size and cannot overlap on the same layer (ground or air).
- Grid: 8 by 8, with 36 tiles open. It never grows. Each commander has a base of their own: Magra Thousand-Tents 44, Ser Odrane 28, Ilvane Towersong 40, Hadrum the Patient 36, Ysolt Gravetithe 40, Pell Patternmaker 36, Ozrith Manyskin 34, Fenja Wildwhistle 36, Veyra Coinkeeper 36, Oren Highwater 36.
- Building levels: no cap. Each level adds 30% of base unit health and damage, times a quarter more, the same for every unit; upgrades add no units. Level cost is 60% of base price, rising by 25% per level. Auras give affected units +10% health and damage per level.
- Upgrade paths: level 4 (or arriving at it) picks path A or B for the battle. After the pick each level also adds 25% of the path's number (placeholder); paths marked "does not grow" have no number to scale. Splash, chain and area effects stay within the 3-enemy splash cap.
- Every building arrives at level 1, but for Ser Odrane's and, in Endless, a Perfect one that was upgraded. An upgrade between battles rolls its health and damage again, at least 2 colours better (run layer).
- Copies cost the same as the first. Selling refunds in full in the phase placed, 50% later.
- You bring your whole deck, each building to be placed once.

## Count bonuses and level-6 perks
- Humans, Discipline. At 2: Human units take 25% less damage. At 4: All your units take 35% less damage. At 6, Veterans: your units get +30% health and damage for each round they survive.
- Elves, Swiftness. At 2: Elf units attack 55% faster. At 4: All your units move and attack 55% faster. At 6, Double Strike: every 2nd attack hits twice.
- Dwarves, Master Craft. At 2: Dwarf buildings cost 20% less to upgrade. At 4: All your buildings cost 25% less to upgrade. At 6, Masterwork: your first upgrade each round is free, up to Lv 3.
- Orcs, Warband. At 2: Orc units get +30% health and damage. At 4: All your units get +40% health and damage. At 6, War Drums: every 3rd round, your buildings spawn 1 more unit.
- Undead, Reanimation. At 2: Undead units have a 50% chance to revive as a Skeleton with 70% of their health and damage. At 4: All your units have an 85% chance to revive as a Skeleton with 70% of their health and damage. At 6, Bone Colossus: every 30 deaths on either side, a giant joins your army.
- Demons, Terror. At 2: Enemies near your Demon units deal 35% less damage. At 4: Enemies near any of your units deal 55% less damage. At 6, Hellgate: every 3rd round, a Greater Demon joins your army.
- Beastkin, Open Range. At 2: Beastkin units deal +6% damage per empty tile adjacent to their building (max +36%). At 4: All your units deal +12% damage per empty tile adjacent to their building (max +72%). At 6, Stampede: every 3rd round, your units move and attack twice as fast for the first 12s.
- Automata, Assembly Line. At 2: Copies count. Automata units get +12% health and damage per copy. At 4: All your units get +18% health and damage per copy of their building. At 6, Overclock: every 2nd round, your best building spawns twice.
- Dragonkin, Dragon's Wrath. At 2: Dragonkin units deal more damage as their health drops (max +50%). At 4: All your units deal more damage as their health drops (max +75%). At 6, Dragon form: each round, your strongest unit becomes a Dragon with ×2 health and damage.
- Tidefolk, Rising Tide. At 2: Tidefolk units heal 6% health every 5s. At 4: All your units heal 10% health every 5s. At 6, High tide: the wave also hits every enemy for 6% of its health.
- Fire, Wildfire. At 2: Fire units also hit 2 enemies beside the target for 50% damage. At 4: All your units also hit 2 enemies beside the target for 90% damage. At 6, Conflagration: enemies killed by those side hits explode.
- Frost, Chill. At 2: Frost units slow enemies by 50%. At 4: All your units slow enemies by 75%. At 6, Shatter: an enemy slowed 5 times freezes and takes ×2 damage.
- Storm, Chain Lightning. At 2: Storm units have a 40% chance to hit 2 more enemies for 50% damage. At 4: All your units have a 65% chance to hit 2 more enemies for 50% damage. At 6, Thunderhead: every 3s, lightning hits the enemy with the most health.
- Earth, Stoneskin. At 2: Earth units spawn with a shield worth 45% of their health. At 4: All your units spawn with a shield worth 90% of their health. At 6, Living Stone: shields refill every round.
- Shadow, Evasion. At 2: Shadow units dodge 30% of attacks. At 4: All your units dodge 40% of attacks. At 6, Ambush: after a dodge, the next attack deals ×3 damage.
- Light, Divine Shield. At 2: Light units survive their first killing blow and take no damage for 1.5s. At 4: All your units survive their first killing blow and take no damage for 1.5s. At 6, Radiant Burst: surviving a killing blow also heals nearby allies and hurts nearby enemies.
- Aether, Starlight. At 1: Aether units get +5% health and damage each round (max +60%). At 2: All your units get +5% health and damage each round (max +60%). At 3, Supernova: all your units get +10% health and damage each round (max +120%).

## Humans

**Ember Range** (Fire, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 2 x Ember Archer, ranged, Piercing damage, Medium armor. Health 34, damage 7.2 every 1.2s, range 16, speed 6. Bounty 22 gold.
- Ability: Mark: Enemies hit take +30% damage from melee units for 3s.
- Path A, Opening volley: Each round starts with a shot at up to 3 enemies in range. Grows 25% of 1 per level after 4.
- Path B, Fire arrows: Hits also burn for 3s. Grows 25% of 3 per level after 4.

**Winterguard Keep** (Frost, spawner, Gold, 6 tiles, 1100 gold)
- Unit: 2 x Winterguard Knight, melee, Slashing damage, Heavy armor. Health 560, damage 14.4 every 1.3s, range 2.5, speed 5.5. Bounty 50 gold.
- Ability: Taunt: Every 6s, up to 3 nearby enemies must attack it for 3s.
- Path A, Frozen last stand: On death, freezes up to 3 nearby enemies for 2s. Grows 25% of 2 per level after 4.
- Path B, Shield wall: Takes 30% less damage from ranged and caster units. Grows 25% of 0.3 per level after 4.

**Thunderhoof Stables** (Storm, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 1 x Thunder Rider, melee, Piercing damage, Heavy armor. Health 170, damage 18.4 every 1.2s, range 2.5, speed 9. Bounty 44 gold.
- Ability: Thunder charge: First hit stuns for 1s.
- Path A, Thunderclap: The stun hits up to 3 enemies. Grows 25% of 1 per level after 4.
- Path B, Ride through: After its first hit, runs past the front line to attack the back line. Does not grow.

**Pikeyard** (Earth, spawner, Bronze, 3 tiles, 500 gold)
- Unit: 2 x Pikeman, melee, Piercing damage, Heavy armor. Health 80, damage 7.2 every 1.1s, range 3.5, speed 5.5. Bounty 22 gold.
- Ability: Set spears: The first enemy to reach it takes ×2 damage and is knocked back. Can hit flyers.
- Path A, Bristling line: Set spears is ready again every 5s. Grows 25% of 5 per level after 4.
- Path B, Skyguard: ×2 damage to flyers. Grows 25% of 1 per level after 4.

**Spymaster's Lodge** (Shadow, aura, Silver, 2 tiles, 500 gold)
- Ability: Stealth: Units from adjacent buildings can't be targeted until they attack.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Backstab: Their first attack deals ×2 damage. Grows 25% of 1 per level after 4.
- Path B, Wider net: Also affects diagonal buildings. Does not grow.

**Chapter of Dawn** (Light, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Paladin, melee, Slashing damage, Heavy armor. Health 392, damage 12.8 every 1.3s, range 2.5, speed 5.5. Bounty 68 gold.
- Ability: Consecrate: Every 8s, nearby allies take 30% less damage for 3s.
- Path A, Holy ground: Also heals them for 10% of their health. Grows 25% of 0.1 per level after 4.
- Path B, Avenger: When a nearby ally dies, deals ×2 damage for 3s. Grows 25% of 3 per level after 4.

## Dwarves

**Flamecaster Foundry** (Fire, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Firebrand, caster, Magic damage, Heavy armor. Health 131, damage 26 every 1s, range 6, speed 4.5. Bounty 68 gold.
- Ability: Flame spray: Attacks hit up to 3 enemies in front.
- Path A, Molten ground: Attacks leave burning ground for 3s. Grows 25% of 3 per level after 4.
- Path B, Long flames: +50% range. Grows 25% of 0.5 per level after 4.

**Frostbreaker Hall** (Frost, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 1 x Frostbreaker, melee, Siege damage, Heavy armor. Health 195, damage 26 every 1.8s, range 2.5, speed 4.5. Bounty 44 gold.
- Ability: Vulnerable: Enemies hit take +25% damage for 3s.
- Path A, Shatterstrike: Hits up to 2 more enemies beside the target for 50% damage. Grows 25% of 0.5 per level after 4.
- Path B, Unstoppable: Moves 30% faster. Can't be slowed or stunned. Grows 25% of 0.3 per level after 4.

**Lightning Rod** (Storm, aura, Bronze, 1 tile, 550 gold)
- Ability: Chain: Units from adjacent buildings also hit 1 more enemy for 25% damage.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Overcharge: Chains to 2 enemies instead of 1. Grows 25% of 0.25 per level after 4.
- Path B, Live wire: Units from adjacent buildings have +15% attack speed. Grows 25% of 0.15 per level after 4.

**Stonebreaker Gate** (Earth, spawner, Gold, 6 tiles, 1100 gold)
- Unit: 1 x Earthshaker, melee, Siege damage, Heavy armor. Health 696, damage 43 every 1.7s, range 3, speed 4.5. Bounty 98 gold.
- Ability: Quake: Hits slow the enemies around the target for 2s.
- Path A, Aftershock: Every 3rd hit stuns up to 3 enemies for 1s. Grows 25% of 1 per level after 4.
- Path B, Living stone: Has a 20% health shield that refills each round. Grows 25% of 0.2 per level after 4.

**Runecaster's Vault** (Shadow, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 1 x Runecaster, caster, Magic damage, Medium armor. Health 74, damage 26 every 2s, range 15, speed 4.5. Bounty 44 gold.
- Ability: Weaken: Enemies hit deal 25% less damage for 3s.
- Path A, Rune of Binding: Hits also slow by 30%. Grows 25% of 0.3 per level after 4.
- Path B, Spreading rune: Also weakens 2 enemies near the target. Does not grow.

**Dawnfire Battery** (Light, spawner, Silver, 5 tiles, 950 gold)
- Unit: 1 x Dawn Cannon, siege, Siege damage, Heavy armor. Health 152, damage 122 every 4.5s, range 24, speed 3.5. Bounty 86 gold.
- Ability: Breach shot: 60% splash damage to 2 more enemies. Every 3rd tower shot: ×3 damage. Can't hit flyers.
- Path A, Heavy shells: 120% splash damage. Grows 25% of 1.2 per level after 4.
- Path B, Flak: Can hit flyers. Does not grow.

## Elves

**Sunfire Circle** (Fire, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Flame Adept, caster, Magic damage, Unarmored armor. Health 27, damage 9.6 every 1.2s, range 14, speed 7. Bounty 22 gold.
- Ability: Burn: Enemies hit burn for 3s.
- Path A, Wildfire: Burning enemies explode on death, hitting up to 3 enemies. Grows 25% of 2 per level after 4.
- Path B, Phoenix: The first Adept to die each round revives at full health. Does not grow.

**Frostwing Aerie** (Frost, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 3 x Frostwing, flying, Slashing damage, Light armor. Health 22, damage 5.6 every 0.8s, range 3, speed 11. Bounty 14 gold.
- Ability: Dive: Once the front lines meet, flies over them to attack the back line.
- Path A, Frostbite: First hit freezes for 1s. Grows 25% of 1 per level after 4.
- Path B, Sky screen: Attacks flyers first, for ×2 damage. Grows 25% of 1 per level after 4.

**Stormbow Lodge** (Storm, spawner, Silver, 5 tiles, 750 gold)
- Unit: 3 x Stormbow, ranged, Piercing damage, Light armor. Health 22, damage 5.6 every 0.9s, range 18, speed 7. Bounty 22 gold.
- Ability: Pierce: Arrows also hit the enemy behind the target for 60% damage.
- Path A, Storm arrows: Arrows hit 2 enemies behind the target. Grows 25% of 0.6 per level after 4.
- Path B, Longbow: +40% range. Grows 25% of 0.4 per level after 4, until level 5.

**Heartwood Grove** (Earth, aura, Silver, 5 tiles, 700 gold)
- Ability: Regeneration: Units from adjacent buildings heal 2% of their health per second.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Deep roots: Heals 4% per second. Grows 25% of 0.04 per level after 4.
- Path B, Barkskin: Units from adjacent buildings take 20% less Piercing and Slashing damage. Grows 25% of 0.2 per level after 4.

**Nightblade Den** (Shadow, spawner, Bronze, 3 tiles, 500 gold)
- Unit: 1 x Nightblade, melee, Slashing damage, Medium armor. Health 37, damage 20 every 0.7s, range 2.5, speed 9. Bounty 46 gold.
- Ability: Shadowstep: Teleports to the enemy back line. Dodges a hit every 5s.
- Path A, Execute: ×2 damage to enemies below 30% health. Grows 25% of 1 per level after 4.
- Path B, Bleed: Hits deal another 20% damage over 3s. Grows 25% of 0.2 per level after 4.

**Moonwell** (Light, aura, Gold, 7 tiles, 1600 gold)
- Ability: Moonrise: The strongest adjacent building spawns twice each round.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Full moon: The extra units have +20% health. Grows 25% of 0.2 per level after 4.
- Path B, Twin wells: The 2nd strongest adjacent building spawns twice too. Does not grow.

## Orcs

**Doomflinger Pit** (Fire, spawner, Gold, 6 tiles, 1100 gold)
- Unit: 1 x Doomflinger, siege, Siege damage, Unarmored armor. Health 99, damage 86 every 3s, range 22, speed 4. Bounty 100 gold.
- Ability: Goblin toss: 60% splash damage to 2 more enemies. Every 2nd shot spawns a goblin. Can't hit flyers.
- Path A, Goblin rain: Every shot spawns a goblin. Does not grow.
- Path B, Burning pitch: Shots leave burning ground for 3s. Grows 25% of 3 per level after 4.

**Frostfang Kennels** (Frost, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Frost Wolf, melee, Slashing damage, Light armor. Health 112, damage 11.2 every 0.9s, range 2.5, speed 9. Bounty 22 gold.
- Ability: Howl: Every 6s, nearby wolves deal +30% damage for 3s.
- Path A, Pack hunt: Howl affects all nearby allies. Does not grow.
- Path B, Hamstring: Hits slow by 30%. Grows 25% of 0.3 per level after 4.

**Wyvern Roost** (Storm, spawner, Silver, 5 tiles, 750 gold)
- Unit: 2 x Wyvern Rider, flying, Piercing damage, Light armor. Health 59, damage 12.8 every 1s, range 10, speed 9. Bounty 34 gold.
- Ability: Harpoon: Every 3rd attack on a flyer deals ×3 damage.
- Path A, Dive bomb: Each rider's first attack deals ×3 damage. Grows 25% of 2 per level after 4.
- Path B, Net throw: Every 3rd hit stuns for 1s. Grows 25% of 1 per level after 4.

**Grunt Warrens** (Earth, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 4 x Grunt, melee, Slashing damage, Unarmored armor. Health 56, damage 7.2 every 1s, range 2.5, speed 6.5. Bounty 12 gold.
- Ability: Bloodlust: +15% damage per kill (max +150%).
- Path A, Blood frenzy: Its Grunts' kills also give your other Grunts +10% damage. Grows 25% of 0.1 per level after 4.
- Path B, War cry: Its Grunts' kills heal all nearby Grunts for 10% health. Grows 25% of 0.1 per level after 4.

**Headhunter Camp** (Shadow, spawner, Silver, 5 tiles, 750 gold)
- Unit: 3 x Headhunter, ranged, Piercing damage, Light armor. Health 26, damage 10.4 every 1.1s, range 15, speed 6.5. Bounty 22 gold.
- Ability: Snipe: Attacks the back line first.
- Path A, Trophies: Each kill by its Headhunters gives them all +5% damage this battle. Grows 25% of 0.05 per level after 4.
- Path B, Poison darts: Hits poison for another 30% damage over 3s. Grows 25% of 0.3 per level after 4.

**Ironhide Stockade** (Light, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 3 x Ironhide, melee, Slashing damage, Heavy armor. Health 101, damage 2.4 every 1.2s, range 2.5, speed 5.5. Bounty 16 gold.
- Ability: Thorns: For 2s of every 5s, melee attackers take 60% of their damage back.
- Path A, Barbed hide: Attackers take 120% back. Grows 25% of 1.2 per level after 4.
- Path B, Taunt: Enemies must always attack it first. Does not grow.

## Undead

**Cinder Crypt** (Fire, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Cinder Ghoul, melee, Slashing damage, Medium armor. Health 91, damage 4.8 every 1.2s, range 2.5, speed 5. Bounty 22 gold.
- Ability: Cinderburst: Explodes on death, hitting up to 3 enemies.
- Path A, Bigger blast: The explosion is 50% bigger and deals +50% damage. Grows 25% of 0.5 per level after 4.
- Path B, Ash cloud: The explosion makes up to 3 enemies miss 30% of their attacks for 3s. Grows 25% of 0.3 per level after 4.

**Bone Chill Obelisk** (Frost, aura, Silver, 1 tile, 800 gold)
- Ability: Undying: Units from adjacent buildings revive once as a Skeleton with 70% health and damage.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Bone army: Those Skeletons have ×2 health. Grows 25% of 1 per level after 4.
- Path B, Grave chill: Units from adjacent buildings slow up to 3 enemies for 2s when they die. Grows 25% of 2 per level after 4.

**Barrow of Wights** (Storm, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Wight, melee, Slashing damage, Light armor. Health 99, damage 12.8 every 1.1s, range 2.5, speed 5.5. Bounty 22 gold.
- Ability: Lifesteal: Heals for 30% of the damage it deals.
- Path A, Soul siphon: Heals for 60%. Grows 25% of 0.6 per level after 4.
- Path B, Shared blood: Also heals the most hurt ally nearby for the same amount. Does not grow.

**Boneyard** (Earth, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Bonehurler, siege, Siege damage, Medium armor. Health 96, damage 54 every 3.4s, range 22, speed 3.5. Bounty 68 gold.
- Ability: Grave shot: 50% splash damage to 2 more enemies. Its kills become your Skeletons. Can't hit flyers.
- Path A, Bone shrapnel: Its Skeletons explode on death, hitting up to 3 enemies. Grows 25% of 16 per level after 4.
- Path B, Plague shot: Shots leave a poison cloud for 3s. Grows 25% of 3 per level after 4.

**Wraithspire** (Shadow, spawner, Gold, 5 tiles, 1100 gold)
- Unit: 2 x Wraith, flying, Magic damage, Unarmored armor. Health 85, damage 13.6 every 1.2s, range 8, speed 8.5. Bounty 50 gold.
- Ability: Soul harvest: Each kill gives Wraiths you spawn later +2% health and damage (max +100%).
- Path A, Endless hunger: +4% health and damage per kill. Grows 25% of 0.04 per level after 4.
- Path B, Phase: Dodges 30% of Piercing and Slashing attacks. Grows 25% of 0.3 per level after 4.

**Pale Sanctum** (Light, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 1 x Pale Priest, caster, Magic damage, Unarmored armor. Health 70, damage 16.8 every 1.6s, range 14, speed 5. Bounty 44 gold.
- Ability: Mend: Each attack also heals the most hurt ally nearby.
- Path A, Mass mend: Also heals 2 more allies for 50%. Grows 25% of 0.5 per level after 4.
- Path B, Dark rite: Healed allies deal +20% damage for 2s. Grows 25% of 0.2 per level after 4.

## Demons

**Brimstone Altar** (Fire, aura, Silver, 4 tiles, 600 gold)
- Ability: Pact: Units from adjacent buildings have +35% damage and −20% health.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Hellfire: +55% damage. Grows 25% of 0.55 per level after 4.
- Path B, Bound pact: +25% damage, and no lost health. Grows 25% of 0.25 per level after 4.

**Rimefiend Gallery** (Frost, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Rimefiend, ranged, Piercing damage, Light armor. Health 82, damage 29 every 1.5s, range 17, speed 6. Bounty 68 gold.
- Ability: Ice spikes: Hits slow by 30%.
- Path A, Frozen solid: Every 4th hit freezes for 1.5s. Grows 25% of 1.5 per level after 4.
- Path B, Ice lance: Hits also strike the enemy behind the target for 60% damage. Grows 25% of 0.6 per level after 4.

**Tempest Throne** (Storm, spawner, Gold, 6 tiles, 1100 gold)
- Unit: 1 x Storm Tyrant, caster, Magic damage, Unarmored armor. Health 134, damage 54 every 2.2s, range 16, speed 5. Bounty 100 gold.
- Ability: Tempest: 100% splash damage to 2 more enemies. +10% damage per attack, resets each round.
- Path A, Eye of the storm: The bonus damage no longer resets each round. Does not grow.
- Path B, Thunderstruck: Every 4th hit stuns for 1s. Grows 25% of 1 per level after 4.

**Gargoyle Perch** (Earth, spawner, Bronze, 1 tile, 500 gold)
- Unit: 1 x Gargoyle, flying, Siege damage, Heavy armor. Health 125, damage 18 every 1.8s, range 3, speed 9. Bounty 44 gold.
- Ability: Tower breaker: Deals ×2 damage to towers.
- Path A, Stone form: Takes 25% less damage. Grows 25% of 0.25 per level after 4.
- Path B, Crushing dive: First hit on each target deals +60% damage. Grows 25% of 0.6 per level after 4.

**Imp Warren** (Shadow, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 3 x Shade Imp, melee, Slashing damage, Unarmored armor. Health 74, damage 6.4 every 0.8s, range 2.5, speed 8.5. Bounty 16 gold.
- Ability: Trap: Each round, each Imp lays a trap (max 6): damages and stuns a ground enemy for 1.5s.
- Path A, Wide snares: Traps hit up to 3 enemies. Does not grow.
- Path B, Soul feast: Heals 20% health when an enemy dies nearby. Grows 25% of 0.2 per level after 4.

**Fallen Bastion** (Light, spawner, Bronze, 5 tiles, 600 gold)
- Unit: 1 x Fallen Lancer, melee, Piercing damage, Heavy armor. Health 200, damage 17.6 every 1.4s, range 2.5, speed 6.5. Bounty 54 gold.
- Ability: Chain hook: Once a round, pulls the strongest back-line enemy to it.
- Path A, Iron chains: Gains a 40% health shield when it hooks. Grows 25% of 0.4 per level after 4.
- Path B, Hard landing: The hook deals ×6 damage. Grows 25% of 5 per level after 4.

## Beastkin

**Cinderfox Burrow** (Fire, spawner, Bronze, 3 tiles, 500 gold)
- Unit: 3 x Cinderfox, melee, Slashing damage, Medium armor. Health 66, damage 6.4 every 0.9s, range 2.5, speed 8. Bounty 14 gold.
- Ability: Ember trail: Leaves burning ground behind it when near enemies.
- Path A, Lingering embers: The fire burns 2s longer. Grows 25% of 2 per level after 4.
- Path B, Last spark: On death, leaves burning ground for 3s. Grows 25% of 3 per level after 4.

**Rimehorn Pasture** (Frost, spawner, Gold, 7 tiles, 1100 gold)
- Unit: 1 x Rimehorn, melee, Piercing damage, Heavy armor. Health 1192, damage 31 every 1.7s, range 3, speed 5. Bounty 100 gold.
- Ability: Trample: Walks over enemies that have under a third of its own health, slowing them for 2s.
- Path A, Frozen hooves: The first trample on each enemy freezes it for 1s. Grows 25% of 1 per level after 4.
- Path B, Crushing hooves: The first trample on each enemy also hits for 80% damage. Grows 25% of 0.8 per level after 4.

**Stormcrow Rookery** (Storm, spawner, Silver, 5 tiles, 750 gold)
- Unit: 4 x Stormcrow, flying, Piercing damage, Unarmored armor. Health 27, damage 5.6 every 0.8s, range 3, speed 10.5. Bounty 18 gold.
- Ability: Mob: +10% damage per other Stormcrow on the same target (max +80%).
- Path A, Murder of crows: +18% damage per other Stormcrow (max +144%). Grows 25% of 0.18 per level after 4.
- Path B, Eye peck: Enemies hit miss 20% of their attacks for 3s. Grows 25% of 0.2 per level after 4.

**Burrowback Sett** (Earth, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 1 x Burrowback, melee, Slashing damage, Heavy armor. Health 123, damage 25 every 1.3s, range 2.5, speed 5.5. Bounty 44 gold.
- Ability: Tunnel: Once, digs under the enemy front line and comes up behind it.
- Path A, Cave-in: Coming up stuns up to 3 enemies for 1.5s. Grows 25% of 1.5 per level after 4.
- Path B, Packed earth: Comes up with a 40% health shield. Grows 25% of 0.4 per level after 4.

**Duskpanther Thicket** (Shadow, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 1 x Duskpanther, melee, Slashing damage, Medium armor. Health 78, damage 26 every 1s, range 2.5, speed 8.5. Bounty 44 gold.
- Ability: Pounce: First hit on each enemy deals ×2 damage. Can't be targeted for 1s after it.
- Path A, Long leap: Leaps at new enemies from up to 7 range. Does not grow.
- Path B, Savage pounce: Pounce deals ×3 damage. Grows 25% of 1 per level after 4.

**Sunmane Rock** (Light, aura, Silver, 2 tiles, 600 gold)
- Ability: Pride: Units from adjacent buildings: +4% health and damage per different unit among them.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Great pride: +7% health and damage per different unit. Grows 25% of 0.07 per level after 4.
- Path B, Swift pride: Also +3% attack speed per different unit. Grows 25% of 0.03 per level after 4.

## Automata

**Furnace Works** (Fire, spawner, Gold, 7 tiles, 1100 gold)
- Unit: 1 x Furnace Golem, melee, Siege damage, Heavy armor. Health 632, damage 57 every 1.8s, range 3, speed 4.5. Bounty 100 gold.
- Ability: Meltdown: Below 30% health, deals ×2 damage but burns itself.
- Path A, Overheat: Meltdown starts below 50% health. Does not grow.
- Path B, Core blast: Explodes on death for 120 damage, hitting up to 3 enemies. Grows 25% of 120 per level after 4.

**Coldsteel Press** (Frost, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Coldsteel Sentry, ranged, Piercing damage, Medium armor. Health 38, damage 7.2 every 1.1s, range 15, speed 5. Bounty 22 gold.
- Ability: Lock on: +10% damage per shot in a row at the same enemy (max +100%).
- Path A, Frost rounds: Every 5th shot in a row at the same enemy freezes it for 1s. Grows 25% of 1 per level after 4.
- Path B, Quick relock: Keeps 50% of the bonus when it changes target. Does not grow.

**Sparkwright Shop** (Storm, spawner, Silver, 5 tiles, 750 gold)
- Unit: 2 x Spark Drone, flying, Magic damage, Light armor. Health 42, damage 11.2 every 1.2s, range 9, speed 8.5. Bounty 34 gold.
- Ability: Relay: Hits chain to 1 enemy per nearby drone (max 2 enemies) for 50% damage.
- Path A, Strong relay: Chained hits deal 80% damage. Grows 25% of 0.8 per level after 4.
- Path B, Short circuit: Every 4th hit stuns for 0.8s. Grows 25% of 0.8 per level after 4.

**Cobble Mill** (Earth, spawner, Bronze, 3 tiles, 500 gold)
- Unit: 3 x Cobblekin, melee, Siege damage, Heavy armor. Health 85, damage 2.4 every 1.2s, range 2.5, speed 5.5. Bounty 16 gold.
- Ability: Reassemble: Each time 2 Cobblekin die close together, 1 revives.
- Path A, Solid bond: The revived one has +60% health and damage. Grows 25% of 0.6 per level after 4.
- Path B, Loose stones: Reviving stuns up to 3 nearby enemies for 1s. Grows 25% of 1 per level after 4.

**Mirrorworks** (Shadow, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Decoy, melee, Slashing damage, Heavy armor. Health 480, damage 8.8 every 1.3s, range 2.5, speed 6. Bounty 68 gold.
- Ability: Decoy: Ranged attackers must target it first.
- Path A, Mirror shards: Ranged attackers take 30% of their damage back. Grows 25% of 0.3 per level after 4.
- Path B, Mirror image: On death, leaves a copy with 50% health. Grows 25% of 0.5 per level after 4.

**Beacon Relay** (Light, aura, Bronze, 1 tile, 550 gold)
- Ability: Charged shells: Each round, the first unit from each adjacent building gets a 40% health shield.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Spare shells: The first 2 units get the shield. Does not grow.
- Path B, Live shells: Shielded units deal +25% damage. Grows 25% of 0.25 per level after 4.

## Dragonkin

**Hearth of Cinders** (Fire, aura, Silver, 2 tiles, 600 gold)
- Ability: Kindle: The first hit each round by units from adjacent buildings burns up to 3 enemies for 3s.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Lasting fire: Burns for 6s. Grows 25% of 6 per level after 4.
- Path B, Hot blood: Units from adjacent buildings deal +25% damage below half health. Grows 25% of 0.25 per level after 4.

**Rimescale Den** (Frost, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 1 x Rimescale, caster, Magic damage, Light armor. Health 62, damage 15 every 1.3s, range 13, speed 5.5. Bounty 44 gold.
- Ability: Breath: Attacks pierce 2 more enemies for 60% damage.
- Path A, Frost breath: Also slows enemies hit by 30%. Grows 25% of 0.3 per level after 4.
- Path B, Brittle: +40% damage to slowed and frozen enemies. Grows 25% of 0.4 per level after 4.

**Thunderdrake Roost** (Storm, spawner, Silver, 5 tiles, 750 gold)
- Unit: 2 x Thunderdrake, flying, Magic damage, Medium armor. Health 62, damage 11.5 every 1s, range 9, speed 9. Bounty 34 gold.
- Ability: Down to earth: Flyers it hits must fight on the ground for 3s.
- Path A, Crash: Flyers forced to land are stunned for 1s. Grows 25% of 1 per level after 4.
- Path B, Talons: +50% damage to flyers. Grows 25% of 0.5 per level after 4.

**Hoardguard Hall** (Earth, spawner, Gold, 7 tiles, 1100 gold)
- Unit: 1 x Hoardguard, melee, Slashing damage, Heavy armor. Health 900, damage 28 every 1.5s, range 3, speed 5. Bounty 100 gold.
- Ability: Golden scales: Once a round, below half health, gains a 40% health shield.
- Path A, Thick gold: The shield is worth 70% health. Grows 25% of 0.7 per level after 4.
- Path B, Shared hoard: Nearby allies also get a 20% health shield. Grows 25% of 0.2 per level after 4.

**Kobold Burrow** (Shadow, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 4 x Kobold, melee, Piercing damage, Light armor. Health 46, damage 6.4 every 0.9s, range 2.5, speed 7.5. Bounty 12 gold.
- Ability: Pack fury: When one dies, nearby Kobolds attack 40% faster for 3s.
- Path A, Blood fury: They also deal +40% damage. Grows 25% of 0.4 per level after 4.
- Path B, Play dead: The first Kobold to die each round revives at full health. Does not grow.

**Sunspear Terrace** (Light, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Sunspear, ranged, Piercing damage, Unarmored armor. Health 32, damage 8.6 every 1.3s, range 15, speed 6.5. Bounty 22 gold.
- Ability: First throw: First throw at each enemy deals ×2 damage.
- Path A, Blazing spear: First throws deal ×3 damage. Grows 25% of 1 per level after 4.
- Path B, Glare: First throws make the enemy miss 30% of its attacks for 3s. Grows 25% of 0.3 per level after 4.

## Tidefolk

**Boiling Vents** (Fire, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Steamcaller, caster, Magic damage, Light armor. Health 28, damage 9.6 every 1.2s, range 14, speed 6. Bounty 22 gold.
- Ability: Scald: Every 4th attack hits up to 3 enemies.
- Path A, Burning steam: Those enemies burn for 3s. Grows 25% of 3 per level after 4.
- Path B, High pressure: Scald on every 3rd attack. Does not grow.

**Icefin Grotto** (Frost, spawner, Bronze, 3 tiles, 500 gold)
- Unit: 1 x Icefin, melee, Piercing damage, Light armor. Health 62, damage 20 every 0.9s, range 2.5, speed 9. Bounty 44 gold.
- Ability: Cold ambush: Teleports to the enemy back line. Its first hit freezes for 1s.
- Path A, Slip away: After a kill, it can't be targeted for 1.5s. Grows 25% of 1.5 per level after 4.
- Path B, Deep cold: Freezes for 2s. Grows 25% of 2 per level after 4.

**Harpoon Battery** (Storm, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Harpoon Cannon, siege, Siege damage, Medium armor. Health 104, damage 52 every 3.2s, range 22, speed 3.5. Bounty 68 gold.
- Ability: Skewer: Bolts pierce 2 more enemies for 60% damage. Can't hit flyers.
- Path A, Barbs: Hits deal another 30% damage over 3s. Grows 25% of 0.3 per level after 4.
- Path B, Hull breaker: Every 3rd tower shot: ×3 damage. Grows 25% of 3 per level after 4.

**Crab Pens** (Earth, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 2 x Shellback, melee, Siege damage, Heavy armor. Health 140, damage 3.6 every 1.3s, range 2.5, speed 5. Bounty 22 gold.
- Ability: Shell: Takes 40% less damage from ranged and caster units.
- Path A, Crushing claws: Every 4th hit stuns for 1s. Grows 25% of 1 per level after 4.
- Path B, Regrowth: Heals 3% health per second. Grows 25% of 0.03 per level after 4.

**Abyssal Shrine** (Shadow, aura, Silver, 2 tiles, 600 gold)
- Ability: Dread: The first hit each round by units from adjacent buildings stuns for 1s.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Crushing depths: Stunned enemies take +25% damage for 3s. Grows 25% of 3 per level after 4.
- Path B, Darkness: Stunned enemies also miss 30% of attacks for 3s. Grows 25% of 0.3 per level after 4.

**Moonray Lagoon** (Light, spawner, Gold, 6 tiles, 1100 gold)
- Unit: 2 x Moonray, flying, Magic damage, Medium armor. Health 96, damage 13 every 1.2s, range 9, speed 8. Bounty 50 gold.
- Ability: Moon tide: Every 4s, heals the 3 most hurt allies nearby for 8% health.
- Path A, Moonshell: Also gives them a 10% health shield. Grows 25% of 0.1 per level after 4.
- Path B, Moonrise: They also attack 15% faster for 3s. Grows 25% of 0.15 per level after 4.

## Commander buildings

Each comes with its commander and is never on offer.

**Champion's Dais** (Humans Light, Ser Odrane, aura, Silver, 4 tiles, 600 gold)
- Ability: Champion: The strongest adjacent building merges its units into 1 giant, just as strong.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Second champion: The 2nd strongest adjacent building does too. Does not grow.
- Path B, Unbroken: Giants spawn with a 30% health shield. Grows 25% of 0.3 per level after 4.

**Mustering Field** (Orcs Storm, Magra Thousand-Tents, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 1 x Clansman, melee, Slashing damage, Light armor. Health 76, damage 9.6 every 1s, range 2.5, speed 7.5. Bounty 14 gold.
- Ability: Muster: Spawns 1 Clansman per 2 buildings in your base (max 5).
- Path A, War songs: +3% damage per different building in your base. Grows 25% of 0.03 per level after 4.
- Path B, Thick hides: Takes 25% less damage from ranged and caster units. Grows 25% of 0.25 per level after 4.

**Singing Spire** (Elves Light, Ilvane Towersong, spawner, Bronze, 4 tiles, 700 gold)
- Unit: 2 x Spiresinger, caster, Magic damage, Unarmored armor. Health 32, damage 7.2 every 1.2s, range 14, speed 7. Bounty 32 gold.
- Ability: Tower song: Every 6th hit, your tower also shoots the target, at any range. Has your tower's element.
- Path A, Chorus: Tower song on every 4th hit. Does not grow.
- Path B, Echoing note: The tower also shoots 1 more enemy near the target. Does not grow.

**Titan's Cradle** (Dwarves Earth, Hadrum the Patient, spawner, Silver, 7 tiles, 900 gold)
- Unit: 1 x Stone Titan, melee, Siege damage, Heavy armor. Health 800, damage 40 every 1.8s, range 3, speed 4.5. Bounty 180 gold.
- Ability: Slumber: Every 3rd round, spawns a Titan (+30% health and damage each time).
- Path A, Last tremor: On death, stuns up to 3 nearby enemies for 2s. Grows 25% of 2 per level after 4.
- Path B, Deep sleep: Each new Titan gains +50%. Grows 25% of 0.5 per level after 4.

**Paupers' Grave** (Undead Shadow, Ysolt Gravetithe, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 3 x Pauper, melee, Slashing damage, Unarmored armor. Health 48, damage 5.6 every 1s, range 2.5, speed 7.5. Bounty 10 gold.
- Ability: Mass grave: Spawns 1 more per 4 of your units that died last round (max +5).
- Path A, Deep grave: 1 more per 3 units that died (max +8). Does not grow.
- Path B, Burial coins: +20 gold when a Pauper dies. Does not grow.

**Casting Floor** (Automata Storm, Pell Patternmaker, spawner, Silver, 3 tiles, 750 gold)
- Unit: 2 x Blank, melee, Slashing damage, Medium armor. Health 76, damage 8 every 1.2s, range 2.5, speed 6. Bounty 14 gold.
- Ability: Recast: Spawns the same units as the strongest adjacent building.
- Path A, Finer mold: +15% health and damage. Grows 25% of 0.15 per level after 4.
- Path B, Plating: Its units spawn with a 30% health shield. Grows 25% of 0.3 per level after 4.

**Chimera Pit** (Demons Fire, Ozrith Manyskin, spawner, Silver, 4 tiles, 750 gold)
- Unit: 1 x Chimera, melee, Slashing damage, Medium armor. Health 256, damage 17.6 every 1.2s, range 2.5, speed 7. Bounty 70 gold.
- Ability: Chimera: Has every trait in your base.
- Path A, Many skins: +8% health and damage per trait it has. Grows 25% of 0.08 per level after 4.
- Path B, Raw power: Its traits are twice as strong. Does not grow.

**Whistler's Pen** (Beastkin Frost, Fenja Wildwhistle, spawner, Bronze, 5 tiles, 500 gold)
- Unit: 2 x Trapper, ranged, Piercing damage, Light armor. Health 30, damage 4.8 every 1.1s, range 13, speed 6.5. Bounty 18 gold.
- Ability: Litter: Also spawns one more of the enemy you tamed, at half health and damage.
- Path A, Twins: Spawns two more, not one. Does not grow.
- Path B, Good care: Tamed units have +25% health and damage. Grows 25% of 0.25 per level after 4.

**Coinwyrm Nest** (Dragonkin Earth, Veyra Coinkeeper, spawner, Silver, 5 tiles, 750 gold)
- Unit: 1 x Coinwyrm, flying, Slashing damage, Medium armor. Health 170, damage 20 every 1.1s, range 4, speed 8. Bounty 70 gold.
- Ability: Hoard: +5% health and damage per 1,000 gold spent on your base (max +60%).
- Path A, Greed: +8% health and damage per 1,000 gold (max +96%). Does not grow.
- Path B, Plunder: +30 gold per kill. Does not grow.

**Wavebreaker Pier** (Tidefolk Frost, Oren Highwater, spawner, Bronze, 4 tiles, 500 gold)
- Unit: 3 x Wavebreaker, melee, Slashing damage, Medium armor. Health 64, damage 6.6 every 1s, range 2.5, speed 6.5. Bounty 14 gold.
- Ability: Surge: Attacks twice as fast for 5s after Oren's wave.
- Path A, Long swell: Surge lasts 8s. Grows 25% of 8 per level after 4.
- Path B, Surf: The wave also gives them a 30% health shield. Grows 25% of 0.3 per level after 4.

## Hero buildings

Gold, one a faction, one of each a run. Each sends one hero, who learns an ability a level up to level 5 (docs/heroes.md).

**The Masked House** (Humans Shadow, spawner, Gold, 4 tiles, 1100 gold)
- Unit: 1 x Corvin Vale, melee, Piercing damage, Medium armor. Health 185, damage 38 every 0.8s, range 2.5, speed 9. Bounty 100 gold.
- Lv 1, Shadowstep: Teleports to the enemy back line. Dodges a hit every 5s.
- Lv 2, Riposte: After a dodge, his next hit deals ×3 damage.
- Lv 3, Execute: ×2 damage to enemies below 30% health.
- Lv 4, Vanish: Kills heal 25% health, and he can't be targeted for 1.5s.
- Lv 5, Kill chain: After a kill, teleports to the next back line enemy.

**The Storm Anvil** (Dwarves Storm, spawner, Gold, 5 tiles, 1100 gold)
- Unit: 1 x Brunna Thunderhand, melee, Siege damage, Heavy armor. Health 700, damage 43 every 1.6s, range 3, speed 4.5. Bounty 100 gold.
- Lv 1, Thunderclap: Every 4th hit stuns up to 3 enemies for 1s.
- Lv 2, Chain lightning: Hits jump to 2 more enemies for 25% damage.
- Lv 3, Unshakable: Can't be stunned, frozen or slowed.
- Lv 4, Hammer throw: Every 10s, ×2 damage and a 1s stun to the enemy with the most health.
- Lv 5, Thunderstorm: Thunderclap hits up to 5 enemies and also deals 50% damage.

**The Elder Oak** (Elves Earth, spawner, Gold, 4 tiles, 1100 gold)
- Unit: 1 x Linnea Greenbough, caster, Magic damage, Unarmored armor. Health 200, damage 66 every 1.4s, range 14, speed 6.5. Bounty 100 gold.
- Lv 1, Mend: Attacks also heal the most hurt ally nearby.
- Lv 2, Living armor: Every 6s, shields the front ally for 30% of its health.
- Lv 3, Roots: Every 4th hit stuns for 1.5s.
- Lv 4, Bloom: Mend also heals 2 more allies.
- Lv 5, Rebirth: The first 3 allies to die near her each round revive at 50% health.

**Stonejaw Hall** (Orcs Earth, spawner, Gold, 4 tiles, 1100 gold)
- Unit: 1 x Drogath Stonejaw, melee, Slashing damage, Medium armor. Health 550, damage 38 every 1.3s, range 3, speed 6. Bounty 100 gold.
- Lv 1, Cleave: Hits up to 2 more enemies for 50% damage.
- Lv 2, Blood feast: Heals for 25% of the damage he deals.
- Lv 3, Rage: Attacks up to 60% faster as his health drops.
- Lv 4, Collector: +4% health and damage per kill, all battle long (max +60%).
- Lv 5, Too angry to die: Once a round, can't die for 4s.

**The Rime Crypt** (Undead Frost, spawner, Gold, 4 tiles, 1100 gold)
- Unit: 1 x Morthen Coldgrave, caster, Magic damage, Unarmored armor. Health 165, damage 70 every 2s, range 15, speed 5. Bounty 100 gold.
- Lv 1, Ice burst: Hits also deal 60% damage to 2 enemies nearby.
- Lv 2, Bitter cold: Hits slow enemies by 30%.
- Lv 3, Raise dead: Enemies he kills rise as Skeletons.
- Lv 4, Blizzard: Every 8s, a storm damages and slows enemies for 4s.
- Lv 5, Deep freeze: Blizzard starts by freezing enemies for 2s.

**The Pyre Stage** (Demons Fire, spawner, Gold, 5 tiles, 1100 gold)
- Unit: 1 x Ixara Flamedancer, ranged, Slashing damage, Light armor. Health 135, damage 52 every 1.1s, range 14, speed 7. Bounty 100 gold.
- Lv 1, Burning glaives: Hits burn enemies for 3s.
- Lv 2, Piercing throw: Also hits 2 enemies behind the target for 60% damage.
- Lv 3, Fire dance: +8% attack speed per attack (max +80%). Resets each round.
- Lv 4, Combustion: Burning enemies explode on death for 20% of their health.
- Lv 5, Inferno: Every 8s, throws a glaive at up to 6 enemies at once.

**Sunfeather Eyrie** (Beastkin Light, spawner, Gold, 5 tiles, 1100 gold)
- Unit: 1 x Saela Sunfeather, flying, Piercing damage, Light armor. Health 185, damage 34 every 1.1s, range 10, speed 9. Bounty 100 gold.
- Lv 1, Sky hunter: ×2 damage to flyers.
- Lv 2, Blinding light: Hits make enemies miss 30% of attacks for 3s.
- Lv 3, Lead the flock: All your flyers deal +20% damage.
- Lv 4, Sun lance: Every 4th attack deals ×3 damage.
- Lv 5, Sunburst: Every 8s, blinds and damages 5 enemies and heals 5 allies.

**The Gilded Vault** (Automata Light, spawner, Gold, 6 tiles, 1100 gold)
- Unit: 1 x Aurum, melee, Siege damage, Heavy armor. Health 1100, damage 18 every 1.6s, range 3, speed 4.5. Bounty 100 gold.
- Lv 1, Taunt: Every 6s, up to 3 enemies must attack Aurum for 3s.
- Lv 2, Mirror plating: Ranged attackers take 40% of their damage back.
- Lv 3, Self-repair: Heals 2% of its health per second.
- Lv 4, Guardian field: Every 8s, shields nearby allies for 10% of Aurum's health.
- Lv 5, Rebuild: Once a round, revives at 50% health.

**The Ember Throne** (Dragonkin Fire, spawner, Gold, 5 tiles, 1100 gold)
- Unit: 1 x Kaelith Embermaw, melee, Magic damage, Heavy armor. Health 520, damage 38 every 1.4s, range 3, speed 6. Bounty 100 gold.
- Lv 1, Fire breath: Every 3rd hit burns up to 3 enemies for 3s.
- Lv 2, King's wrath: Deals up to +50% damage as his health drops.
- Lv 3, Burning scales: Melee attackers burn for 3s.
- Lv 4, Wings: Once a round, leaps to the enemy back line and burns up to 3 enemies.
- Lv 5, Dragon form: Once a round, below half health, heals 50% and deals ×1.5 damage.

**The Drowned Gate** (Tidefolk Shadow, spawner, Gold, 4 tiles, 1100 gold)
- Unit: 1 x Nereza Deepcaller, caster, Magic damage, Medium armor. Health 205, damage 48 every 1.4s, range 14, speed 5.5. Bounty 100 gold.
- Lv 1, Tentacles: Attacks also hit 2 enemies near the target for 50% damage.
- Lv 2, Drag under: Every 4th hit stuns for 1s.
- Lv 3, Ink cloud: Hits make enemies miss 25% of attacks for 3s.
- Lv 4, Grasp: Every 8s, pulls up to 3 back line enemies toward her.
- Lv 5, Kraken: Every 10s, 5 enemies with the most health take 150% damage and a 1s stun.

## Unique buildings

A run finds one at most (an Endless run one in each loop). They have no roll.

**The White Stag** (Beastkin Frost, spawner, Unique, 4 tiles, 500 gold)
- Unit: 1 x White Stag, melee, Slashing damage, Heavy armor. Health 236, damage 16 every 1.3s, range 2.5, speed 5.5. Bounty 46 gold.
- Ability: Last of its kind: +20% health and damage per empty place in your deck (max +60%).
- Path A, Great antlers: Hits up to 2 more enemies beside the target for 50% damage. Grows 25% of 0.5 per level after 4.
- Path B, Winter's end: On death, freezes up to 3 enemies for 2s. Revives once a round at full health. Grows 25% of 2 per level after 4.

**Widow's Lantern** (Undead Light, aura, Unique, 2 tiles, 500 gold)
- Ability: Vigil: Units that revive come back as themselves at 75% health, not as Skeletons.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Bright flame: They come back at full health. Does not grow.
- Path B, Last light: They take no damage for 2s after reviving. Grows 25% of 2 per level after 4.

**The Parley Stone** (Humans Earth, aura, Unique, 2 tiles, 750 gold)
- Ability: Truce: Your faction bonuses at 2 affect all your units. Faction bonuses at 4 and 6 are off.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Alliance: All your units have +6% health and damage per active faction bonus. Grows 25% of 0.06 per level after 4.
- Path B, Safe passage: Units from adjacent buildings have a 40% health shield that refills each round. Grows 25% of 0.4 per level after 4.

**The Beggar King's Hall** (Orcs Storm, aura, Unique, 5 tiles, 500 gold)
- Ability: Rabble: Every 2nd round, each Bronze building spawns 1 more unit. Silver and Gold buildings cost 50% more to build and upgrade.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Rags to riches: Units from Bronze buildings have +10% health and damage. Grows 25% of 0.1 per level after 4.
- Path B, Thick skins: Units from Bronze buildings take 50% less damage from ranged and caster units. Grows 25% of 0.5 per level after 4.

**The Golden Egg** (Dragonkin Fire, spawner, Unique, 2 tiles, 500 gold)
- Unit: 1 x Dragon, flying, Magic damage, Heavy armor. Health 240, damage 24 every 1.4s, range 6, speed 8. Bounty 46 gold.
- Ability: Dragonbirth: Hatches every 2nd round from round 4. +10% health and damage per other Dragonkin building (max +60%).
- Path A, Elder blood: +15% per other Dragonkin building (max +90%). Does not grow.
- Path B, Molten breath: Attacks burn up to 3 enemies for 3s. Grows 25% of 3 per level after 4.

**The Whirlpool** (Tidefolk Storm, aura, Unique, 3 tiles, 500 gold)
- Ability: Endless tide: Your Rising Tide wave comes every 2s and hits every enemy for 4% of its health.
- Support: every spawner it touches deals 15% more damage, and 10% more for each level. Supports on one spawner add up, to at most 50% more (placeholders).
- Path A, Flood: The wave also slows all enemies by 40% for 2s. Does not grow.
- Path B, Riptide: Waves hit for 8% of health. Grows 25% of 0.08 per level after 4.

## Summoned units
- The Headsman: melee, Slashing damage, Heavy armor. Health 560, damage 44 every 1.6s.
- The Ashen Warlord: melee, Slashing damage, Heavy armor. Health 1, damage 60 every 1.4s.
- Skeleton: melee, Slashing damage, Unarmored armor. Health 48, damage 6.4 every 1.1s.
- Flung Goblin: melee, Slashing damage, Unarmored armor. Health 24, damage 4 every 1s.
- Bone Colossus: melee, Siege damage, Heavy armor. Health 720, damage 36 every 1.6s.
- Sleeping Giant: melee, Siege damage, Heavy armor. Health 2000, damage 50 every 1.8s.
- Greater Demon: melee, Magic damage, Heavy armor. Health 880, damage 60 every 1.5s.
