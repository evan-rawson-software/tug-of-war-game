// Tug of War battle demo: data. Every number here is a placeholder, not a design decision.
(function (root) {
  const TYPE_TABLE = {
    Slashing: { Unarmored: 2, Light: 1, Medium: 1, Heavy: 0.5 },
    Piercing: { Unarmored: 1, Light: 2, Medium: 0.5, Heavy: 1 },
    Magic: { Unarmored: 0.5, Light: 1, Medium: 2, Heavy: 1 },
    Siege: { Unarmored: 1, Light: 0.5, Medium: 1, Heavy: 1 }, // no bonus vs Heavy (owner's decision after the sixth playtest)
  };

  const CFG = {
    laneLen: 100, laneHalf: 7, roundTime: 20, dt: 0.05, milestoneEvery: 3,
    // Evan's decision (2026-12-18): upgrades no longer add units; each level adds levelUnitWorth of one unit's worth of stats on top of
    // upgradeStat, spread over the levels (1/3 = the old extra unit every third level). Placeholder (demo only).
    levelUnitWorth: 1 / 3,
    startGold: 150, baseIncome: 40, incomeGrowth: 5, copyStep: 0.25,
    mineIncome: 15, mineBaseCost: 60, mineStepCost: 30, mineMax: 8,
    towerHp: 4000, towerDmg: 30, towerIvl: 0.7, towerRng: 28,
    towerUpCost: 80, towerUpStep: 40, towerUpHp: 600, towerUpDmg: 10, towerUpDecay: 0.7, towerMax: 6,
    structSiege: 1.5, structOther: 1,
    gridW: 7, gridH: 7, gridStart: 5, unlockPerRound: 3,
    upBase: 0.6, upStep: 0.4, upgradeStat: 0.4,
    sellLater: 0.5, loadout: 6,
    // count bonuses
    discipline: 0.8, swiftness: 1.25, masterCraft: 0.7, reanimChance: 0.3, terror: 0.8, terrorRange: 6,
    wildfirePct: 0.3, wildfireR: 2.4, chillSlow: 0.7, chillTime: 2, chainChance: 0.25, chainPct: 0.5,
    stoneskin: 0.25, evasion: 0.2, divineTime: 1.5,
    veteran: 0.06, warDrumsEvery: 3, colossusDeaths: 30, hellgateEvery: 3,
    shatterStacks: 5, shatterTime: 1.5, thunderEvery: 3, thunderDmg: 60, radiant: 40,
    // owner's decision after the fourth playtest: a splash hits at most 3 enemies, the main target included
    splashCap: 3,
    // placeholder (demo only): front lines count as met when the two front ground units are this close
    meetGap: 4,
    // owner's decisions after the fifth playtest: supports multiply the carry, and the supports are the aura buildings.
    // Each aura multiplies the damage of every spawner it touches; upgrading the aura raises it. 15% and +10% per level are placeholders (demo only).
    supportDmg: 0.15, supportStep: 0.1, supportCap: 0.5,
    // owner's decisions: overtime starts at this round (fifth playtest), and it pushes the armies (eighth playtest, "Push the armies"):
    // every unit on both sides deals more damage per overtime round. Owner's decision after the ninth playtest ("Earlier and smaller"):
    // overtime starts at round 8 and adds +10% per overtime round.
    overtimeFrom: 8, overtimePush: 0.1,
    // rule relics (owner's decision after the ninth playtest, "Build all five"):
    // Lone Banner's extra units for a building with no copies, and how often (every loneEvery rounds). Both are placeholders (demo only).
    latticeReach: 2, // Lattice Compass: an aura reaches buildings this many tiles away (Evan, 2026-12-19: "Reach 2 tiles"; 2 is his number)
    loneN: 1, loneEvery: 3, pennantStep: 0.04, // Mixed Ranks Pennant: +4% damage per kind of spawner placed (placeholder)
    // Boss rules (owner's decision after the ninth playtest: "A few rules", then "Swarm Lord and Last Stand"); one is rolled per run.
    // Swarm Lord: its spawners send swarmN extra units, each with swarmHp of the health. Last Stand: below lastStandAt of its
    // tower's life, its units deal lastStandDmg times the damage. All four numbers are placeholders (demo only); in the sims
    // the boss is won 74% with no rule, 68% with Swarm Lord, and 68% with Last Stand at double damage (72% at 1.3x).
    // Both hit softer (Evan, 2026-12-19: "Ease the ramp"): Swarm Lord's extra units at 45% health (was 60%), Last Stand from 40% of the
    // tower's life (was 50%) at 1.8x damage (was 2x). Placeholders; balance pass 3 sims: the boss is won about 70% when reached.
    swarmN: 1, swarmHp: 0.45, lastStandAt: 0.4, lastStandDmg: 1.8,
    // upgrade paths (Evan, 2026-12-18/19): the pick comes at pathLevel; after it each level adds pathGrow of the path's number
    // (placeholder: +25% of its base value per level above 4). pathR: how near "nearby" is for path effects (placeholder).
    pathLevel: 4, pathGrow: 0.25, pathR: 5,
    // the six spawners that replaced the economy buildings (placeholders): Consecrate's reach, Howl's reach,
    // Hex's length, Quake's reach and the ground-fire/poison damage per second as a share of the unit's damage
    devotionR: 6, packR: 5, hexTime: 3, quakeR: 3, zoneDps: 0.3, zoneR: 2.5,
    // unit abilities (Evan approved "Unit abilities (draft)", 2026-12-19: "Build it"). All placeholders (demo only).
    // abNear: how near an enemy must be before Consecrate, Howl and Bristle fire
    abNear: 8, // placeholder
    // the two big summons' abilities (Evan, 2026-12-19: "Build both"): Bone feast heals the Bone Colossus (trait feast: share of its
    // health) for each unit that dies within feastR; Brimstone stomp sets the enemies within stompR (up to the splash cap) burning
    // for the trait's seconds, every stompEvery seconds. All placeholders.
    feastR: 5, stompR: 3, stompEvery: 6,
    spearsKnock: 1.5, // placeholder: Set spears knocks the target back this far
    challengeEvery: 6, challengeTime: 3, challengeR: 1.5, // placeholders: Challenge's wait, taunt length, and reach added to the Knight's
    consEvery: 8, consTime: 3, // placeholders: Consecrate's wait and length (its reach is devotionR)
    howlEvery: 6, howlTime: 3, // placeholders: Howl's wait and length (its reach is packR)
    bristleEvery: 5, bristleTime: 2, // placeholders: Bristle's wait and how long the spikes stay up
    harpoonEvery: 3, breachEvery: 3, // placeholders: every nth javelin at a flyer is a harpoon; every nth shell at the tower is a breach shot
    // Beastkin and Automata (Evan, 2026-12-22: "Both now"). Every number below is a placeholder.
    // Open Range: damage per empty tile next to the spawner, and the most it gives; Stampede: every nth round, this many seconds at this speed
    openStep: 0.03, openCap: 0.24, stampedeEvery: 3, stampedeTime: 5, stampedeMult: 2,
    assembly: 0.08, // Assembly Line: health and damage for every copy of the building in the base, itself included
    // Ember trail: a burning patch every trailGap m a Cinderfox runs near enemies; its reach, seconds and damage a second (share of the fox's damage)
    trailGap: 2, trailR: 1.8, trailTime: 2.5, trailDps: 0.4,
    digNear: 7, digTime: 1.2, digPast: 4, // Tunnel: how near the enemy front it digs in, the seconds underground, how far behind the front it comes up
    mobCap: 8, lockStep: 0.1, lockMax: 10, // Mob counts at most this many other crows; Lock on: damage per shot in a row, and the most shots that count
    trampleSmall: 1 / 3, trampleSpd: 0.5, trampleSlow: 2, // Trample: under this share of the Rimehorn's health an enemy is small; its speed while it tramples; seconds slowed
    rubbleR: 4, rubbleTime: 6, // Reassemble: how close two Cobblekin must fall, and for how long the first one's rubble waits
    relayR: 6, // Relay: how near the other drones must be
    meltAt: 0.3, meltDmg: 2, meltBurn: 0.04, // Meltdown: starts below this share of health; damage multiplier; share of its health it burns a second
  };

  const FACTIONS = ['Humans', 'Dwarves', 'Elves', 'Orcs', 'Undead', 'Demons', 'Beastkin', 'Automata'];
  const ELEMENTS = ['Fire', 'Frost', 'Storm', 'Earth', 'Shadow', 'Light'];

  const BONUS_INFO = {
    Humans: ['Discipline', 'units take 20% less damage', 'Veterans: survivors gain +6% health and damage every round'],
    Elves: ['Swiftness', 'units move and attack 25% faster', 'Double Strike: every third attack hits twice'],
    Dwarves: ['Master Craft', 'building upgrades cost 30% less', 'Masterwork: every building you place arrives at level 2'],
    Orcs: ['Warband', 'spawners produce 1 extra unit', 'War Drums: every third round spawners trigger twice'],
    Undead: ['Reanimation', '30% chance a dead unit rises as a skeleton', 'Bone Colossus: every 30 deaths on the lane builds a giant'],
    Demons: ['Terror', 'enemies near your units deal 20% less damage', 'Hellgate: every third round a greater demon joins your front line'],
    Beastkin: ['Open Range', 'each empty tile next to a spawner gives its units 3% more damage, up to 24%', 'Stampede: every third round your units move and attack twice as fast for the first 5 seconds'],
    Automata: ['Assembly Line', 'each copy of a building in your base gives all its copies 8% more health and damage', 'Overclock: the first copy you place each battle arrives at the level of the one you have'],
    Fire: ['Wildfire', 'attacks splash 30% damage to up to 2 enemies beside the target', 'Conflagration: splash kills explode'],
    Frost: ['Chill', 'attacks slow enemies by 30%', 'Shatter: 5 chills freeze an enemy; frozen enemies take double damage'],
    Storm: ['Chain Lightning', '25% chance attacks arc to 2 more enemies', 'Thunderhead: lightning strikes the healthiest enemy every 3 seconds'],
    Earth: ['Stoneskin', 'units spawn with a shield worth 25% of their health', 'Living Stone: shields regrow every round'],
    Shadow: ['Evasion', 'units dodge 20% of attacks', 'Ambush: after a dodge the next attack deals double damage'],
    Light: ['Divine Shield', 'the first killing blow on each unit is survived', 'Radiant Burst: that moment heals allies and hurts enemies nearby'],
  };

  const SUMMONS = {
    skeleton: { name: 'Skeleton', hp: 40, dmg: 5, ivl: 1.1, rng: 2.5, spd: 6, kind: 'melee', dt: 'Slashing', at: 'Unarmored', traits: {} },
    gobling: { name: 'Flung Goblin', hp: 30, dmg: 5, ivl: 1.0, rng: 2.5, spd: 6.5, kind: 'melee', dt: 'Slashing', at: 'Unarmored', traits: {} },
    colossus: { name: 'Bone Colossus', rad: 1.7, hp: 900, dmg: 45, ivl: 1.6, rng: 3, spd: 4.5, kind: 'melee', dt: 'Siege', at: 'Heavy', traits: { splash: { r: 3, pct: 0.5 }, feast: 0.05 } },
    greaterDemon: { name: 'Greater Demon', rad: 1.5, hp: 700, dmg: 50, ivl: 1.5, rng: 3, spd: 6, kind: 'melee', dt: 'Magic', at: 'Heavy', traits: { stomp: 3 } },
  };

  function U(name, n, hp, dmg, ivl, rng, spd, kind, dt, at, traits) {
    return { name, n, hp, dmg, ivl, rng, spd, kind, dt, at, traits: traits || {} };
  }

  // Partners give a stat bonus by element, never another unit's ability (Evan, 2026-12-19: "Stat bonuses", "By element"):
  // Fire and Shadow +15% damage, Frost, Earth and Light +20% health, Storm +15% attack speed (atkMult). Amounts are placeholders.
  const BUILDINGS = [
    // ---------------- HUMANS: sturdy, low damage ----------------
    { id: 'h_fire', name: 'Ember Range', faction: 'Humans', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Ember Archer', 2, 70, 7, 1.2, 16, 6, 'ranged', 'Piercing', 'Medium', { mark: true }),
      text: 'Mark: arrows mark targets; your melee units deal 30% more damage to marked enemies.',
      adjText: 'Units of a touching Fire building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'h_frost', name: 'Winterguard Keep', faction: 'Humans', element: 'Frost', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Winterguard Knight', 2, 320, 12, 1.3, 2.5, 5.5, 'melee', 'Slashing', 'Heavy', { challenge: true }),
      text: 'Challenge: every 6 seconds a Knight bangs its shield, and up to 3 enemies in reach must attack it for 3 seconds.',
      adjText: 'Units of a touching Frost building of another faction take 20% less damage.',
      adj: { to: 'neighbor', traits: { ward: 0.8 } } },
    // Thunderhoof Stables replaces Crossroads Market (Evan, 2026-12-19: economy buildings become spawners). The six new spawners'
    // numbers are placeholders tuned with the smart-bot harness (forced runs) to sit near the spawner average of their rarity
    { id: 'h_storm', name: 'Thunderhoof Stables', faction: 'Humans', element: 'Storm', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Thunder Rider', 1, 190, 17, 1.2, 2.5, 9, 'melee', 'Piercing', 'Heavy', { charge: 1 }),
      text: 'Thunder charge: its first hit stuns the target for 1 second.',
      adjText: 'Units of a touching Storm building of another faction attack 15% faster.',
      adj: { to: 'neighbor', atkMult: 1.15 } },
    { id: 'h_earth', name: 'Pikeyard', faction: 'Humans', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Pikeman', 2, 130, 8, 1.1, 3.5, 5.5, 'melee', 'Piercing', 'Heavy', { reach: true, spears: 2 }),
      text: 'Set spears: the first enemy to reach each Pikeman takes double damage and is knocked back 1.5 m. Pikemen can hit flying units.',
      adjText: 'Melee units from a touching Earth building of another faction can hit flying units.',
      adj: { to: 'neighbor', traits: { reach: true } } },
    { id: 'h_shadow', name: "Spymaster's Lodge", faction: 'Humans', element: 'Shadow', kind: 'aura', rarity: 'Silver', w: 1, h: 1, cost: 60,
      aura: { traits: { cloak: true } }, auraAdj: { dmgMult: 1.15 },
      text: 'Units from touching spawners are cloaked: enemies cannot target them until they first attack.',
      adjText: 'If a touching spawner is a Shadow building of another faction, its units deal 15% more damage.' },
    // Chapter of Dawn replaces Tithe Chapel (placeholder numbers)
    // Consecrate (placeholder): the draft's 40% and Holy ground's 15% ran 8 points over the old Devotion in forced runs, so 30% and 10%
    { id: 'h_light', name: 'Chapter of Dawn', faction: 'Humans', element: 'Light', kind: 'spawner', rarity: 'Silver', w: 1, h: 2, cost: 75,
      unit: U('Paladin', 1, 420, 21, 1.3, 2.5, 5.5, 'melee', 'Slashing', 'Heavy', { consecrate: 0.3 }),
      text: 'Consecrate: every 8 seconds a Paladin strikes the ground, and your units near it take 30% less damage for 3 seconds.',
      adjText: 'Units of a touching Light building of another faction take another 10% less damage on consecrated ground.',
      adj: { to: 'neighbor', traits: { devoted: 0.1 } } },

    // ---------------- DWARVES: few, slow, heavy hits ----------------
    // Flamecaster Foundry replaces Rune Forge (placeholder numbers)
    { id: 'd_fire', name: 'Flamecaster Foundry', faction: 'Dwarves', element: 'Fire', kind: 'spawner', rarity: 'Silver', w: 2, h: 1, cost: 75,
      unit: U('Firebrand', 1, 210, 15, 1.0, 6, 4.5, 'caster', 'Magic', 'Heavy', { spray: true }),
      text: 'Flame spray: short range; each burst hits up to 3 enemies in front of it.',
      adjText: 'Units of a touching Fire building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'd_frost', name: 'Frostbreaker Hall', faction: 'Dwarves', element: 'Frost', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Frostbreaker', 1, 260, 34, 1.8, 2.5, 4.5, 'melee', 'Siege', 'Heavy', { shred: true }),
      text: 'Sunder: enemies hit take 25% more damage from everything for 3 seconds.',
      adjText: 'Units of a touching Frost building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },
    { id: 'd_storm', name: 'Lightning Rod', faction: 'Dwarves', element: 'Storm', kind: 'aura', rarity: 'Bronze', w: 1, h: 1, cost: 55, // Evan, 2026-12-19 ("25% arc"): was 40
      aura: { traits: { chain1: true, chainPct: 0.25 } }, auraAdj: { atkMult: 1.15 },
      text: "Attacks of units from touching spawners always arc to one extra enemy for 25% damage.",
      adjText: 'If a touching spawner is a Storm building of another faction, its units attack 15% faster.' },
    // Stonebreaker Gate replaces Motherlode (placeholder numbers)
    { id: 'd_earth', name: 'Stonebreaker Gate', faction: 'Dwarves', element: 'Earth', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Earthshaker', 1, 620, 37, 1.7, 3, 4.5, 'melee', 'Siege', 'Heavy', { quake: 2 }),
      text: 'Quake: every hit slows the enemies around the target (up to 3) for 2 seconds.',
      adjText: 'Units of a touching Earth building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },
    { id: 'd_shadow', name: "Runecaster's Vault", faction: 'Dwarves', element: 'Shadow', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Runecaster', 1, 150, 30, 2.0, 15, 4.5, 'caster', 'Magic', 'Medium', { weaken: true }),
      text: 'Rune of Weakness: enemies hit deal 25% less damage for 3 seconds.',
      adjText: 'Units of a touching Shadow building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'd_light', name: 'Dawnfire Battery', faction: 'Dwarves', element: 'Light', kind: 'spawner', rarity: 'Silver', w: 2, h: 2, cost: 95, // Evan, 2026-12-19 ("Both"): cost 75 to 95, shells 55 to 45 damage, every 3.5 to 4.5 s (placeholders)
      unit: U('Dawn Cannon', 1, 240, 45, 4.5, 24, 3.5, 'siege', 'Siege', 'Heavy', { splash: { r: 3, pct: 0.6 }, breach: 3 }),
      text: 'Long range. Shots splash (up to 3 enemies). Breach shot: every 3rd shell at the enemy tower deals triple damage. Cannot hit flyers.',
      adjText: 'Units of a touching Light building of another faction deal 50% more damage to the tower.',
      adj: { to: 'neighbor', traits: { towerBonus: 1.5 } } },

    // ---------------- ELVES: fast, fragile, light hits ----------------
    { id: 'e_fire', name: 'Sunfire Circle', faction: 'Elves', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Flame Adept', 2, 40, 11, 1.2, 14, 7, 'caster', 'Magic', 'Unarmored', { burn: true }),
      text: 'Burn: enemies hit keep taking damage for 3 seconds.',
      adjText: 'Units of a touching Fire building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'e_frost', name: 'Frostwing Aerie', faction: 'Elves', element: 'Frost', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Frostwing', 2, 55, 9, 0.8, 3, 10, 'flying', 'Slashing', 'Light', { backline: true }),
      text: 'Dive: once the two front lines meet, flies over them to attack ranged units, casters and siege first. Until then it stays behind your front line.',
      adjText: 'Units of a touching Frost building of another faction move 25% faster.',
      adj: { to: 'neighbor', spdMult: 1.25 } },
    { id: 'e_storm', name: 'Stormbow Lodge', faction: 'Elves', element: 'Storm', kind: 'spawner', rarity: 'Silver', w: 1, h: 2, cost: 75,
      unit: U('Stormbow', 3, 36, 9, 0.9, 18, 7, 'ranged', 'Piercing', 'Light', { pierce: true }),
      text: 'Piercing shot: each arrow also hits the enemy behind the target for 60%.',
      adjText: 'Units of a touching Storm building of another faction attack 15% faster.',
      adj: { to: 'neighbor', atkMult: 1.15 } },
    { id: 'e_earth', name: 'Heartwood Grove', faction: 'Elves', element: 'Earth', kind: 'aura', rarity: 'Silver', w: 2, h: 1, cost: 60,
      aura: { traits: { regen: true } }, auraAdj: { hpMult: 1.2 },
      text: 'Units from touching spawners regenerate 2% of their health every second.',
      adjText: 'If a touching spawner is an Earth building of another faction, its units also have 20% more health.' },
    { id: 'e_shadow', name: 'Nightblade Den', faction: 'Elves', element: 'Shadow', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Nightblade', 2, 60, 9, 0.7, 2.5, 9, 'melee', 'Slashing', 'Medium', { execute: true }),
      text: 'Finisher: double damage to enemies below 30% health.',
      adjText: 'Units of a touching Shadow building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'e_light', name: 'Moonwell', faction: 'Elves', element: 'Light', kind: 'aura', rarity: 'Gold', w: 3, h: 3, cost: 160, // Evan, 2026-12-19 ("160 gold"): was 100 (placeholder)
      aura: { retrigger: true }, auraAdj: { retriggerAlso: true },
      text: 'Each round, the strongest spawner touching the Moonwell triggers a second time.',
      adjText: 'Every touching Light spawner of another faction is triggered again as well.' },

    // ---------------- ORCS: many cheap bodies ----------------
    { id: 'o_fire', name: 'Doomflinger Pit', faction: 'Orcs', element: 'Fire', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Doomflinger', 1, 110, 42, 3.0, 22, 4, 'siege', 'Siege', 'Unarmored', { splash: { r: 3, pct: 0.6 }, launch: true }),
      text: 'Flings goblins: shots splash (up to 3 enemies), and every second shot drops a goblin fighter where it lands. Cannot hit flyers.',
      adjText: 'A touching Fire spawner of another faction produces 1 extra unit.',
      adj: { to: 'neighbor', addN: 1 } },
    // Frostfang Kennels replaces Frostfang Bazaar (placeholder numbers)
    { id: 'o_frost', name: 'Frostfang Kennels', faction: 'Orcs', element: 'Frost', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Frost Wolf', 2, 140, 17, 0.9, 2.5, 9, 'melee', 'Slashing', 'Light', { howl: 0.3 }),
      text: 'Howl: every 6 seconds a wolf howls, and wolves near it deal 30% more damage for 3 seconds.',
      adjText: 'Units of a touching Frost building of another faction move 20% faster.',
      adj: { to: 'neighbor', spdMult: 1.2 } },
    { id: 'o_storm', name: 'Wyvern Roost', faction: 'Orcs', element: 'Storm', kind: 'spawner', rarity: 'Silver', w: 2, h: 1, cost: 75,
      unit: U('Wyvern Rider', 2, 60, 10, 1.0, 10, 8, 'flying', 'Piercing', 'Light', { harpoon: 3 }),
      text: 'Harpoon: every 3rd javelin at a flyer is a harpoon for triple damage.',
      adjText: 'Touching a Storm building of another faction: this Roost produces 1 extra rider.',
      adj: { to: 'self', addN: 1 } },
    { id: 'o_earth', name: 'Grunt Warrens', faction: 'Orcs', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Grunt', 4, 45, 6, 1.0, 2.5, 6.5, 'melee', 'Slashing', 'Unarmored', { growOnKill: true }),
      text: 'Bloodlust: each kill gives the Grunt +15% damage (up to +150%).',
      adjText: 'Units of a touching Earth building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },
    { id: 'o_shadow', name: 'Headhunter Camp', faction: 'Orcs', element: 'Shadow', kind: 'spawner', rarity: 'Silver', w: 1, h: 2, cost: 75,
      unit: U('Headhunter', 3, 35, 9, 1.1, 15, 6.5, 'ranged', 'Piercing', 'Light', { backline: true }),
      text: 'Snipe: targets ranged units, casters and siege in range before anything else.',
      adjText: 'Units of a touching Shadow building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'o_light', name: 'Ironhide Stockade', faction: 'Orcs', element: 'Light', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Ironhide', 3, 70, 6, 1.2, 2.5, 5.5, 'melee', 'Slashing', 'Heavy', { bristle: 0.6 }),
      text: 'Bristle: every 5 seconds its spikes rise for 2 seconds, and melee attackers take 60% of their damage back.',
      adjText: 'Units of a touching Light building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },

    // ---------------- UNDEAD: durable, slow to die ----------------
    { id: 'u_fire', name: 'Cinder Crypt', faction: 'Undead', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Cinder Ghoul', 2, 130, 9, 1.2, 2.5, 5, 'melee', 'Slashing', 'Medium', { deathBurst: { r: 3, dmg: 30 } }),
      text: 'Cinderburst: explodes when it dies, damaging up to 3 enemies around it.',
      adjText: 'Units of a touching Fire building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'u_frost', name: 'Bone Chill Obelisk', faction: 'Undead', element: 'Frost', kind: 'aura', rarity: 'Silver', w: 1, h: 1, cost: 60,
      aura: { traits: { summonOnDeath: 'skeleton' } }, auraAdj: { hpMult: 1.2 },
      text: 'Units from touching spawners always rise once as a skeleton when they die.',
      adjText: 'If a touching spawner is a Frost building of another faction, its units have 20% more health.' },
    { id: 'u_storm', name: 'Barrow of Wights', faction: 'Undead', element: 'Storm', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Wight', 2, 110, 10, 1.1, 2.5, 5.5, 'melee', 'Slashing', 'Light', { lifesteal: 0.3 }),
      text: 'Life drain: heals for 30% of the damage it deals.',
      adjText: 'Units of a touching Storm building of another faction attack 15% faster.',
      adj: { to: 'neighbor', atkMult: 1.15 } },
    { id: 'u_earth', name: 'Boneyard', faction: 'Undead', element: 'Earth', kind: 'spawner', rarity: 'Silver', w: 2, h: 2, cost: 75,
      unit: U('Bonehurler', 1, 200, 45, 3.4, 22, 3.5, 'siege', 'Siege', 'Medium', { splash: { r: 3, pct: 0.5 }, summonOnKill: true }),
      text: 'Grave shot: splashes (up to 3 enemies), and every enemy it kills rises as a skeleton for you. Cannot hit flyers.',
      adjText: 'Units of a touching Earth building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },
    { id: 'u_shadow', name: 'Wraithspire', faction: 'Undead', element: 'Shadow', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Wraith', 2, 120, 14, 1.2, 8, 7, 'flying', 'Magic', 'Unarmored', { harvest: true }),
      text: 'Soul harvest: every kill by a Wraith makes all future Wraiths 2% stronger for the rest of the battle.',
      adjText: 'Kills by units of a touching Shadow building of another faction feed the harvest too.',
      adj: { to: 'neighbor', feed: true } },
    { id: 'u_light', name: 'Pale Sanctum', faction: 'Undead', element: 'Light', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Pale Priest', 1, 90, 12, 1.6, 14, 5, 'caster', 'Magic', 'Unarmored', { heal: true }),
      text: 'Mend: every attack also heals the most wounded ally nearby.',
      adjText: 'Units of a touching Light building of another faction regenerate health.',
      adj: { to: 'neighbor', traits: { regen: true } } },

    // ---------------- DEMONS: few, elite ----------------
    { id: 'de_fire', name: 'Brimstone Altar', faction: 'Demons', element: 'Fire', kind: 'aura', rarity: 'Silver', w: 1, h: 1, cost: 60,
      aura: { dmgMult: 1.35, hpMult: 0.8 }, auraAdj: { hpMult: 1.25 },
      text: 'Pact: units from touching spawners deal 35% more damage but have 20% less health.',
      adjText: 'If a touching spawner is a Fire building of another faction, its units keep their full health.' },
    { id: 'de_frost', name: 'Rimefiend Gallery', faction: 'Demons', element: 'Frost', kind: 'spawner', rarity: 'Silver', w: 1, h: 2, cost: 75,
      unit: U('Rimefiend', 1, 110, 26, 1.5, 17, 6, 'ranged', 'Piercing', 'Light', { slow: true }),
      text: 'Ice spikes: every hit slows the target by 30%.',
      adjText: 'Units of a touching Frost building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },
    { id: 'de_storm', name: 'Tempest Throne', faction: 'Demons', element: 'Storm', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Storm Tyrant', 1, 180, 36, 2.2, 16, 5, 'caster', 'Magic', 'Unarmored', { splash: { r: 3.5, pct: 1 }, ramp: true }),
      text: 'Tempest: every attack splashes (up to 3 enemies), and each attack is 10% stronger than the last.',
      adjText: 'Units of a touching Storm building of another faction attack 15% faster.',
      adj: { to: 'neighbor', atkMult: 1.15 } },
    { id: 'de_earth', name: 'Gargoyle Perch', faction: 'Demons', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Gargoyle', 1, 170, 28, 1.8, 3, 7, 'flying', 'Siege', 'Heavy', { towerDive: true }),
      text: 'Tower dive: waits behind your front line until it reaches the enemy tower\'s range, then ignores enemy units and flies straight for the tower.',
      adjText: 'Units of a touching Earth building of another faction deal 50% more damage to the tower.',
      adj: { to: 'neighbor', traits: { towerBonus: 1.5 } } },
    // Imp Warren replaces Soul Market (placeholder numbers)
    { id: 'de_shadow', name: 'Imp Warren', faction: 'Demons', element: 'Shadow', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Shade Imp', 3, 100, 14, 0.8, 2.5, 8.5, 'melee', 'Slashing', 'Unarmored', { hex: 0.1 }), // Evan, 2026-12-19 ("Weaker imps"): health 130 to 100, damage 17 to 14 (placeholders)
      text: 'Hex: enemies hit deal 10% less damage for 3 seconds.',
      adjText: 'Units of a touching Shadow building of another faction deal 15% more damage.',
      adj: { to: 'neighbor', dmgMult: 1.15 } },
    { id: 'de_light', name: 'Fallen Bastion', faction: 'Demons', element: 'Light', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 60, // Evan's decision after balance pass 1: cost 50 to 60 and health 260 to 210 (placeholders)
      unit: U('Fallen Lancer', 1, 210, 24, 1.4, 2.5, 6.5, 'melee', 'Piercing', 'Heavy', { firstMult: 1.5 }), // Evan, 2026-12-19 ("Softer charge"): the charge hits 1.5x, was 3x
      text: 'Lance charge: its first attack deals 50% more damage.',
      adjText: 'Units of a touching Light building of another faction have 20% more health.',
      adj: { to: 'neighbor', hpMult: 1.2 } },

    // ---------------- BEASTKIN: want open space (Evan, 2026-12-22: "Both now"; names by Claude, all numbers placeholders) ----------------
    { id: 'b_fire', name: 'Cinderfox Burrow', faction: 'Beastkin', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 2, h: 2, shape: ['#.', '##'], cost: 50,
      unit: U('Cinderfox', 3, 75, 8, 0.9, 2.5, 10, 'melee', 'Slashing', 'Light', { trail: true }),
      text: 'Ember trail: near enemies it leaves burning ground behind it.' },
    { id: 'b_frost', name: 'Rimehorn Pasture', faction: 'Beastkin', element: 'Frost', kind: 'spawner', rarity: 'Gold', w: 4, h: 2, shape: ['####', '####'], cost: 110,
      unit: Object.assign(U('Rimehorn', 1, 800, 36, 1.7, 3, 5, 'melee', 'Piercing', 'Heavy', { trample: true }), { rad: 1.7 }),
      text: 'Trample: walks through enemies with less than a third of its health and slows them for 2 seconds.' },
    { id: 'b_storm', name: 'Stormcrow Rookery', faction: 'Beastkin', element: 'Storm', kind: 'spawner', rarity: 'Silver', w: 3, h: 3, shape: ['#..', '###', '#.#'], cost: 75,
      unit: U('Stormcrow', 4, 45, 7, 0.8, 3, 9.5, 'flying', 'Piercing', 'Unarmored', { mob: 0.1 }),
      text: 'Mob: deals 10% more damage for each other Stormcrow on the same target.' },
    { id: 'b_earth', name: 'Burrowback Sett', faction: 'Beastkin', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 2, h: 2, shape: ['##', '##'], cost: 50,
      unit: U('Burrowback', 1, 340, 22, 1.3, 2.5, 5.5, 'melee', 'Slashing', 'Heavy', { tunnel: true }),
      text: 'Tunnel: once the front lines meet, digs under the enemy front line and comes up behind it.' },
    { id: 'b_shadow', name: 'Duskpanther Thicket', faction: 'Beastkin', element: 'Shadow', kind: 'spawner', rarity: 'Bronze', w: 3, h: 2, shape: ['##.', '.##'], cost: 50,
      unit: U('Duskpanther', 1, 200, 24, 1.0, 2.5, 8.5, 'melee', 'Slashing', 'Medium', { pounce: 2 }),
      text: 'Pounce: its first hit on each enemy deals double damage.' },
    { id: 'b_light', name: 'Sunmane Rock', faction: 'Beastkin', element: 'Light', kind: 'aura', rarity: 'Silver', w: 1, h: 2, shape: ['#', '#'], cost: 60,
      aura: { pride: 0.05 },
      text: 'Pride: units from touching spawners have 5% more health and damage for each different spawner it touches.' },

    // ---------------- AUTOMATA: want copies ----------------
    { id: 'a_fire', name: 'Furnace Works', faction: 'Automata', element: 'Fire', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, shape: ['#.#', '###', '###'], cost: 110,
      unit: Object.assign(U('Furnace Golem', 1, 640, 38, 1.8, 3, 4.5, 'melee', 'Siege', 'Heavy', { meltdown: true }), { rad: 1.6 }),
      text: 'Meltdown: below 30% health it deals double damage but burns itself.' },
    { id: 'a_frost', name: 'Coldsteel Press', faction: 'Automata', element: 'Frost', kind: 'spawner', rarity: 'Bronze', w: 3, h: 2, shape: ['###', '.#.'], cost: 50,
      unit: U('Coldsteel Sentry', 2, 75, 8, 1.1, 15, 5, 'ranged', 'Piercing', 'Medium', { lock: true }),
      text: 'Lock on: each shot in a row at the same enemy deals 10% more damage, up to 100%.' },
    { id: 'a_storm', name: 'Sparkwright Shop', faction: 'Automata', element: 'Storm', kind: 'spawner', rarity: 'Silver', w: 3, h: 3, shape: ['.#.', '###', '#.#'], cost: 75,
      unit: U('Spark Drone', 2, 65, 13, 1.2, 9, 7, 'flying', 'Magic', 'Light', { relay: 0.5 }),
      text: 'Relay: for each other drone nearby, its hits jump to one more enemy (up to 3 in all) for 50% damage.' },
    { id: 'a_earth', name: 'Cobble Mill', faction: 'Automata', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 3, h: 1, shape: ['###'], cost: 50,
      unit: U('Cobblekin', 3, 85, 8, 1.2, 2.5, 5.5, 'melee', 'Siege', 'Medium', { reassemble: true }),
      text: 'Reassemble: when two Cobblekin fall close together, one rises again at full health.' },
    { id: 'a_shadow', name: 'Mirrorworks', faction: 'Automata', element: 'Shadow', kind: 'spawner', rarity: 'Silver', w: 4, h: 2, shape: ['####', '.##.'], cost: 75,
      unit: U('Decoy', 1, 480, 17, 1.3, 2.5, 6, 'melee', 'Slashing', 'Heavy', { lure: true }),
      text: 'Lure: enemies that attack from range must shoot a Decoy in reach first.' },
    { id: 'a_light', name: 'Beacon Relay', faction: 'Automata', element: 'Light', kind: 'aura', rarity: 'Bronze', w: 1, h: 1, shape: ['#'], cost: 55,
      aura: { traits: { charged: 0.6 } },
      text: 'Charged shells: the first unit each touching spawner sends in a round gets a shield worth 60% of its health.' },
  ];

  // ---------- upgrade paths (Evan approved the draft "Upgrade paths and new spawners", 2026-12-19: "Fine") ----------
  // A building's 4th level in battle makes you pick path A or B; the pick stays for that battle. No path adds units.
  // v: the path's number (all placeholders). grow: after the pick each later level adds CFG.pathGrow of v
  // (Evan: "Path grows too"; how much is a placeholder); paths with no number to scale have grow: false.
  // fit: how the enemy AI judges the path against what it has seen of your army (Evan: "Best fit"): base value, plus
  // weight times the share of flyers (fly), melee (melee), ranged units and casters (ranged), Piercing and Slashing
  // damage (phys) or Magic damage (magic) it saw.
  const P = (name, text, v, fit, grow) => ({ name, text, v, fit: fit || { base: 1 }, grow: grow !== false && v != null });
  const PATHS = {
    h_fire: { A: P('Opening volley', 'At round start the archers fire one volley at every enemy in range (up to 3).', 1, { base: 1, melee: 1 }),
      B: P('Fire arrows', 'Mark also burns the target for 3 seconds.', 3, { base: 1.2 }) },
    h_frost: { A: P('Frozen last stand', 'A Knight that dies freezes the enemies around it (up to 3) for 2 seconds.', 2, { base: 1, melee: 1 }),
      B: P('Shield wall', 'Knights take 30% less damage from ranged units and casters.', 0.3, { base: 0.6, ranged: 2 }) },
    h_storm: { A: P('Thunderclap', 'The charge stun also hits enemies within 2 m of the target (up to 3 in all).', 1, { base: 1, melee: 0.8 }),
      B: P('Ride through', 'After the charge, riders push through the front line to hit the back line.', null, { base: 0.8, ranged: 2 }) },
    h_earth: { A: P('Bristling line', 'Set spears comes back every 5 seconds.', 5, { base: 0.5, melee: 2 }),
      B: P('Skyguard', 'Double damage to flyers.', 1, { base: 0.3, fly: 3 }) },
    h_shadow: { A: P('Scouting', 'At the start of each build phase, reveals one building in the enemy base.', 1, { base: 0.2 }),
      B: P('Wider net', 'The aura also reaches diagonal neighbours.', null, { base: 1.5 }) },
    h_light: { A: P('Holy ground', 'Consecrate also heals allies on it 10% of their health.', 0.1, { base: 1.2 }),
      B: P('Avenger', 'When an ally near a Paladin dies, the Paladin deals double damage for 3 seconds.', 3, { base: 1 }) },
    d_fire: { A: P('Molten ground', 'Each burst leaves fire on the ground for 3 seconds (hits up to 3).', 3, { base: 1, melee: 0.8 }),
      B: P('Blast shield', 'Takes 40% less damage from units in front of it.', 0.4, { base: 1.1 }) },
    d_frost: { A: P('Shatterstrike', 'Hits also strike up to 2 enemies beside the target for 50%.', 0.5, { base: 1, melee: 0.8 }),
      B: P('Unstoppable', 'Immune to slows and stuns, and moves 30% faster.', 0.3, { base: 1 }) },
    d_storm: { A: P('Overcharge', 'The arc hits 2 extra enemies instead of 1.', 0.25, { base: 1.2 }), // arc damage follows the base arc (25% since Evan's "25% arc"; was 0.4),
      B: P('Grounding', 'Units of touching spawners take 25% less damage from Magic.', 0.25, { base: 0.3, magic: 3 }) },
    d_earth: { A: P('Aftershock', 'Every third hit stuns all enemies around the target (up to 3) for 1 second.', 1, { base: 1, melee: 0.8 }),
      B: P('Living stone', 'Regrows a shield worth 20% of its health every round.', 0.2, { base: 1.1 }) },
    d_shadow: { A: P('Rune of Binding', 'Hits also slow the target by 30%.', 0.3, { base: 1, melee: 0.6 }),
      B: P('Spreading rune', 'The weakness rune also lands on 2 enemies near the target.', null, { base: 1.1 }) },
    d_light: { A: P('Siege shells', 'Breach shot comes every 2nd shell.', 2, { base: 1.1 }, false),
      B: P('Flak', 'Can hit flyers.', null, { base: 0.2, fly: 3 }) },
    e_fire: { A: P('Wildfire', 'Burn spreads to one enemy beside the target.', 1, { base: 1.1 }),
      B: P('Phoenix', 'The first Adept to die each round rises again at full health.', null, { base: 1 }) },
    e_frost: { A: P('Frostbite', 'The dive (its first hit) freezes the target for 1 second.', 1, { base: 1, ranged: 0.6 }),
      B: P('Sky screen', 'Frostwings go for enemy flyers first and deal double damage to them.', 1, { base: 0.3, fly: 3 }) },
    e_storm: { A: P('Storm arrows', 'The piercing shot hits 2 enemies behind the target.', 0.6, { base: 1.1 }),
      B: P('Longbow', '40% more range.', 0.4, { base: 1 }) },
    e_earth: { A: P('Deep roots', 'Regeneration rises from 2% to 4% of health a second.', 0.04, { base: 1.1 }),
      B: P('Barkskin', 'Units of touching spawners take 20% less damage from Piercing and Slashing.', 0.2, { base: 0.4, phys: 1.5 }) },
    e_shadow: { A: P('Vanish', "After a kill, a Nightblade can't be targeted for 2 seconds.", 2, { base: 1 }),
      B: P('Bleed', 'Hits make the target lose another 20% of the hit over 3 seconds.', 0.2, { base: 1.1 }) },
    e_light: { A: P('Full moon', 'Units from the second trigger get 20% more health.', 0.2, { base: 0.9 }),
      B: P('Twin wells', 'The second-strongest touching spawner triggers again too.', null, { base: 1.3 }) },
    o_fire: { A: P('Big goblins', 'Flung goblins have double health and damage.', 1, { base: 1.1 }),
      B: P('Burning pitch', 'Shots leave fire on the ground for 3 seconds (hits up to 3).', 3, { base: 1, melee: 0.6 }) },
    o_frost: { A: P('Pack hunt', 'The Howl drives every ally nearby, not just wolves.', null, { base: 1.2 }),
      B: P('Hamstring', 'Bites slow the target by 30%.', 0.3, { base: 0.8, melee: 0.8 }) },
    o_storm: { A: P('Dive bomb', "Each rider's first javelin deals triple damage.", 2, { base: 1 }),
      B: P('Net throw', 'Hits on flyers pin them to the ground for 2 seconds, where melee can reach them.', 2, { base: 0.2, fly: 3 }) },
    o_earth: { A: P('Blood frenzy', 'The Bloodlust cap rises from +150% to +300%.', 3, { base: 1 }),
      B: P('War cry', 'When a Grunt gets a kill, nearby Grunts heal 10% of their health.', 0.1, { base: 1 }) },
    o_shadow: { A: P('Trophies', 'Each kill gives every Headhunter +5% damage for the rest of the battle.', 0.05, { base: 1.1 }),
      B: P('Poison darts', 'Hits deal another 30% of the damage over 3 seconds.', 0.3, { base: 1 }) },
    o_light: { A: P('Barbed hide', 'Bristle returns 120% instead of 60%.', 1.2, { base: 0.5, melee: 1.5 }),
      B: P('Taunt', 'Enemies in reach must attack an Ironhide first.', null, { base: 1 }) },
    u_fire: { A: P('Bigger blast', 'Cinderburst reaches 50% farther and deals 50% more damage.', 0.5, { base: 1.1 }),
      B: P('Ash cloud', 'The explosion makes nearby enemies (up to 3) miss 30% of their attacks for 3 seconds.', 0.3, { base: 1 }) },
    u_frost: { A: P('Bone army', "Skeletons that rise from touching spawners' units have double health.", 1, { base: 1.1 }),
      B: P('Grave chill', "When a touching spawner's unit dies, enemies around it (up to 3) are slowed for 2 seconds.", 2, { base: 0.8, melee: 0.6 }) },
    u_storm: { A: P('Soul siphon', 'Life drain rises from 30% to 60%.', 0.6, { base: 1.1 }),
      B: P('Withering touch', 'Hits stop the target healing or regenerating for 3 seconds.', 3, { base: 0.6 }) },
    u_earth: { A: P('Bone shrapnel', 'Skeletons it raises explode when they die (up to 3 enemies).', 20, { base: 1 }),
      B: P('Plague shot', 'The splash leaves a poison cloud for 3 seconds (hits up to 3).', 3, { base: 1.1 }) },
    u_shadow: { A: P('Endless hunger', 'Each kill makes future Wraiths 4% stronger instead of 2%.', 0.04, { base: 1.1 }),
      B: P('Phase', 'Wraiths dodge 30% of Piercing and Slashing attacks.', 0.3, { base: 0.4, phys: 1.5 }) },
    u_light: { A: P('Mass mend', 'Each heal also heals 2 more allies for half as much.', 0.5, { base: 1.1 }),
      B: P('Dark rite', 'Healed allies deal 20% more damage for 2 seconds.', 0.2, { base: 1 }) },
    de_fire: { A: P('Hellfire', 'The damage bonus rises from 35% to 55%, and the health cost stays.', 0.55, { base: 1.1 }),
      B: P('Bound pact', 'The damage bonus drops to 25%, with no health cost.', 0.25, { base: 1 }) },
    de_frost: { A: P('Frozen solid', 'Every 4th hit freezes the target for 1.5 seconds.', 1.5, { base: 1 }),
      B: P('Ice lance', 'Hits also strike the enemy behind the target for 60%.', 0.6, { base: 1.1 }) },
    de_storm: { A: P('Eye of the storm', 'The Tempest build-up carries over between rounds.', null, { base: 1.2 }),
      B: P('Static shield', 'Takes 30% less damage once it has built up 5 times.', 0.3, { base: 1 }) },
    de_earth: { A: P('Stone form', 'Takes 50% less damage until it starts its dive.', 0.5, { base: 1, fly: 0.5 }),
      B: P('Crushing dive', 'Its first hit on the tower deals triple damage.', 2, { base: 1.1 }) },
    de_shadow: { A: P('Shadow step', 'Imps blink behind the enemy front line once the lines meet.', null, { base: 0.6, ranged: 2 }),
      B: P('Soul feast', 'An Imp heals 20% of its health when an enemy dies near it.', 0.2, { base: 1 }) },
    de_light: { A: P('Second charge', 'The lance charge comes back every 6 seconds.', 6, { base: 1.2 }),
      B: P('Fallen wings', 'The Lancer flies over the front line to charge the back line.', null, { base: 0.6, ranged: 2 }) },
    // Beastkin and Automata: path names and effects drafted by Claude (2026-12-22), placeholders
    b_fire: { A: P('Lingering embers', 'The trail burns 2 seconds longer.', 2, { base: 1, melee: 0.8 }),
      B: P('Last spark', 'A Cinderfox that dies leaves a fire that burns for 3 seconds.', 3, { base: 1, melee: 0.6 }) },
    b_frost: { A: P('Frozen hooves', 'The first time it tramples an enemy, that enemy freezes for 1 second.', 1, { base: 1, melee: 1 }),
      B: P('Crushing hooves', 'The first time it tramples an enemy, it also deals 80% of its damage to it.', 0.8, { base: 1.1, melee: 0.6 }) },
    b_storm: { A: P('Murder of crows', 'Mob rises from 10% to 18%.', 0.18, { base: 1.1 }),
      B: P('Eye peck', 'Enemies hit miss 20% of their attacks for 3 seconds.', 0.2, { base: 1, melee: 0.5 }) },
    b_earth: { A: P('Cave-in', 'Coming up stuns the enemies around it (up to 3) for 1.5 seconds.', 1.5, { base: 1, ranged: 0.8 }),
      B: P('Packed earth', 'Comes up with a shield worth 40% of its health.', 0.4, { base: 1.1 }) },
    b_shadow: { A: P('Long leap', 'Pounces on new enemies from up to 7 m away.', 7, { base: 1, ranged: 0.8 }, false),
      B: P('Savage pounce', 'Pounce deals triple damage.', 1, { base: 1.1 }) },
    b_light: { A: P('Great pride', 'The bonus rises from 5% to 9% for each different spawner.', 0.09, { base: 1.1 }),
      B: P('Swift pride', 'Units also attack 4% faster for each different spawner.', 0.04, { base: 1 }) },
    a_fire: { A: P('Overheat', 'Meltdown starts below 50% health.', 0.5, { base: 1.1 }, false),
      B: P('Core blast', 'Explodes when it dies for 150 damage (up to 3 enemies).', 150, { base: 1, melee: 0.6 }) },
    a_frost: { A: P('Frost rounds', 'Every 5th shot in a row at the same enemy freezes it for 1 second.', 1, { base: 1, melee: 0.6 }),
      B: P('Quick relock', 'A new target keeps half of the lock.', 0.5, { base: 1.1 }, false) },
    a_storm: { A: P('Strong relay', 'Jumps deal 80% damage instead of 50%.', 0.8, { base: 1.1 }),
      B: P('Short circuit', 'Every 4th hit stuns the target for 0.8 seconds.', 0.8, { base: 1 }) },
    a_earth: { A: P('Solid bond', 'The one that rises has 60% more health and damage.', 0.6, { base: 1.1 }),
      B: P('Loose stones', 'Rising stuns the enemies around it (up to 3) for 1 second.', 1, { base: 0.9, melee: 0.8 }) },
    a_shadow: { A: P('Mirror shards', 'Ranged attackers take 30% of their damage back.', 0.3, { base: 0.5, ranged: 2 }),
      B: P('Smoke and glass', "When a Decoy dies, your units near it can't be targeted for 2 seconds.", 2, { base: 1 }) },
    a_light: { A: P('Spare shells', 'The first 2 units get the shield.', 2, { base: 1.1 }, false),
      B: P('Live shells', 'Units deal 25% more damage while they have a shield.', 0.25, { base: 1 }) },
  };
  BUILDINGS.forEach(b => { b.paths = PATHS[b.id]; });

  // Fixed grid growth: a centred gridStart x gridStart square is open at the start, then unlockPerRound tiles a round,
  // ring by ring outward: each ring's edge tiles clockwise from the top, then its corners. Owner's decision 2026-12-18
  // ("Make the bases bigger"): the board grew from 5x5 (centre 3x3, 2 a round) to 7x7. After the tenth playtest ("Smaller start")
  // a battle opened only the centre 3x3 and 3 tiles a round. After critic pass 11 (Evan, 2026-12-19: "Have more of the grid open
  // from the start") the centre 5x5 is open, still 3 tiles a round; 7x7, centre 5x5 and 3 a round are placeholders.
  const START_CELLS = [], UNLOCK_ORDER = [];
  (function () {
    const W = CFG.gridW, H = CFG.gridH, s = CFG.gridStart, x0 = Math.floor((W - s) / 2), y0 = Math.floor((H - s) / 2);
    for (let y = y0; y < y0 + s; y++) for (let x = x0; x < x0 + s; x++) START_CELLS.push([x, y]);
    for (let r = 1; x0 - r >= 0 || y0 - r >= 0; r++) {
      const a = x0 - r, b = y0 - r, c = x0 + s - 1 + r, d = y0 + s - 1 + r, edges = [], corners = [[a, b], [c, b], [c, d], [a, d]];
      for (let x = a + 1; x < c; x++) edges.push([x, b]);
      for (let y = b + 1; y < d; y++) edges.push([c, y]);
      for (let x = c - 1; x > a; x--) edges.push([x, d]);
      for (let y = d - 1; y > b; y--) edges.push([a, y]);
      for (const p of edges.concat(corners)) if (p[0] >= 0 && p[1] >= 0 && p[0] < W && p[1] < H) UNLOCK_ORDER.push(p);
    }
  })();

  // co-op only (kept out of CFG so solo Echoes keep their rules version). Placeholder: each extra player widens the lane by half
  const COOP_CFG = { laneWiden: 0.5 };
  const DATA = { TYPE_TABLE, CFG, COOP_CFG, FACTIONS, ELEMENTS, BONUS_INFO, SUMMONS, BUILDINGS, PATHS, START_CELLS, UNLOCK_ORDER };
  if (typeof module !== 'undefined' && module.exports) module.exports = DATA; else root.DATA = DATA;
})(typeof window !== 'undefined' ? window : globalThis);
