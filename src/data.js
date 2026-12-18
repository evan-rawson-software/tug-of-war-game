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
    gridW: 7, gridH: 7, gridStart: 3, unlockPerRound: 3,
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
    loneN: 1, loneEvery: 3, pennantStep: 0.04, // Mixed Ranks Pennant: +4% damage per kind of spawner placed (placeholder)
    // Boss rules (owner's decision after the ninth playtest: "A few rules", then "Swarm Lord and Last Stand"); one is rolled per run.
    // Swarm Lord: its spawners send swarmN extra units, each with swarmHp of the health. Last Stand: below lastStandAt of its
    // tower's life, its units deal lastStandDmg times the damage. All four numbers are placeholders (demo only); in the sims
    // the boss is won 74% with no rule, 68% with Swarm Lord, and 68% with Last Stand at double damage (72% at 1.3x).
    swarmN: 1, swarmHp: 0.6, lastStandAt: 0.5, lastStandDmg: 2,
  };

  const FACTIONS = ['Humans', 'Dwarves', 'Elves', 'Orcs', 'Undead', 'Demons'];
  const ELEMENTS = ['Fire', 'Frost', 'Storm', 'Earth', 'Shadow', 'Light'];

  const BONUS_INFO = {
    Humans: ['Discipline', 'units take 20% less damage', 'Veterans: survivors gain +6% health and damage every round'],
    Elves: ['Swiftness', 'units move and attack 25% faster', 'Double Strike: every third attack hits twice'],
    Dwarves: ['Master Craft', 'building upgrades cost 30% less', 'Masterwork: every building you place arrives at level 2'],
    Orcs: ['Warband', 'spawners produce 1 extra unit', 'War Drums: every third round spawners trigger twice'],
    Undead: ['Reanimation', '30% chance a dead unit rises as a skeleton', 'Bone Colossus: every 30 deaths on the lane builds a giant'],
    Demons: ['Terror', 'enemies near your units deal 20% less damage', 'Hellgate: every third round a greater demon joins your front line'],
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
    colossus: { name: 'Bone Colossus', rad: 1.7, hp: 900, dmg: 45, ivl: 1.6, rng: 3, spd: 4.5, kind: 'melee', dt: 'Siege', at: 'Heavy', traits: { splash: { r: 3, pct: 0.5 } } },
    greaterDemon: { name: 'Greater Demon', rad: 1.5, hp: 700, dmg: 50, ivl: 1.5, rng: 3, spd: 6, kind: 'melee', dt: 'Magic', at: 'Heavy', traits: {} },
  };

  function U(name, n, hp, dmg, ivl, rng, spd, kind, dt, at, traits) {
    return { name, n, hp, dmg, ivl, rng, spd, kind, dt, at, traits: traits || {} };
  }

  const BUILDINGS = [
    // ---------------- HUMANS: sturdy, low damage ----------------
    { id: 'h_fire', name: 'Ember Range', faction: 'Humans', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Ember Archer', 2, 70, 7, 1.2, 16, 6, 'ranged', 'Piercing', 'Medium', { mark: true }),
      text: 'Mark: arrows mark targets; your melee units deal 30% more damage to marked enemies.',
      adjText: 'A touching Fire building of another faction has its units apply Mark too.',
      adj: { to: 'neighbor', traits: { mark: true } },
      upA: 'At round start the archers fire one volley that hits every enemy in range.', upB: 'One more archer per spawn.' },
    { id: 'h_frost', name: 'Winterguard Keep', faction: 'Humans', element: 'Frost', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Winterguard Knight', 2, 320, 12, 1.3, 2.5, 5.5, 'melee', 'Slashing', 'Heavy', { guard: true }),
      text: 'Guard: enemies in reach must attack a Knight before any other unit.',
      adjText: 'Units of a touching Frost building of another faction take 20% less damage.',
      adj: { to: 'neighbor', traits: { ward: 0.8 } },
      upA: 'A Knight that dies freezes the enemies around it for a moment.', upB: 'Knights gain more health.' },
    { id: 'h_storm', name: 'Crossroads Market', faction: 'Humans', element: 'Storm', kind: 'economy', rarity: 'Bronze', w: 1, h: 1, cost: 40,
      econ: 'factions',
      text: 'Pays 5 gold each round for each different faction among your placed buildings.',
      adjText: 'A touching Storm building of another faction counts as two factions.',
      upA: 'Also pays for each different element.', upB: 'More gold per faction.' },
    { id: 'h_earth', name: 'Pikeyard', faction: 'Humans', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Pikeman', 2, 130, 8, 1.1, 3.5, 5.5, 'melee', 'Piercing', 'Heavy', { reach: true }),
      text: 'Reach: Pikemen can hit flying units.',
      adjText: 'Melee units from a touching Earth building of another faction gain Reach.',
      adj: { to: 'neighbor', traits: { reach: true } },
      upA: 'Pikemen brace and deal double damage to anything that walks into them.', upB: 'Pikemen gain more health.' },
    { id: 'h_shadow', name: "Spymaster's Lodge", faction: 'Humans', element: 'Shadow', kind: 'aura', rarity: 'Silver', w: 1, h: 1, cost: 60,
      aura: { traits: { cloak: true } }, auraAdj: { traits: { firstMult: 2.5 } },
      text: 'Units from touching spawners are cloaked: enemies cannot target them until they first attack.',
      adjText: "If a touching spawner is a Shadow building of another faction, its units' first attack is a critical hit.",
      upA: "At the start of each build phase, reveals one building in the enemy's hidden base.", upB: 'The aura also reaches diagonal neighbours.' },
    { id: 'h_light', name: 'Tithe Chapel', faction: 'Humans', element: 'Light', kind: 'economy', rarity: 'Silver', w: 1, h: 2, cost: 60,
      econ: 'survivors',
      text: 'Pays 1 gold for each of your units that survived the round (up to 60).',
      adjText: 'Survivors from a touching Light building of another faction count double.',
      upA: 'Survivors also heal a little when the round starts.', upB: 'More gold per survivor.' },

    // ---------------- DWARVES: few, slow, heavy hits ----------------
    { id: 'd_fire', name: 'Rune Forge', faction: 'Dwarves', element: 'Fire', kind: 'economy', rarity: 'Silver', w: 2, h: 1, cost: 60,
      econ: 'upgrades',
      text: 'At the end of each round, refunds 40% of the gold you spent on building upgrades that phase.',
      adjText: 'Upgrades of a touching Fire building of another faction cost 25% less.' },
    { id: 'd_frost', name: 'Frostbreaker Hall', faction: 'Dwarves', element: 'Frost', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Frostbreaker', 1, 260, 34, 1.8, 2.5, 4.5, 'melee', 'Siege', 'Heavy', { shred: true }),
      text: 'Sunder: enemies hit take 25% more damage from everything for 3 seconds.',
      adjText: 'Units of a touching Frost building of another faction gain Sunder.',
      adj: { to: 'neighbor', traits: { shred: true } } },
    { id: 'd_storm', name: 'Lightning Rod', faction: 'Dwarves', element: 'Storm', kind: 'aura', rarity: 'Bronze', w: 1, h: 1, cost: 40,
      aura: { traits: { chain1: true } }, auraAdj: { traits: { stunFirst: true } },
      text: "Attacks of units from touching spawners always arc to one extra enemy for 40% damage.",
      adjText: "If a touching spawner is a Storm building of another faction, its units' first hit also stuns." },
    { id: 'd_earth', name: 'Motherlode', faction: 'Dwarves', element: 'Earth', kind: 'economy', rarity: 'Gold', w: 3, h: 3, cost: 100,
      econ: 'stood',
      text: 'Pays 6 gold, plus 4 more for every round it has stood. Selling it resets the count.',
      adjText: 'Each touching Earth building of another faction adds 4 gold per round.' },
    { id: 'd_shadow', name: "Runecaster's Vault", faction: 'Dwarves', element: 'Shadow', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Runecaster', 1, 150, 30, 2.0, 15, 4.5, 'caster', 'Magic', 'Medium', { weaken: true }),
      text: 'Rune of Weakness: enemies hit deal 25% less damage for 3 seconds.',
      adjText: 'Units of a touching Shadow building of another faction gain Rune of Weakness.',
      adj: { to: 'neighbor', traits: { weaken: true } } },
    { id: 'd_light', name: 'Dawn Cannon', faction: 'Dwarves', element: 'Light', kind: 'spawner', rarity: 'Silver', w: 2, h: 2, cost: 75,
      unit: U('Dawn Cannon', 1, 240, 55, 3.5, 24, 3.5, 'siege', 'Siege', 'Heavy', { splash: { r: 3, pct: 0.6 }, towerBonus: 1.5 }),
      text: 'Long range. Shots splash (up to 3 enemies), and deal 50% more damage to the enemy tower. Cannot hit flyers.',
      adjText: 'Units of a touching Light building of another faction deal 50% more damage to the tower.',
      adj: { to: 'neighbor', traits: { towerBonus: 1.5 } } },

    // ---------------- ELVES: fast, fragile, light hits ----------------
    { id: 'e_fire', name: 'Sunfire Circle', faction: 'Elves', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Flame Adept', 2, 40, 11, 1.2, 14, 7, 'caster', 'Magic', 'Unarmored', { burn: true }),
      text: 'Burn: enemies hit keep taking damage for 3 seconds.',
      adjText: 'Units of a touching Fire building of another faction gain Burn.',
      adj: { to: 'neighbor', traits: { burn: true } } },
    { id: 'e_frost', name: 'Frostwing Aerie', faction: 'Elves', element: 'Frost', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Frostwing', 2, 55, 9, 0.8, 3, 10, 'flying', 'Slashing', 'Light', { backline: true }),
      text: 'Dive: once the two front lines meet, flies over them to attack ranged units, casters and siege first. Until then it stays behind your front line.',
      adjText: 'Units of a touching Frost building of another faction move 25% faster.',
      adj: { to: 'neighbor', spdMult: 1.25 } },
    { id: 'e_storm', name: 'Stormbow Lodge', faction: 'Elves', element: 'Storm', kind: 'spawner', rarity: 'Silver', w: 1, h: 2, cost: 75,
      unit: U('Stormbow', 3, 45, 10, 0.9, 18, 7, 'ranged', 'Piercing', 'Light', { pierce: true }),
      text: 'Piercing shot: each arrow also hits the enemy behind the target for 60%.',
      adjText: 'Units of a touching Storm building of another faction gain Piercing shot.',
      adj: { to: 'neighbor', traits: { pierce: true } } },
    { id: 'e_earth', name: 'Heartwood Grove', faction: 'Elves', element: 'Earth', kind: 'aura', rarity: 'Silver', w: 2, h: 1, cost: 60,
      aura: { traits: { regen: true } }, auraAdj: { hpMult: 1.2 },
      text: 'Units from touching spawners regenerate 2% of their health every second.',
      adjText: 'If a touching spawner is an Earth building of another faction, its units also have 20% more health.' },
    { id: 'e_shadow', name: 'Nightblade Den', faction: 'Elves', element: 'Shadow', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Nightblade', 2, 60, 9, 0.7, 2.5, 9, 'melee', 'Slashing', 'Medium', { execute: true }),
      text: 'Finisher: double damage to enemies below 30% health.',
      adjText: 'Units of a touching Shadow building of another faction gain Finisher.',
      adj: { to: 'neighbor', traits: { execute: true } } },
    { id: 'e_light', name: 'Moonwell', faction: 'Elves', element: 'Light', kind: 'aura', rarity: 'Gold', w: 3, h: 3, cost: 100,
      aura: { retrigger: true }, auraAdj: { retriggerAlso: true },
      text: 'Each round, the strongest spawner touching the Moonwell triggers a second time.',
      adjText: 'Every touching Light spawner of another faction is triggered again as well.' },

    // ---------------- ORCS: many cheap bodies ----------------
    { id: 'o_fire', name: 'Doomflinger Pit', faction: 'Orcs', element: 'Fire', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Doomflinger', 1, 110, 42, 3.0, 22, 4, 'siege', 'Siege', 'Unarmored', { splash: { r: 3, pct: 0.6 }, launch: true }),
      text: 'Flings goblins: shots splash (up to 3 enemies), and every second shot drops a goblin fighter where it lands. Cannot hit flyers.',
      adjText: 'A touching Fire spawner of another faction produces 1 extra unit.',
      adj: { to: 'neighbor', addN: 1 } },
    // replaces Plunder Camp (owner's decisions 2026-12-17); 5 gold per element is a placeholder
    { id: 'o_frost', name: 'Frostfang Bazaar', faction: 'Orcs', element: 'Frost', kind: 'economy', rarity: 'Bronze', w: 1, h: 1, cost: 40,
      econ: 'elements',
      text: 'Pays 5 gold each round for each different element among your placed buildings.',
      adjText: 'A touching Frost building of another faction counts as one extra element.' },
    { id: 'o_storm', name: 'Wyvern Roost', faction: 'Orcs', element: 'Storm', kind: 'spawner', rarity: 'Silver', w: 2, h: 1, cost: 75,
      unit: U('Wyvern Rider', 2, 60, 10, 1.0, 10, 8, 'flying', 'Piercing', 'Light', { antiAir: true }),
      text: 'Sky hunters: flying javelin throwers that deal 75% more damage to other flyers.',
      adjText: 'Touching a Storm building of another faction: this Roost produces 1 extra rider.',
      adj: { to: 'self', addN: 1 } },
    { id: 'o_earth', name: 'Grunt Warrens', faction: 'Orcs', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Grunt', 4, 45, 6, 1.0, 2.5, 6.5, 'melee', 'Slashing', 'Unarmored', { growOnKill: true }),
      text: 'Bloodlust: each kill gives the Grunt +15% damage (up to +150%).',
      adjText: 'Units of a touching Earth building of another faction gain Bloodlust.',
      adj: { to: 'neighbor', traits: { growOnKill: true } } },
    { id: 'o_shadow', name: 'Headhunter Camp', faction: 'Orcs', element: 'Shadow', kind: 'spawner', rarity: 'Silver', w: 1, h: 2, cost: 75,
      unit: U('Headhunter', 3, 35, 9, 1.1, 15, 6.5, 'ranged', 'Piercing', 'Light', { backline: true }),
      text: 'Snipe: targets ranged units, casters and siege in range before anything else.',
      adjText: "The first attack of units from a touching Shadow building of another faction is a critical hit.",
      adj: { to: 'neighbor', traits: { firstMult: 2.5 } } },
    { id: 'o_light', name: 'Ironhide Stockade', faction: 'Orcs', element: 'Light', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Ironhide', 3, 70, 6, 1.2, 2.5, 5.5, 'melee', 'Slashing', 'Heavy', { thorns: true }),
      text: 'Spiked armor: melee attackers take 25% of their damage back.',
      adjText: 'Units of a touching Light building of another faction gain Spiked armor.',
      adj: { to: 'neighbor', traits: { thorns: true } } },

    // ---------------- UNDEAD: durable, slow to die ----------------
    { id: 'u_fire', name: 'Cinder Crypt', faction: 'Undead', element: 'Fire', kind: 'spawner', rarity: 'Bronze', w: 1, h: 2, cost: 50,
      unit: U('Cinder Ghoul', 2, 130, 9, 1.2, 2.5, 5, 'melee', 'Slashing', 'Medium', { deathBurst: { r: 3, dmg: 30 } }),
      text: 'Cinderburst: explodes when it dies, damaging up to 3 enemies around it.',
      adjText: 'Units of a touching Fire building of another faction also explode when they die.',
      adj: { to: 'neighbor', traits: { deathBurst: { r: 3, dmg: 20 } } } },
    { id: 'u_frost', name: 'Bone Chill Obelisk', faction: 'Undead', element: 'Frost', kind: 'aura', rarity: 'Silver', w: 1, h: 1, cost: 60,
      aura: { traits: { summonOnDeath: 'skeleton' } }, auraAdj: { traits: { slow: true } },
      text: 'Units from touching spawners always rise once as a skeleton when they die.',
      adjText: 'If a touching spawner is a Frost building of another faction, its units also slow what they hit.' },
    { id: 'u_storm', name: 'Barrow of Wights', faction: 'Undead', element: 'Storm', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 50,
      unit: U('Wight', 2, 110, 10, 1.1, 2.5, 5.5, 'melee', 'Slashing', 'Light', { lifesteal: 0.3 }),
      text: 'Life drain: heals for 30% of the damage it deals.',
      adjText: 'Units of a touching Storm building of another faction gain Life drain.',
      adj: { to: 'neighbor', traits: { lifesteal: 0.3 } } },
    { id: 'u_earth', name: 'Bonehurler', faction: 'Undead', element: 'Earth', kind: 'spawner', rarity: 'Silver', w: 2, h: 2, cost: 75,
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
      adjText: 'Units of a touching Frost building of another faction also slow what they hit.',
      adj: { to: 'neighbor', traits: { slow: true } } },
    { id: 'de_storm', name: 'Tempest Throne', faction: 'Demons', element: 'Storm', kind: 'spawner', rarity: 'Gold', w: 3, h: 3, cost: 110,
      unit: U('Storm Tyrant', 1, 180, 36, 2.2, 16, 5, 'caster', 'Magic', 'Unarmored', { splash: { r: 3.5, pct: 1 }, ramp: true }),
      text: 'Tempest: every attack splashes (up to 3 enemies), and each attack is 10% stronger than the last.',
      adjText: 'Attacks of units from a touching Storm building of another faction arc to one extra enemy.',
      adj: { to: 'neighbor', traits: { chain1: true } } },
    { id: 'de_earth', name: 'Gargoyle Perch', faction: 'Demons', element: 'Earth', kind: 'spawner', rarity: 'Bronze', w: 1, h: 1, cost: 50,
      unit: U('Gargoyle', 1, 170, 28, 1.8, 3, 7, 'flying', 'Siege', 'Heavy', { towerDive: true }),
      text: 'Tower dive: waits behind your front line until it reaches the enemy tower\'s range, then ignores enemy units and flies straight for the tower.',
      adjText: 'Units of a touching Earth building of another faction deal 50% more damage to the tower.',
      adj: { to: 'neighbor', traits: { towerBonus: 1.5 } } },
    { id: 'de_shadow', name: 'Soul Market', faction: 'Demons', element: 'Shadow', kind: 'economy', rarity: 'Bronze', w: 1, h: 1, cost: 40,
      econ: 'deaths',
      text: 'Pays 2 gold for each of your units that died last round (up to 50).',
      adjText: 'Deaths of units from a touching Shadow building of another faction pay double.' },
    { id: 'de_light', name: 'Fallen Bastion', faction: 'Demons', element: 'Light', kind: 'spawner', rarity: 'Bronze', w: 2, h: 1, cost: 60, // Evan's decision after balance pass 1: cost 50 to 60 and health 260 to 210 (placeholders)
      unit: U('Fallen Lancer', 1, 210, 24, 1.4, 2.5, 6.5, 'melee', 'Piercing', 'Heavy', { firstMult: 3 }),
      text: 'Lance charge: its first attack deals triple damage.',
      adjText: "The first attack of units from a touching Light building of another faction is a critical hit.",
      adj: { to: 'neighbor', traits: { firstMult: 2.5 } } },
  ];

  // Fixed grid growth: a centred gridStart x gridStart square is open at the start, then unlockPerRound tiles a round,
  // ring by ring outward: each ring's edge tiles clockwise from the top, then its corners. Owner's decision 2026-12-18
  // ("Make the bases bigger"): the board grew from 5x5 (centre 3x3, 2 a round) to 7x7. After the tenth playtest ("Smaller start")
  // a battle opens only the centre 3x3 and 3 tiles a round; 7x7, centre 3x3 and 3 a round are placeholders.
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
  const DATA = { TYPE_TABLE, CFG, COOP_CFG, FACTIONS, ELEMENTS, BONUS_INFO, SUMMONS, BUILDINGS, START_CELLS, UNLOCK_ORDER };
  if (typeof module !== 'undefined' && module.exports) module.exports = DATA; else root.DATA = DATA;
})(typeof window !== 'undefined' ? window : globalThis);
