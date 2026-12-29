# Clearer text: before and after (2026-12-24)

> A dated record: the texts and numbers of that day. Many changed since; today's are in `godot/data/game_data.json`.

Evan: "Readability is important. Some of the help text, event text, etc is confusing and sometimes uses wording that is not commonly used in games like this. Being intuitive is important because I don't like very much text in my games".

The words to use are in `docs/word-list.md`. `godot/tests/cards_test.gd` checks the game's own texts against the rules, not this page.

## Buildings and paths

| Where | Before | After |
|---|---|---|
| Ember Range | Mark: Melee units deal +30% to enemies it hits. | Mark: Enemies hit take +30% damage from melee units for 3s. |
| Ember Range, Opening volley | At round start the archers fire one volley at every enemy in range (up to 3). | Each round starts with a shot at up to 3 enemies in range. |
| Ember Range, Fire arrows | Mark also burns the target for 3 seconds. | Hits also burn for 3s. |
| Winterguard Keep | Challenge: Every 6s a Knight makes up to 3 enemies in reach attack it for 3s. | Taunt: Every 6s, up to 3 nearby enemies must attack it for 3s. |
| Winterguard Keep, Frozen last stand | A Knight that dies freezes the enemies around it (up to 3) for 2 seconds. | On death, freezes up to 3 nearby enemies for 2s. |
| Winterguard Keep, Shield wall | Knights take 30% less damage from ranged units and casters. | Takes 30% less damage from ranged and caster units. |
| Thunderhoof Stables | Thunder charge: Its first hit stuns the target for 1s. | Thunder charge: First hit stuns for 1s. |
| Thunderhoof Stables, Thunderclap | The charge stun also hits enemies within 2 m of the target (up to 3 in all). | The stun hits up to 3 enemies. |
| Thunderhoof Stables, Ride through | After the charge, riders push through the front line to hit the back line. | After its first hit, runs past the front line to attack the back line. |
| Pikeyard | Set spears: First enemy to reach a Pikeman: ×2 damage, knocked back 1.5m. Hits flyers. | Set spears: The first enemy to reach it takes ×2 damage and is knocked back. Can hit flyers. |
| Pikeyard, Bristling line | Set spears comes back every 5 seconds. | Set spears is ready again every 5s. |
| Pikeyard, Skyguard | Double damage to flyers. | ×2 damage to flyers. |
| Spymaster's Lodge | Cloak: Touching spawners' units can't be targeted until they attack. | Stealth: Units from adjacent buildings can't be targeted until they attack. |
| Spymaster's Lodge, Scouting | At the start of each build phase, reveals one building in the enemy base. | Each build phase, reveals 1 enemy building. |
| Spymaster's Lodge, Wider net | The aura also reaches diagonal neighbours. | Also affects diagonal buildings. |
| Chapter of Dawn | Consecrate: Every 8s: your units near a Paladin take 30% less damage for 3s. | Consecrate: Every 8s, nearby allies take 30% less damage for 3s. |
| Chapter of Dawn, Holy ground | Consecrate also heals allies on it 10% of their health. | Also heals them for 10% of their health. |
| Chapter of Dawn, Avenger | When an ally near a Paladin dies, the Paladin deals double damage for 3 seconds. | When a nearby ally dies, deals ×2 damage for 3s. |
| Flamecaster Foundry | Flame spray: Short range. Each burst hits up to 3 enemies in front. | Flame spray: Attacks hit up to 3 enemies in front. |
| Flamecaster Foundry, Molten ground | Each burst leaves fire on the ground for 3 seconds (hits up to 3). | Attacks leave burning ground for 3s. |
| Flamecaster Foundry, Blast shield | Takes 40% less damage from units in front of it. | Takes 40% less damage from the front. |
| Frostbreaker Hall | Sunder: Enemies hit take +25% damage for 3s. | Vulnerable: Enemies hit take +25% damage for 3s. |
| Frostbreaker Hall, Shatterstrike | Hits also strike up to 2 enemies beside the target for 50%. | Hits up to 2 more enemies beside the target for 50% damage. |
| Frostbreaker Hall, Unstoppable | Immune to slows and stuns, and moves 30% faster. | Moves 30% faster. Can't be slowed or stunned. |
| Lightning Rod | Arc: Touching spawners' attacks arc to 1 more enemy for 25%. | Chain: Units from adjacent buildings also hit 1 more enemy for 25% damage. |
| Lightning Rod, Overcharge | The arc hits 2 extra enemies instead of 1. | Chains to 2 enemies instead of 1. |
| Lightning Rod, Grounding | Units of touching spawners take 25% less damage from Magic. | Units from adjacent buildings take 25% less Magic damage. |
| Stonebreaker Gate | Quake: Every hit slows the enemies around the target for 2s. | Quake: Hits slow the enemies around the target for 2s. |
| Stonebreaker Gate, Aftershock | Every third hit stuns all enemies around the target (up to 3) for 1 second. | Every 3rd hit stuns up to 3 enemies for 1s. |
| Stonebreaker Gate, Living stone | Regrows a shield worth 20% of its health every round. | Has a 20% health shield that refills each round. |
| Runecaster's Vault | Rune of Weakness: Enemies hit deal 25% less damage for 3s. | Weaken: Enemies hit deal 25% less damage for 3s. |
| Runecaster's Vault, Rune of Binding | Hits also slow the target by 30%. | Hits also slow by 30%. |
| Runecaster's Vault, Spreading rune | The weakness rune also lands on 2 enemies near the target. | Also weakens 2 enemies near the target. |
| Dawnfire Battery | Breach shot: Long range. Splash (3 enemies). Every 3rd tower shell: ×3. Can't hit flyers. | Breach shot: 60% splash damage to 2 more enemies. Every 3rd tower shot: ×3 damage. Can't hit flyers. |
| Dawnfire Battery, Siege shells | Breach shot comes every 2nd shell. | Every 2nd tower shot deals ×3 damage. |
| Sunfire Circle, Wildfire | Burn spreads to one enemy beside the target. | Also burns 1 enemy beside the target. |
| Sunfire Circle, Phoenix | The first Adept to die each round rises again at full health. | The first Adept to die each round revives at full health. |
| Frostwing Aerie | Dive: Waits for the front lines to meet, then dives on ranged, casters and siege. | Dive: Once the front lines meet, flies over them to attack the back line. |
| Frostwing Aerie, Frostbite | The dive (its first hit) freezes the target for 1 second. | First hit freezes for 1s. |
| Frostwing Aerie, Sky screen | Frostwings go for enemy flyers first and deal double damage to them. | Attacks flyers first, for ×2 damage. |
| Stormbow Lodge | Piercing shot: Each arrow also hits the enemy behind for 60%. | Pierce: Arrows also hit the enemy behind the target for 60% damage. |
| Stormbow Lodge, Storm arrows | The piercing shot hits 2 enemies behind the target. | Arrows hit 2 enemies behind the target. |
| Stormbow Lodge, Longbow | 40% more range. | +40% range. |
| Heartwood Grove | Regrowth: Touching spawners' units heal 2% of their health a second. | Regeneration: Units from adjacent buildings heal 2% of their health per second. |
| Heartwood Grove, Deep roots | Regeneration rises from 2% to 4% of health a second. | Heals 4% per second. |
| Heartwood Grove, Barkskin | Units of touching spawners take 20% less damage from Piercing and Slashing. | Units from adjacent buildings take 20% less Piercing and Slashing damage. |
| Nightblade Den | Finisher: Double damage to enemies below 30% health. | Execute: ×2 damage to enemies below 30% health. |
| Nightblade Den, Vanish | After a kill, a Nightblade can't be targeted for 2 seconds. | After a kill, can't be targeted for 2s. |
| Nightblade Den, Bleed | Hits make the target lose another 20% of the hit over 3 seconds. | Hits deal another 20% damage over 3s. |
| Moonwell | Moonrise: The strongest touching spawner triggers twice a round. | Moonrise: The strongest adjacent building spawns twice each round. |
| Moonwell, Full moon | Units from the second trigger get 20% more health. | The extra units have +20% health. |
| Moonwell, Twin wells | The second-strongest touching spawner triggers again too. | The 2nd strongest adjacent building spawns twice too. |
| Doomflinger Pit | Flings goblins: Splash (3 enemies). Every 2nd shot drops a goblin. Can't hit flyers. | Goblin toss: 60% splash damage to 2 more enemies. Every 2nd shot spawns a goblin. Can't hit flyers. |
| Doomflinger Pit, Big goblins | Flung goblins have double health and damage. | Goblins have ×2 health and damage. |
| Doomflinger Pit, Burning pitch | Shots leave fire on the ground for 3 seconds (hits up to 3). | Shots leave burning ground for 3s. |
| Frostfang Kennels | Howl: Every 6s: wolves nearby deal +30% damage for 3s. | Howl: Every 6s, nearby wolves deal +30% damage for 3s. |
| Frostfang Kennels, Pack hunt | The Howl drives every ally nearby, not just wolves. | Howl affects all nearby allies. |
| Frostfang Kennels, Hamstring | Bites slow the target by 30%. | Hits slow by 30%. |
| Wyvern Roost | Harpoon: Flyers. Every 3rd javelin at a flyer deals ×3 damage. | Harpoon: Every 3rd attack on a flyer deals ×3 damage. |
| Wyvern Roost, Dive bomb | Each rider's first javelin deals triple damage. | Each rider's first attack deals ×3 damage. |
| Wyvern Roost, Net throw | Hits on flyers pin them to the ground for 2 seconds, where melee can reach them. | Hits pull flyers to the ground for 2s, where melee can hit them. |
| Grunt Warrens, Blood frenzy | The Bloodlust cap rises from +150% to +300%. | Max +300% instead of +150%. |
| Grunt Warrens, War cry | When a Grunt gets a kill, nearby Grunts heal 10% of their health. | When a Grunt gets a kill, nearby Grunts heal 10% health. |
| Headhunter Camp | Snipe: Shoots ranged units, casters and siege first. | Snipe: Attacks the back line first. |
| Headhunter Camp, Trophies | Each kill gives every Headhunter +5% damage for the rest of the battle. | Each kill gives all Headhunters +5% damage this battle. |
| Headhunter Camp, Poison darts | Hits deal another 30% of the damage over 3 seconds. | Hits poison for another 30% damage over 3s. |
| Ironhide Stockade | Bristle: Every 5s spikes rise for 2s: melee attackers take 60% back. | Thorns: For 2s of every 5s, melee attackers take 60% of their damage back. |
| Ironhide Stockade, Barbed hide | Bristle returns 120% instead of 60%. | Attackers take 120% back. |
| Ironhide Stockade, Taunt | Enemies in reach must attack an Ironhide first. | Enemies must always attack it first. |
| Cinder Crypt | Cinderburst: Explodes when it dies, hitting up to 3 enemies. | Cinderburst: Explodes on death, hitting up to 3 enemies. |
| Cinder Crypt, Bigger blast | Cinderburst reaches 50% farther and deals 50% more damage. | The explosion is 50% bigger and deals +50% damage. |
| Cinder Crypt, Ash cloud | The explosion makes nearby enemies (up to 3) miss 30% of their attacks for 3 seconds. | The explosion makes up to 3 enemies miss 30% of their attacks for 3s. |
| Bone Chill Obelisk | Undying: Touching spawners' units rise once as a Skeleton. | Undying: Units from adjacent buildings revive once as a Skeleton. |
| Bone Chill Obelisk, Bone army | Skeletons that rise from touching spawners' units have double health. | Those Skeletons have ×2 health. |
| Bone Chill Obelisk, Grave chill | When a touching spawner's unit dies, enemies around it (up to 3) are slowed for 2 seconds. | Units from adjacent buildings slow up to 3 enemies for 2s when they die. |
| Barrow of Wights | Life drain: Heals 30% of the damage it deals. | Lifesteal: Heals for 30% of the damage it deals. |
| Barrow of Wights, Soul siphon | Life drain rises from 30% to 60%. | Heals for 60%. |
| Barrow of Wights, Withering touch | Hits stop the target healing or regenerating for 3 seconds. | Enemies hit can't heal for 3s. |
| Boneyard | Grave shot: Splash (3 enemies). Its kills rise as your Skeletons. Can't hit flyers. | Grave shot: 50% splash damage to 2 more enemies. Its kills become your Skeletons. Can't hit flyers. |
| Boneyard, Bone shrapnel | Skeletons it raises explode when they die (up to 3 enemies). | Its Skeletons explode on death, hitting up to 3 enemies. |
| Boneyard, Plague shot | The splash leaves a poison cloud for 3 seconds (hits up to 3). | Shots leave a poison cloud for 3s. |
| Wraithspire | Soul harvest: Each Wraith kill makes later Wraiths 2% stronger. | Soul harvest: Each kill gives Wraiths you spawn later +2% health and damage (max +100%). |
| Wraithspire, Endless hunger | Each kill makes future Wraiths 4% stronger instead of 2%. | +4% per kill. |
| Wraithspire, Phase | Wraiths dodge 30% of Piercing and Slashing attacks. | Dodges 30% of Piercing and Slashing attacks. |
| Pale Sanctum | Mend: Each attack heals the most wounded ally nearby. | Mend: Each attack also heals the most hurt ally nearby. |
| Pale Sanctum, Mass mend | Each heal also heals 2 more allies for half as much. | Also heals 2 more allies for 50%. |
| Pale Sanctum, Dark rite | Healed allies deal 20% more damage for 2 seconds. | Healed allies deal +20% damage for 2s. |
| Brimstone Altar | Pact: Touching spawners' units deal +35% damage but have 20% less health. | Pact: Units from adjacent buildings have +35% damage and −20% health. |
| Brimstone Altar, Hellfire | The damage bonus rises from 35% to 55%, and the health cost stays. | +55% damage. |
| Brimstone Altar, Bound pact | The damage bonus drops to 25%, with no health cost. | +25% damage, and no lost health. |
| Rimefiend Gallery | Ice spikes: Every hit slows the target by 30%. | Ice spikes: Hits slow by 30%. |
| Rimefiend Gallery, Frozen solid | Every 4th hit freezes the target for 1.5 seconds. | Every 4th hit freezes for 1.5s. |
| Rimefiend Gallery, Ice lance | Hits also strike the enemy behind the target for 60%. | Hits also strike the enemy behind the target for 60% damage. |
| Tempest Throne | Tempest: Splash (3 enemies). Each attack is 10% stronger than the last. | Tempest: 100% splash damage to 2 more enemies. +10% damage per attack, resets each round. |
| Tempest Throne, Eye of the storm | The Tempest build-up carries over between rounds. | The bonus damage no longer resets each round. |
| Tempest Throne, Static shield | Takes 30% less damage once it has built up 5 times. | After making 5 attacks in a round, takes 30% less damage. |
| Gargoyle Perch | Tower dive: Waits until your front line reaches the enemy tower, then flies straight at it. | Tower dive: Once your front line reaches the enemy tower, flies straight at it. |
| Gargoyle Perch, Stone form | Takes 50% less damage until it starts its dive. | Takes 50% less damage until it dives. |
| Gargoyle Perch, Crushing dive | Its first hit on the tower deals triple damage. | First hit on the tower deals ×3 damage. |
| Imp Warren | Snare: Lays a snare each round that hurts and holds a ground enemy for 1.5s. | Trap: Each round, each Imp lays a trap that damages and stuns a ground enemy for 1.5s. |
| Imp Warren, Wide snares | A snare catches up to 3 enemies around it. | Traps hit up to 3 enemies. |
| Imp Warren, Soul feast | An Imp heals 20% of its health when an enemy dies near it. | Heals 20% health when an enemy dies nearby. |
| Fallen Bastion | Chain hook: Once a round, drags in the strongest back-line enemy. | Chain hook: Once a round, pulls the strongest back-line enemy to it. |
| Fallen Bastion, Second throw | The hook comes back every 8 seconds. | Hooks every 8s. |
| Fallen Bastion, Hard landing | Whoever it drags in is stunned for 1.5 seconds. | Stuns the hooked enemy for 1.5s. |
| Cinderfox Burrow | Ember trail: Near enemies it leaves burning ground behind it. | Ember trail: Leaves burning ground behind it when near enemies. |
| Cinderfox Burrow, Lingering embers | The trail burns 2 seconds longer. | The fire burns 2s longer. |
| Cinderfox Burrow, Last spark | A Cinderfox that dies leaves a fire that burns for 3 seconds. | On death, leaves burning ground for 3s. |
| Rimehorn Pasture | Trample: Walks through enemies under a third of its health, slowing them for 2s. | Trample: Walks over enemies that have under a third of its own health, slowing them for 2s. |
| Rimehorn Pasture, Frozen hooves | The first time it tramples an enemy, that enemy freezes for 1 second. | The first trample on each enemy freezes it for 1s. |
| Rimehorn Pasture, Crushing hooves | The first time it tramples an enemy, it also deals 80% of its damage to it. | The first trample on each enemy also hits for 80% damage. |
| Stormcrow Rookery | Mob: +10% damage for each other Stormcrow on the same target. | Mob: +10% damage per other Stormcrow on the same target (max +80%). |
| Stormcrow Rookery, Murder of crows | Mob rises from 10% to 18%. | +18% per Stormcrow. |
| Stormcrow Rookery, Eye peck | Enemies hit miss 20% of their attacks for 3 seconds. | Enemies hit miss 20% of their attacks for 3s. |
| Burrowback Sett | Tunnel: Digs under the enemy front line once and comes up behind it. | Tunnel: Once, digs under the enemy front line and comes up behind it. |
| Burrowback Sett, Cave-in | Coming up stuns the enemies around it (up to 3) for 1.5 seconds. | Coming up stuns up to 3 enemies for 1.5s. |
| Burrowback Sett, Packed earth | Comes up with a shield worth 40% of its health. | Comes up with a 40% health shield. |
| Duskpanther Thicket | Pounce: Its first hit on each enemy deals double damage. | Pounce: First hit on each enemy deals ×2 damage. |
| Duskpanther Thicket, Long leap | Pounces on new enemies from up to 7 m away. | Leaps at new enemies from up to 7 range. |
| Duskpanther Thicket, Savage pounce | Pounce deals triple damage. | Pounce deals ×3 damage. |
| Sunmane Rock | Pride: Touching spawners' units: +4% health and damage per different spawner. | Pride: Units from adjacent buildings: +4% health and damage per different unit among them. |
| Sunmane Rock, Great pride | The bonus rises from 4% to 7% for each different spawner. | +7% per different unit. |
| Sunmane Rock, Swift pride | Units also attack 3% faster for each different spawner. | Also +3% attack speed per different unit. |
| Furnace Works | Meltdown: Below 30% health it deals double damage but burns itself. | Meltdown: Below 30% health, deals ×2 damage but burns itself. |
| Furnace Works, Core blast | Explodes when it dies for 150 damage (up to 3 enemies). | Explodes on death for 150 damage, hitting up to 3 enemies. |
| Coldsteel Press | Lock on: Each shot in a row at the same enemy: +10% damage (max +100%). | Lock on: +10% damage per shot in a row at the same enemy (max +100%). |
| Coldsteel Press, Frost rounds | Every 5th shot in a row at the same enemy freezes it for 1 second. | Every 5th shot in a row at the same enemy freezes it for 1s. |
| Coldsteel Press, Quick relock | A new target keeps half of the lock. | Keeps 50% of the bonus when it changes target. |
| Sparkwright Shop | Relay: Hits jump to 1 more enemy per other drone nearby (max 3) for 50%. | Relay: Hits chain to 1 enemy per nearby drone (max 2 enemies) for 50% damage. |
| Sparkwright Shop, Strong relay | Jumps deal 80% damage instead of 50%. | Chained hits deal 80% damage. |
| Sparkwright Shop, Short circuit | Every 4th hit stuns the target for 0.8 seconds. | Every 4th hit stuns for 0.8s. |
| Cobble Mill | Reassemble: When two fall close together, one rises again. | Reassemble: Each time 2 Cobblekin die close together, 1 revives. |
| Cobble Mill, Solid bond | The one that rises has 60% more health and damage. | The revived one has +60% health and damage. |
| Cobble Mill, Loose stones | Rising stuns the enemies around it (up to 3) for 1 second. | Reviving stuns up to 3 nearby enemies for 1s. |
| Mirrorworks | Lure: Ranged enemies must shoot a Decoy in reach first. | Decoy: Ranged attackers must target it first. |
| Mirrorworks, Smoke and glass | When a Decoy dies, your units near it can't be targeted for 2 seconds. | On death, nearby allies can't be targeted for 2s. |
| Beacon Relay | Charged shells: Each touching spawner's first unit a round gets a 40% health shield. | Charged shells: Each round, the first unit from each adjacent building gets a 40% health shield. |
| Beacon Relay, Live shells | Units deal 25% more damage while they have a shield. | Shielded units deal +25% damage. |
| Champion's Dais | Champion: The strongest touching spawner sends one giant instead of a group. | Champion: The strongest adjacent building merges its units into 1 giant, just as strong. |
| Champion's Dais, Second champion | The second-strongest touching spawner sends one too. | The 2nd strongest adjacent building does too. |
| Champion's Dais, Unbroken | Champions start each round's march with a shield worth 30% of their health. | Giants spawn with a 30% health shield. |
| Mustering Field | Muster: 1 more Clansman for every 2 buildings in your base (max 5). | Muster: Spawns 1 Clansman per 2 buildings in your base (max 5). |
| Mustering Field, War songs | Clansmen deal 3% more damage for each different building in your base. | +3% damage per different building in your base. |
| Mustering Field, Thick hides | Clansmen take 25% less damage from ranged units and casters. | Takes 25% less damage from ranged and caster units. |
| Singing Spire | Tower song: Every 8th hit calls a shot from your tower, at any distance. | Tower song: Every 8th hit, your tower also shoots the target, at any range. |
| Singing Spire, Chorus | Every 5th hit calls the tower instead of every 8th. | Every 5th hit. |
| Singing Spire, Echoing note | The called shot also flies at 1 more enemy near the first. | The tower also shoots 1 more enemy near the target. |
| Titan's Cradle | Slumber: Wakes a Titan every 3rd round, each 30% stronger. | Slumber: Every 3rd round, spawns a Titan (+30% health and damage each time). |
| Titan's Cradle, Last tremor | A Titan that falls stuns the enemies around it (up to 3) for 2 seconds. | On death, stuns up to 3 nearby enemies for 2s. |
| Titan's Cradle, Deep sleep | Each Titan grows by 50% instead of 30%. | +50% each time. |

## Bonuses

| Where | Before | After |
|---|---|---|
| Humans 2 | units take 20% less damage | Human units take 20% less damage |
| Humans 4 | whole army, 35% | All your units take 45% less damage |
| Humans 6 | Veterans: survivors gain +6% health and damage every round | Veterans: your units get +6% health and damage for each round they survive |
| Elves 2 | units move and attack 25% faster | Elf units move and attack 25% faster |
| Elves 4 | whole army, 45% | All your units move and attack 60% faster |
| Elves 6 | Double Strike: every third attack hits twice | Double Strike: every 3rd attack hits twice |
| Dwarves 2 | building upgrades cost 30% less | Dwarf buildings cost 20% less to upgrade |
| Dwarves 4 | whole army, 45% | All your buildings cost 35% less to upgrade |
| Dwarves 6 | Masterwork: every building you place arrives at level 2 | Masterwork: buildings you place start at Lv 2 |
| Orcs 2 | spawners produce 1 extra unit | Orc units get +15% health and damage |
| Orcs 4 | whole army, units 20% stronger | All your units get +45% health and damage |
| Orcs 6 | War Drums: every third round spawners trigger twice | War Drums: every 3rd round, your buildings spawn 1 more unit |
| Undead 2 | 30% chance a dead unit rises as a skeleton | Undead units have a 40% chance to revive as a Skeleton |
| Undead 4 | whole army, 55% | All your units have an 85% chance to revive as a Skeleton |
| Undead 6 | Bone Colossus: every 30 deaths on the lane builds a giant | Bone Colossus: every 30 deaths on either side, a giant joins your army |
| Demons 2 | enemies near your units deal 20% less damage | Enemies near your Demon units deal 20% less damage |
| Demons 4 | whole army, 35% | Enemies near any of your units deal 45% less damage |
| Demons 6 | Hellgate: every third round a greater demon joins your front line | Hellgate: every 3rd round, a Greater Demon joins your army |
| Beastkin 2 | each empty tile next to a spawner gives its units 3% more damage, up to 24% | Beastkin units deal +3% damage per empty tile adjacent to their building (max +24%) |
| Beastkin 4 | whole army, 6%, up to 48% | All your units deal +8% damage per empty tile adjacent to their building (max +64%) |
| Beastkin 6 | Stampede: every third round your units move and attack twice as fast for the first 5 seconds | Stampede: every 3rd round, your units move and attack twice as fast for the first 5s |
| Automata 2 | each copy of a building in your base gives all its copies 8% more health and damage | Automata units get +8% health and damage per copy of their building |
| Automata 4 | whole army, 16% | All your units get +22% health and damage per copy of their building |
| Automata 6 | Overclock: the first copy you place each battle arrives at the level of the one you have | Overclock: once a battle, a new copy starts at the level of its best copy |
| Fire 2 | attacks splash 30% damage to up to 2 enemies beside the target | Fire units also hit 2 enemies beside the target for 30% damage |
| Fire 4 | whole army, 55% | All your units also hit 2 enemies beside the target for 75% damage |
| Fire 6 | Conflagration: splash kills explode | Conflagration: enemies killed by those side hits explode |
| Frost 2 | attacks slow enemies by 30% | Frost units slow enemies by 30% |
| Frost 4 | whole army, 50% | All your units slow enemies by 60% |
| Frost 6 | Shatter: 5 chills freeze an enemy; frozen enemies take double damage | Shatter: an enemy slowed 5 times freezes and takes ×2 damage |
| Storm 2 | 25% chance attacks arc to 2 more enemies | Storm units have a 25% chance to hit 2 more enemies for 50% damage |
| Storm 4 | whole army, 45% | All your units have a 60% chance to hit 2 more enemies for 50% damage |
| Storm 6 | Thunderhead: lightning strikes the healthiest enemy every 3 seconds | Thunderhead: every 3s, lightning hits the enemy with the most health |
| Earth 2 | units spawn with a shield worth 25% of their health | Earth units spawn with a shield worth 25% of their health |
| Earth 4 | whole army, 45% | All your units spawn with a shield worth 60% of their health |
| Earth 6 | Living Stone: shields regrow every round | Living Stone: shields refill every round |
| Shadow 2 | units dodge 20% of attacks | Shadow units dodge 20% of attacks |
| Shadow 4 | whole army, 35% | All your units dodge 45% of attacks |
| Shadow 6 | Ambush: after a dodge the next attack deals double damage | Ambush: after a dodge, the next attack deals ×2 damage |
| Light 2 | the first killing blow on each unit is survived | Light units survive their first killing blow and take no damage for 1s |
| Light 4 | whole army, and unhurt for 3 seconds after | All your units survive their first killing blow and take no damage for 2.5s |
| Light 6 | Radiant Burst: surviving a killing blow heals allies and hurts enemies nearby | Radiant Burst: surviving that way also heals nearby allies and hurts nearby enemies |

## Relics, events, boss rules, twists, tiers, commanders

| Where | Before | After |
|---|---|---|
| Lattice Compass | aura buildings reach every building within 2 tiles, not only the ones touching them. | your auras reach 2 tiles. |
| Surveyor's Stakes | your base opens every battle with 6 more tiles. | you start every battle with 6 more tiles. |
| Surveyor's Stakes, short | +6 tiles from the start | +6 starting tiles |
| Mixed Ranks Pennant | your units deal +4% damage for each kind of spawner you have placed (melee, ranged, caster, siege, flying). | your units deal +4% damage for each unit type you have (melee, ranged, caster, siege, flying). |
| Mixed Ranks Pennant, short | +4% dmg per spawner kind | +4% damage per unit type |
| Skyhook Charm | your melee units can hit flying units. | your melee units can hit flyers. |
| Skyhook Charm, short | Melee hits flyers | Melee units hit flyers |
| Lone Banner | a spawner with no copies in your base spawns 1 extra unit every 3 rounds. | buildings you have only one of spawn 1 more unit every 5 rounds. |
| Lone Banner, short | +1 unit every 3 rounds | Only copy: +1 unit every 5 rounds |
| The Thrown Gauntlet | Win and take 2 relics. | Win: 2 relics. |
| The Thrown Gauntlet, + | Win your next battle and take 2 relics | Win: 2 relics |
| The Thrown Gauntlet, − | That battle is an elite | The enemy is an elite |
| The Oath of Three | Only your 3 chosen buildings fight. Win and they start every battle a level higher. | Only the 3 you picked can fight. Win: +1 level for those 3 for the run. |
| The Oath of Three, + | Win your next battle and those 3 start a level higher | Win: those 3 get +1 level for the run |
| The Oath of Three, − | Only 3 buildings of yours fight it | Only 3 of your buildings can fight |
| The Glass Duel | The enemy fights with your own deck. Win and copy one of your buildings. | The enemy has the same deck as you. Win: copy a building you choose. |
| The Glass Duel, + | Win your next battle and copy one of your buildings | Win: copy a building you choose |
| The Glass Duel, − | The enemy fights with your own deck | The enemy has the same deck as you |
| The Headsman's Purse | A giant champion joins the enemy in round 3. Win and take a Gold building. | A giant joins the enemy in round 3. Win: a Gold-rarity building. |
| The Headsman's Purse, + | Win your next battle and take a Gold building | Win: a Gold-rarity building |
| The Headsman's Purse, − | A giant champion joins the enemy in round 3 | A giant joins the enemy in round 3 |
| The Burning Hourglass | Your tower loses a twelfth of its life each round. Win and earn 120 crowns. | Your tower burns down in 12 rounds. Win: 120 crowns. |
| The Burning Hourglass, + | Win your next battle and earn 120 crowns | Win: 120 crowns |
| The Burning Hourglass, − | Your tower loses a twelfth of its life each round | Your tower burns down in 12 rounds |
| The Sundered Field | A chasm splits the lane between you. Win and each of you takes a relic. | Each player fights alone. Win: a relic for each player. |
| The Sundered Field, + | Win your next battle and each of you takes a relic | Win: a relic for each player |
| The Sundered Field, − | A chasm splits the lane: each of you holds one strip alone, against enemies 8% stronger | Each player fights alone, vs enemies with +8% health and damage |
| Swarm Lord | its spawners send 1 extra unit, each with 50% health. | its buildings spawn 1 more unit, but all its units have 50% less health. |
| Last Stand | once its tower drops below 40% life, its units deal 1.9x damage. | when the boss is below 40% health, its units deal ×1.9 damage. |
| Tight Quarters | both bases start with only 9 open tiles. | both sides start with 3 by 3 tiles. |
| Ley Line | buildings on the glowing row send units with 40% more damage. | units from buildings on the glowing row deal +40% damage. |
| Thick Fog | no unit has a range above 7. | max range is 7. |
| Scorched Ground | units walking the middle of the lane lose 4% of their health a second. | ground units in the middle of the lane lose 4% health per second. |
| Masons' Strike | building upgrades cost twice as much. | building upgrades cost ×2 gold. |
| Empty Veins | gold mines are closed. Both sides start with 300 more gold. | no gold mines. Both sides start with +300 gold. |
| Rust Moon | every unit counts as Unarmored. | all units are Unarmored. |
| Restless Dead | every unit that falls rises as a skeleton for the other side. | units that die come back as Skeletons for the other side. |
| Gathered Banners | every faction and element in a base counts 1 higher. | every faction and element bonus counts 1 more building. |
| Crumbling Walls | both towers start with 50% of their life. | both towers start at 50% health. |
| Spoils of War | Elites and the mid-run boss carry a relic you can win. | Elites and the mid-run boss use a relic. Beat them to take it. |
| Dead Weight | Your deck holds 1 building less. | Your deck holds 1 less building. |
| Watchful Foes | Enemies see your base and build against it. | Enemies build to counter your base. |
| Weary Champions | From the mid-run boss on, your top damage dealer sits out the next battle. | From the mid-run boss on, the building that did the most damage sits out the next battle. |
| Twin Crowns | The last boss has both boss rules. | The last boss has two special rules instead of one. |
| Magra Thousand-Tents | Your first building each round costs 25% less. Upgrades cost 35% more. | Your first building each round costs 25% less. Building upgrades cost 35% more. |
| Magra Thousand-Tents, tower | Shots start weak and gain 2 damage for each building in your base. | −15 damage, but +3 for each building in your base. |
| Magra Thousand-Tents, base | Wide, and quick to grow. | Wide. Unlocks 4 tiles a round. |
| Ser Odrane | Your buildings arrive one level higher. | Your buildings start 1 level higher. |
| Ser Odrane, tower | Shoots two enemies at once, each for 25% less damage. | Shoots 2 enemies at once for 25% less damage. |
| Ser Odrane, base | Small, and it stays small. | Small. Unlocks 2 tiles a round. |
| Ilvane Towersong | At each market you can change one building's element. | At each market, you can change one building's element for 40 crowns. |
| Ilvane Towersong, tower | Has its element from the first round, but 1,500 less life. | You pick its element before round 1. −1,500 health. |
| Ilvane Towersong, base | A star with narrow corners. | A star. Unlocks 3 tiles a round. |
| Hadrum the Patient | Income starts 15 lower, but grows twice as fast. | −15 income at the start, but it grows by 100 each round instead of 50 (gold is ten times bigger since 2026-12-26). |
| Hadrum the Patient, tower | 1,000 more life, but a third less damage. | +1,000 health. −15 damage. |
| Hadrum the Patient, base | Two halls with rock between. | Two halves. Unlocks 3 tiles a round. |
| Out of the Ashes | at half life, fire takes both armies and he comes out to fight. Kill him to win. | at 50% tower health, all units vanish and the boss comes out to fight. Kill him to win. |
| Ashfall | the fire also burns the best building of each base and pays back its gold. | when he comes out, each side loses the building that did the most damage and gets its gold back. |

## Names

| Where | Before | After |
|---|---|---|
| Upgrade stop | Tempering Anvil | Forge |
| Rest stop | Vigil Fire | Camp |
| Challenge stop | Proving Ground | Challenge |
| Roll, 1 of 7 | Cracked | Bad |
| Roll, 2 of 7 | Dull | Poor |
| Roll, 3 of 7 | Fair | Average |
| Roll, 4 of 7 | Fine | Good |
| Roll, 5 of 7 | Choice | Great |
| Roll, 6 of 7 | Masterful | Superb |
| Roll, 7 of 7 | Flawless | Perfect |

## Statuses on a unit

| Where | Before | After |
|---|---|---|
| tauntT | Challenged: Must fight the Winterguard Knight that challenged it. | Taunted: Must attack the unit that taunted it. |
| howlT | Howl: Boosted by a Frost Wolf's howl. | Howl: +30% damage from a Frost Wolf. |
| bristleT | Bristling: Spikes up: melee attackers are hurt. | Thorns: Melee attackers take damage back. |
| consT | Consecrated: On consecrated ground: takes less damage. | Consecrated: Takes less damage. |
| markT | Marked: Marked by an Ember Archer: melee hits it harder. | Marked: Takes +30% damage from melee units. |
| vulnT | Sundered: Armour cracked: takes more damage. | Vulnerable: Takes +25% damage. |
| weakT | Weakened: Rune of Weakness: deals less damage. | Weakened: Deals 25% less damage. |
| burnT | Burning: Takes fire damage over time. | Burning: Takes damage over time. |
| frozenT | Frozen: Frozen solid: can't act. | Frozen: Can't move or attack. Takes ×2 damage. |
| stunT | Stunned: Stunned: can't act. | Stunned: Can't move or attack. |
| dragT | Hooked: On a Fallen Lancer's chain: can't act. | Hooked: Being pulled by a Fallen Lancer. |
| dugT | Tunneling: Underground: can't be hit. | Tunneling: Can't be hit. |

## Loading tips

| Where | Before | After |
|---|---|---|
| 2 | A splash hits at most three enemies, the main target included. | Splash hits up to 2 extra enemies. |
| 3 | Each level makes a building's units stronger. At level 4 you pick one of two upgrade paths. | At Lv 4, you pick 1 of 2 paths for a building. The path gets stronger every level. |
| 4 | A camp or anvil upgrade makes a building start every battle a level higher. | Upgrades from camps and anvils last for the whole run. |
| 5 | From round {ot}, overtime makes every unit on both sides hit harder each round. | From round {ot}, all units deal more damage every round. |
| 6 | A tower upgrade raises its maximum life and damage, but does not heal it. | Upgrading your tower doesn't heal it. |
| 7 | The tower's first upgrade gives it an element: it counts toward that bonus, and its shots carry it. | Your tower's first upgrade lets you pick its element. It counts as 1 building of that element. |
| 8 | Click a stop on the map to see who you would fight there. | At Lv 3 your tower also gives +1 to a faction you pick. |
| 9 | The starting shop has one free reroll. | Click any battle on the map to see the enemy. |
| 10 | Relics come from elites, shops and the mid-run boss, who also pays a Gold building. | Your first reroll in the starting shop is free. |
| 11 | Shops buy buildings too. Selling is the only way to remove one. | Elites, markets and the mid-run boss have relics. |
| 12 | Turn a building before you place it to make it fit. | You can sell buildings at a market. |
