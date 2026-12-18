// Tug of War battle demo: rules and enemy AI. No DOM in this file.
(function (root) {
  const D = (typeof module !== 'undefined' && module.exports) ? require('./data.js') : root.DATA;
  const { CFG, TYPE_TABLE, FACTIONS, ELEMENTS, SUMMONS, BUILDINGS, START_CELLS, UNLOCK_ORDER } = D;
  const DEF = {}; BUILDINGS.forEach(b => { DEF[b.id] = b; });
  const DTYPES = ['Slashing', 'Piercing', 'Magic', 'Siege'];
  const ATYPES = ['Unarmored', 'Light', 'Medium', 'Heavy'];
  const SAFETY_MAX_UNITS = 1200; // browser safety valve for summoned units only, not a design rule

  function rngFrom(seed) { let a = seed >>> 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const zeroTypes = () => ({ Slashing: 0, Piercing: 0, Magic: 0, Siege: 0, Other: 0 });

  // ---------- setup ----------
  function rollEnemy(seed) {
    const r = rngFrom(seed);
    // a Fisher-Yates shuffle: sorting with a random comparator depends on each browser's sort
    const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = a[i]; a[i] = a[j]; a[j] = t; } return a; };
    const f = shuffle(FACTIONS).slice(0, 2);
    const cands = shuffle(BUILDINGS.filter(b => f.includes(b.faction)));
    const pool = []; let econ = 0, aura = 0;
    for (const b of cands) {
      if (pool.length >= 6) break;
      if (b.kind === 'economy') { if (econ >= 1) continue; econ++; }
      if (b.kind === 'aura') { if (aura >= 1) continue; aura++; }
      pool.push(b.id);
    }
    const spawners = pool.filter(id => DEF[id].kind === 'spawner');
    const melee = spawners.find(id => DEF[id].unit.kind === 'melee') || spawners[0];
    const second = spawners.find(id => id !== melee) || melee;
    return { seed, factions: f, pool, elements: [...new Set(pool.map(id => DEF[id].element))], opening: [melee, second] };
  }

  // Sides are bases. Co-op (owner's decisions 2026-12-18): up to 4 players share one lane and one tower, and the enemy
  // gets one base per player. Bases alternate player, enemy: 0 and 1 are the leads, which hold each team's tower;
  // player k is base 2k and its enemy base is 2k+1. A unit's side is its team (0 or 1) and its owner is its base.
  function newSide(idx, loadoutIds) {
    return {
      idx, team: idx & 1, gold: CFG.startGold, mine: 0, towerLvl: 0, towerHp: CFG.towerHp, towerMaxHp: CFG.towerHp, towerCd: 0,
      cells: {}, unlocked: {}, placed: [], loadout: loadoutIds.map(id => DEF[id]),
      counts: {}, levels: {}, dealt: zeroTypes(), taken: zeroTypes(), towerDmgRound: 0, towerDmgTotal: 0,
      deathsRound: 0, deathsPay: 0, upgradeSpentPhase: 0, spawnTally: null, lastIncome: [], thunderT: 0, colossus: 0,
      nextUid: 1, soldThisPhase: false, towerDmgBonus: 0, spawnLog: {}, rules: {},
    };
  }

  // co-op (optional): opts.coop = [{ ids, enemy, player, foe }, ...] for players 2 to 4, each with its own enemy base
  function newBattle(playerIds, enemy, opts) {
    opts = opts || {};
    const extra = opts.coop || [], n = 1 + extra.length;
    const sides = [newSide(0, playerIds), newSide(1, enemy.pool)];
    extra.forEach((c, k) => { sides.push(newSide(2 + 2 * k, c.ids), newSide(3 + 2 * k, c.enemy.pool)); });
    const st = {
      round: 1, phase: 'build', t: 0, units: [], sides,
      winner: null, fx: [], history: {}, rng: rngFrom((enemy.seed || 1) * 7919 + 13), enemy, nextUnit: 1, depth: 0,
      ai: Object.assign({ delay: 1, mistake: 0.15 }, opts.ai || {}), time: 0,
      players: n, laneHalf: CFG.laneHalf * (1 + D.COOP_CFG.laneWiden * (n - 1)), // placeholder: the lane widens per extra player
    };
    sides[1].foe = enemy; extra.forEach((c, k) => { sides[3 + 2 * k].foe = c.enemy; });
    // run layer (optional): opts.player / opts.enemy = { tagBonus: { Humans: 1 }, gold, income, towerHp, towerDmg, startLevel }
    const runOpts = [opts.player, opts.enemy]; extra.forEach(c => runOpts.push(c.player, c.foe));
    runOpts.forEach((x, i) => {
      if (!x) return; const s = st.sides[i];
      s.tagBonus = x.tagBonus || null; s.bonusIncome = x.income || 0; s.gold += x.gold || 0;
      if (i < 2) { s.towerHp += x.towerHp || 0; s.towerMaxHp += x.towerHp || 0; s.towerDmgBonus += x.towerDmg || 0; } // one tower per team
      s.startLevel = x.startLevel || 1; // owner's decision after the eighth playtest: later enemies' buildings arrive upgraded
      s.peak = x.peak || null; // owner's decision after the ninth playtest: { id, level } the enemy's strongest spawner arrives at
      s.rules = Object.assign({}, x.rules || {}); // rule relics (owner's decision after the ninth playtest): { lattice, kinship, pennant, skyhook, lone }; boss rules: { swarm, laststand }
    });
    for (const s of st.sides) { setUnlocked(s, 1); recount(s); }
    // Echoes (docs/design-decisions.md, "Rebuild their real base"): opts.echo is another player's recorded battle.
    // Side 1 then has no AI and no gold: at the start of every combat round its base becomes the base they had that round.
    st.echo = opts.echo || null;
    if (st.echo) st.sides[1].gold = 0;
    // opts.record: an object that collects the player's own actions and base each round, for saving this battle as an Echo
    st.rec = opts.record || null;
    if (st.rec) { st.rec.acts = []; st.rec.rounds = []; }
    if (!st.echo) aiBuild(st);
    return st;
  }
  // the player's actions in build phases, in order: [round, what, ...args]. Only actions that succeeded are kept.
  function logAct(st, si, a) { if (si === 0 && st.rec) st.rec.acts.push([st.round].concat(a)); }

  // ---------- Echoes: a side's base as plain data, and setting a base from that data ----------
  // one entry per building, in placement order (spawn order follows it): [building id, x, y, turned 0/1, level, harvest]
  function snapshot(side) {
    return {
      b: side.placed.map(b => [b.def.id, b.x, b.y, b.w !== (b.def.w) ? 1 : 0, b.level, b.harvest || 0]),
      mine: side.mine, towerLvl: side.towerLvl,
    };
  }
  function setBase(st, si, snap) {
    const side = st.sides[si], old = side.placed, next = [];
    side.cells = {};
    for (const [id, x, y, rot, level, harvest] of snap.b) {
      const def = DEF[id]; if (!def) continue;
      const [w, h] = foot(def, rot);
      // a building standing in the same spot keeps its battle stats (damage done, kills) from round to round
      let b = old.find(o => o.def === def && o.x === x && o.y === y && o.w === w && !next.includes(o));
      if (!b) b = { uid: side.nextUid++, def, x, y, w, h, level, placedRound: st.round, spent: 0, stood: 0, harvest: 0, dmgDone: 0, supDone: 0, kills: 0, upPhase: 0, gold: 0 };
      b.level = level; b.harvest = harvest || 0;
      next.push(b);
      for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) side.cells[(x + dx) + ',' + (y + dy)] = b.uid;
    }
    side.placed = next; recount(side);
    while (side.towerLvl < (snap.towerLvl || 0)) { const g = towerGain(side); side.towerLvl++; side.towerMaxHp += g.hp; side.towerDmgBonus += g.dmg; }
    side.mine = snap.mine || 0;
  }
  // the Echo's base for this round; past the end of its own battle its last base stays
  function echoBase(st) { const r = st.echo.rounds; return r.length ? r[Math.min(st.round, r.length) - 1] : { b: [], mine: 0, towerLvl: 0 }; }

  function setUnlocked(side, round) {
    side.unlocked = {};
    START_CELLS.forEach(c => { side.unlocked[c[0] + ',' + c[1]] = true; });
    const n = Math.min(UNLOCK_ORDER.length, (round - 1) * CFG.unlockPerRound);
    for (let i = 0; i < n; i++) side.unlocked[UNLOCK_ORDER[i][0] + ',' + UNLOCK_ORDER[i][1]] = true;
  }

  // ---------- base building ----------
  // owner's decision after the sixth playtest: a Turn button rotates a non-square building 90 degrees while placing
  const foot = (def, rot) => rot && def.w !== def.h ? [def.h, def.w] : [def.w, def.h];
  function canPlace(side, def, x, y, rot) {
    const [w, h] = foot(def, rot);
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) {
      const k = (x + dx) + ',' + (y + dy);
      if (x + dx >= CFG.gridW || y + dy >= CFG.gridH || side.cells[k]) return false;
      if (!side.unlocked[k]) return false;
    }
    return true;
  }
  // the price of placing a building at this spot (kept as its own call; Pathfinder's Chalk, which raised it on rubble, was replaced by Skyhook Charm)
  function placeCost(side, def) { return cost(side, def); }
  function recount(side) {
    const seen = {}; const counts = {};
    for (const b of side.placed) {
      if (seen[b.def.id]) continue; seen[b.def.id] = true;
      counts[b.def.faction] = (counts[b.def.faction] || 0) + 1;
      counts[b.def.element] = (counts[b.def.element] || 0) + 1;
    }
    if (side.tagBonus) for (const k in side.tagBonus) counts[k] = (counts[k] || 0) + side.tagBonus[k]; // tag relics
    side.counts = counts; side.levels = {};
    for (const k in counts) side.levels[k] = counts[k] >= 6 ? 6 : counts[k] >= 4 ? 4 : counts[k] >= 2 ? 2 : 0;
  }
  function place(st, si, defId, x, y, rot) {
    const side = st.sides[si], def = DEF[defId];
    if (st.phase !== 'build' || !def || !side.loadout.includes(def)) return false;
    if (!canPlace(side, def, x, y, rot)) return false;
    const price = placeCost(side, def, x, y, rot);
    if (side.gold < price) return false;
    const [w, h] = foot(def, rot);
    side.gold -= price;
    const b = { uid: side.nextUid++, def, x, y, w, h, level: 1, placedRound: st.round, spent: price, stood: 0, harvest: 0, dmgDone: 0, supDone: 0, kills: 0, upPhase: 0, gold: 0 };
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) side.cells[(x + dx) + ',' + (y + dy)] = b.uid;
    side.placed.push(b); recount(side);
    if ((side.levels.Dwarves || 0) >= 6) b.level = 2; // Masterwork
    if (side.startLevel > b.level) b.level = side.startLevel; // run layer: buildings arrive at this level
    if (side.peak && (def.base || def.id) === side.peak.id && side.peak.level > b.level) b.level = side.peak.level; // run layer: strongest spawner arrives higher
    logAct(st, si, ['place', defId, x, y, rot ? 1 : 0]);
    return b;
  }
  // each copy of a building already in the base makes the next one dearer
  function cost(side, def) { const n = side.placed.filter(b => b.def === def).length; return Math.round(def.cost * (1 + CFG.copyStep * n)); }
  function byUid(side, uid) { return side.placed.find(b => b.uid === uid); }
  function sellValue(st, b, side) { return b.placedRound === st.round ? b.spent : Math.floor(b.spent * CFG.sellLater); }
  function sell(st, si, uid) {
    const side = st.sides[si], b = byUid(side, uid);
    if (st.phase !== 'build' || !b) return false;
    side.gold += sellValue(st, b, side); side.upgradeSpentPhase = Math.max(0, side.upgradeSpentPhase - b.upPhase);
    for (const k in side.cells) if (side.cells[k] === uid) delete side.cells[k];
    side.placed = side.placed.filter(p => p !== b); recount(side);
    logAct(st, si, ['sell', uid]);
    return true;
  }
  function neighbors(side, b) {
    const set = {};
    const w = b.w || b.def.w, h = b.h || b.def.h;
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) {
      const cx = b.x + dx, cy = b.y + dy;
      [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(o => { const u = side.cells[(cx + o[0]) + ',' + (cy + o[1])]; if (u && u !== b.uid) set[u] = true; });
    }
    return Object.keys(set).map(u => byUid(side, +u)).filter(Boolean);
  }
  // buildings that touch b for aura effects: Lattice Compass adds the diagonal tiles when one of the two is an aura
  function auraTouch(side, b) {
    const ns = neighbors(side, b);
    if (!(side.rules && side.rules.lattice)) return ns;
    const set = {}; ns.forEach(n => { set[n.uid] = true; });
    const w = b.w || b.def.w, h = b.h || b.def.h;
    for (const [cx, cy] of [[b.x - 1, b.y - 1], [b.x + w, b.y - 1], [b.x - 1, b.y + h], [b.x + w, b.y + h]]) {
      const u = side.cells[cx + ',' + cy]; if (!u || u === b.uid || set[u]) continue;
      const n = byUid(side, u); if (n && (n.def.kind === 'aura' || b.def.kind === 'aura')) { set[u] = true; ns.push(n); }
    }
    return ns;
  }
  // partners: same element, different faction. Kinship Rune: touching buildings of the same faction count too (two different buildings)
  const partner = (a, b, side) => (a.def.element === b.def.element && a.def.faction !== b.def.faction) ||
    !!(side && side.rules && side.rules.kinship && a.def.faction === b.def.faction && (a.def.base || a.def.id) !== (b.def.base || b.def.id));
  // owner's decision after the fourth playtest: a spawner's milestone level (3, 6, 9...) gets no Master Craft
  // discount, no Rune Forge adjacency discount and no Rune Forge refund
  const nextIsMilestone = b => b.def.kind === 'spawner' && (b.level + 1) % CFG.milestoneEvery === 0;
  function upgradeCost(side, b) {
    let c = b.def.cost * (CFG.upBase + CFG.upStep * (b.level - 1));
    if (nextIsMilestone(b)) return Math.round(c);
    const lv = side.levels.Dwarves || 0;
    if (lv >= 4 || (lv >= 2 && b.def.faction === 'Dwarves')) c *= CFG.masterCraft;
    if (neighbors(side, b).some(n => (n.def.base || n.def.id) === 'd_fire' && partner(n, b, side))) c *= 0.75;
    return Math.round(c);
  }
  function upgrade(st, si, uid) {
    const side = st.sides[si], b = byUid(side, uid); if (st.phase !== 'build' || !b) return false;
    const c = upgradeCost(side, b); if (c == null || side.gold < c) return false;
    const refundable = !nextIsMilestone(b);
    side.gold -= c; b.spent += c; b.level++; if (refundable) { side.upgradeSpentPhase += c; b.upPhase += c; }
    logAct(st, si, ['upgrade', uid]); return true;
  }
  const mineCost = side => side.mine >= CFG.mineMax ? null : CFG.mineBaseCost + CFG.mineStepCost * side.mine;
  const towerCost = side => side.towerLvl >= CFG.towerMax ? null : CFG.towerUpCost + CFG.towerUpStep * side.towerLvl;
  function upgradeMine(st, si) { const s = st.sides[si], c = mineCost(s); if (st.phase !== 'build' || c == null || s.gold < c) return false; s.gold -= c; s.mine++; logAct(st, si, ['mine']); return true; }
  // co-op: any player buys the shared tower's next level with their own gold (owner's decision 2026-12-18)
  function upgradeTower(st, si) {
    const s = st.sides[si], T = st.sides[s.team], c = towerCost(T); if (st.phase !== 'build' || c == null || s.gold < c) return false;
    const g = towerGain(T); s.gold -= c; T.towerLvl++; T.towerMaxHp += g.hp; T.towerDmgBonus += g.dmg; logAct(st, si, ['tower']); return true; // raises maximum life only, no heal (owner's decision after the sixth playtest)
  }
  // each tower level gives less than the one before
  function towerGain(side) { let k = 1; for (let i = 0; i < side.towerLvl; i++) k *= CFG.towerUpDecay; // a multiply loop, not Math.pow, which can differ between browsers
    return { hp: Math.round(CFG.towerUpHp * k), dmg: Math.round(CFG.towerUpDmg * k * 10) / 10 }; }
  const baseIncome = round => CFG.baseIncome + CFG.incomeGrowth * (round - 1);
  const incomePreview = (side, round) => baseIncome(round || 1) + CFG.mineIncome * side.mine + (side.bonusIncome || 0);

  // ---------- spawning ----------
  // Evan's decision (2026-12-18): upgrading adds no units, only stats. Health and damage grow by upgradeStat a level, times the
  // worth of the old extra units spread over the levels, so a spawner of 1 unit gains as much as one of 2 did with its extra units.
  function levelMult(u, L) { return (1 + CFG.upgradeStat * (L - 1)) * (1 + CFG.levelUnitWorth * (L - 1) / u.n); }
  function effectiveSpec(side, b, levelOverride) {
    const u = b.def.unit; if (!u) return null;
    const L = levelOverride || b.level, lvl = levelMult(u, L);
    const s = { name: u.name, n: u.n, hp: u.hp * lvl, dmg: u.dmg * lvl, ivl: u.ivl, rng: u.rng, spd: u.spd, kind: u.kind, dt: u.dt, at: u.at, traits: Object.assign({}, u.traits), feed: null, sup: [] };
    const apply = (m, scale) => {
      if (!m) return;
      if (m.traits) Object.assign(s.traits, m.traits);
      if (m.hpMult) s.hp *= m.hpMult; if (m.dmgMult) s.dmg *= m.dmgMult * (scale || 1); if (m.spdMult) s.spd *= m.spdMult; if (m.addN) s.n += m.addN;
    };
    const real = neighbors(side, b), ns = auraTouch(side, b); let selfDone = false;
    for (const n of ns) {
      const side4 = real.includes(n); // diagonal links (Lattice Compass) carry aura effects only
      if (side4 && n.def.adj && n.def.adj.to === 'neighbor' && partner(n, b, side)) { apply(n.def.adj); if (n.def.adj.feed) s.feed = n.uid; }
      if (side4 && b.def.adj && b.def.adj.to === 'self' && partner(n, b, side) && !selfDone) { apply(b.def.adj); selfDone = true; }
      if (n.def.kind === 'aura') {
        const a = n.def.aura, boost = 1 + 0.1 * (n.level - 1);
        apply(a, 1); s.hp *= boost; s.sup.push([n.uid, supportMult(n.level) - 1]);
        if (partner(n, b, side)) apply(n.def.auraAdj);
      }
    }
    s.dmg *= 1 + supportTotal(s.sup);
    const lv = side.levels.Orcs || 0;
    if (lv >= 4 || (lv >= 2 && b.def.faction === 'Orcs')) s.n += 1;
    if (b.harvest) { const k = 1 + Math.min(1, 0.02 * b.harvest); s.hp *= k; s.dmg *= k; }
    if (side.rules && side.rules.skyhook && s.kind === 'melee') s.traits.reach = true; // Skyhook Charm: melee units can hit flyers
    if (side.rules && side.rules.pennant) s.dmg *= 1 + CFG.pennantStep * pennantKinds(side); // Mixed Ranks Pennant: more damage per kind of spawner placed
    return s;
  }
  // Mixed Ranks Pennant: how many kinds of spawner (melee, ranged, caster, siege, flying) this base has placed
  function pennantKinds(side) { const k = new Set(); for (const p of side.placed) if (p.def.kind === 'spawner' && p.def.unit) k.add(p.def.unit.kind); return k.size; }
  function has(side, tag, u) { const lv = side.levels[tag] || 0; return lv >= 4 || (lv >= 2 && (u.sf === tag || u.se === tag)); }

  function makeUnit(st, si, spec, pos, src, sf, se, summon, lat) {
    const side = st.sides[si];
    const u = {
      id: st.nextUnit++, side: side.team, owner: si, pos, lat: lat != null ? lat : (st.rng() * 2 - 1) * (st.laneHalf - 1), rad: spec.rad || (spec.kind === 'siege' ? 1.2 : spec.hp >= 200 ? 1.0 : 0.8), name: spec.name, kind: spec.kind, flying: spec.kind === 'flying',
      hp: spec.hp, maxHp: spec.hp, shield: 0, dmg: spec.dmg, ivl: spec.ivl, rng: spec.rng, spd: spec.spd, dt: spec.dt, at: spec.at,
      traits: spec.traits || {}, src: src || 0, feed: spec.feed || null, sup: spec.sup || null, sf, se, cd: st.rng() * 0.4, first: true, atk: 0, growth: 0,
      slowT: 0, chill: 0, frozenT: 0, stunT: 0, markT: 0, vulnT: 0, weakT: 0, burnT: 0, burnDps: 0, burnBy: null, invT: 0,
      divine: false, ambush: false, cloaked: !!(spec.traits && spec.traits.cloak), summon: !!summon, ramp: 0, dead: false, hit: 0,
    };
    if (has(side, 'Earth', u)) u.shield = u.maxHp * CFG.stoneskin;
    st.units.push(u);
    if (side.spawnTally) tally(side.spawnTally, u);
    const lg = side.spawnLog[u.name] || (side.spawnLog[u.name] = { n: 0, kind: u.kind, dt: u.dt, at: u.at }); lg.n++;
    return u;
  }
  function summon(st, si, key, pos, parent, lat) {
    if (st.units.length > SAFETY_MAX_UNITS) return null;
    return makeUnit(st, si, Object.assign({}, SUMMONS[key], { traits: Object.assign({}, SUMMONS[key].traits) }), pos, parent ? parent.src : 0, parent ? parent.sf : null, parent ? parent.se : null, true, lat);
  }
  function spawnBuilding(st, si, b) {
    const side = st.sides[si], spec = effectiveSpec(side, b); if (!spec) return;
    if (lonely(st, side, b) && b.loneRound !== st.round) { spec.n += CFG.loneN; b.loneRound = st.round; } // Lone Banner, once a round even when War Drums or a Moonwell fires it again
    if (side.rules && side.rules.swarm && b.def.kind === 'spawner') { spec.n += CFG.swarmN; spec.hp *= CFG.swarmHp; } // boss rule Swarm Lord
    for (let i = 0; i < spec.n; i++) makeUnit(st, si, spec, side.team === 0 ? 2 + st.rng() * 4 : CFG.laneLen - 2 - st.rng() * 4, b.uid, b.def.faction, b.def.element, false);
  }
  // boss rule Last Stand: once a side's tower is below CFG.lastStandAt of its life, its units hit CFG.lastStandDmg times as hard
  const lastStand = (st, as) => { const t = st.sides[as.team]; return as.rules && as.rules.laststand && t.towerHp < t.towerMaxHp * CFG.lastStandAt ? CFG.lastStandDmg : 1; };
  // Lone Banner: a spawner with no copies in the base spawns CFG.loneN extra units, every CFG.loneEvery rounds
  const lonely = (st, side, b) => !!(side.rules && side.rules.lone && b.def.kind === 'spawner' && st.round % CFG.loneEvery === 0 && side.placed.filter(p => p.def === b.def).length === 1);
  // spawners that a retrigger aura (Moonwell) fires a second time
  function retriggered(side) {
    const out = [];
    for (const a of side.placed) {
      if (!a.def.aura || !a.def.aura.retrigger) continue;
      const sp = auraTouch(side, a).filter(n => n.def.kind === 'spawner'); if (!sp.length) continue;
      const best = sp.slice().sort((p, q) => q.def.cost * q.level - p.def.cost * p.level)[0];
      out.push(best); sp.forEach(n => { if (n !== best && partner(a, n, side)) out.push(n); });
    }
    return out;
  }
  function triggerSide(st, si) {
    const side = st.sides[si];
    for (const b of side.placed) if (b.def.kind === 'spawner') spawnBuilding(st, si, b);
    for (const b of retriggered(side)) spawnBuilding(st, si, b);
  }
  const supportMult = L => 1 + CFG.supportDmg + CFG.supportStep * (L - 1);
  // support bonuses on one spawner add together, up to the cap
  const supportTotal = sup => Math.min(CFG.supportCap, (sup || []).reduce((a, x) => a + x[1], 0));
  // overtime pushes the armies (owner's decision after the eighth playtest, "Push the armies"): from overtimeFrom, every unit on both sides
  // deals overtimePush more damage per overtime round, to units and to the tower. The towers no longer lose life by themselves.
  const overtimePush = round => round < CFG.overtimeFrom ? 0 : CFG.overtimePush * (round - CFG.overtimeFrom + 1);
  function startRound(st) {
    if (st.phase !== 'build') return false;
    if (st.rec) st.rec.rounds.push(snapshot(st.sides[0]));
    if (st.echo) setBase(st, 1, echoBase(st));
    st.phase = 'combat'; st.t = 0;
    for (const side of st.sides) {
      const si = side.idx, tm = side.team;
      side.towerDmgRound = 0; side.deathsRound = 0; side.deathsPay = 0; side.spawnTally = newTally(); side.soldThisPhase = false; side.spawnLog = {}; side.placed.forEach(b => { b.upPhase = 0; });
      for (const u of st.units) if (u.owner === si) { u.ramp = 0; if ((side.levels.Earth || 0) >= 6) u.shield = Math.max(u.shield, u.maxHp * CFG.stoneskin); }
      triggerSide(st, si);
      if ((side.levels.Orcs || 0) >= 6 && st.round % CFG.warDrumsEvery === 0) triggerSide(st, si);
      if ((side.levels.Demons || 0) >= 6 && st.round % CFG.hellgateEvery === 0) {
        let front = tm === 0 ? 2 : CFG.laneLen - 2;
        for (const u of st.units) if (u.side === tm && !u.dead) front = tm === 0 ? Math.max(front, u.pos) : Math.min(front, u.pos);
        const g = summon(st, si, 'greaterDemon', front, null); if (g) { g.sf = 'Demons'; }
      }
    }
    return true;
  }

  // ---------- combat ----------
  const canHitAir = u => u.kind === 'ranged' || u.kind === 'caster' || u.kind === 'flying' || !!u.traits.reach;
  const enemyTowerPos = si => si === 0 ? CFG.laneLen : 0;
  // Math.sqrt is exact in every browser; Math.hypot is not, so distances use sqrt to keep battles the same everywhere
  const hyp = (x, y) => Math.sqrt(x * x + y * y);
  const dist = (a, b) => hyp(a.pos - b.pos, a.lat - b.lat);
  // the n nearest living units of side si within r of c, skipping one unit (splash cap)
  function nearestN(st, si, c, r, n, skip) {
    const out = [];
    for (const e of st.units) { if (e.side !== si || e.dead || e === skip) continue; const d = hyp(e.pos - c.pos, e.lat - c.lat); if (d <= r) out.push([d, e]); }
    return out.sort((a, b) => a[0] - b[0]).slice(0, Math.max(0, n)).map(x => x[1]);
  }
  function near(st, si, c, r, fn) { for (const e of st.units) if (e.side === si && !e.dead && hyp(e.pos - c.pos, e.lat - c.lat) <= r) fn(e); }

  // credit damage to the unit's building, and the support part of it to each aura that boosted the unit
  function credit(as, u, d) {
    const b = u.src && byUid(as, u.src); if (b) b.dmgDone += d;
    if (!u.sup || !u.sup.length) return;
    const raw = u.sup.reduce((a, x) => a + x[1], 0), B = supportTotal(u.sup); if (!(raw > 0)) return;
    for (const [id, x] of u.sup) { const a = byUid(as, id); if (a) a.supDone += d * (B / (1 + B)) * (x / raw); }
  }
  function dealDamage(st, att, tgt, amount, dtype, fl) {
    fl = fl || {};
    if (tgt.dead || tgt.invT > 0 || amount <= 0) return 0;
    const ts = st.sides[tgt.owner];
    if (fl.direct && has(ts, 'Shadow', tgt) && st.rng() < CFG.evasion) { if ((ts.levels.Shadow || 0) >= 6) tgt.ambush = true; tgt.hit = -0.25; return 0; }
    let m = dtype ? TYPE_TABLE[dtype][tgt.at] : 1;
    if (tgt.vulnT > 0) m *= 1.25;
    if (tgt.frozenT > 0) m *= 2;
    if (has(ts, 'Humans', tgt)) m *= CFG.discipline;
    if (tgt.traits.ward) m *= tgt.traits.ward;
    if (att) {
      if (att.weakT > 0) m *= 0.75;
      if (terrorOn(st, att)) m *= CFG.terror;
    }
    let dmg = amount * m; const total = dmg;
    if (tgt.shield > 0) { const a = Math.min(tgt.shield, dmg); tgt.shield -= a; dmg -= a; }
    tgt.hp -= dmg; tgt.hit = 0.15;
    const key = dtype || 'Other';
    ts.taken[key] += total;
    if (att) { const as = st.sides[att.owner]; as.dealt[key] += total; credit(as, att, total); }
    if (tgt.hp <= 0) {
      if (has(ts, 'Light', tgt) && !tgt.divine) {
        tgt.divine = true; tgt.hp = 1; tgt.invT = CFG.divineTime; st.fx.push({ k: 'burst', pos: tgt.pos, lat: tgt.lat, t: 0.4, c: '#F2E3A0' });
        if ((ts.levels.Light || 0) >= 6 && st.depth < 5) {
          st.depth++;
          near(st, tgt.side, tgt, 6, a => { a.hp = Math.min(a.maxHp, a.hp + CFG.radiant); });
          near(st, 1 - tgt.side, tgt, 6, e => dealDamage(st, tgt, e, CFG.radiant, 'Magic', {}));
          st.depth--;
        }
      } else kill(st, tgt, att, fl);
    }
    return total;
  }
  function terrorOn(st, att) {
    for (const e of st.units) {
      if (e.side === att.side || e.dead) continue;
      const lv = st.sides[e.owner].levels.Demons || 0; if (lv < 2) continue;
      if (dist(e, att) <= CFG.terrorRange && (lv >= 4 || e.sf === 'Demons')) return true;
    }
    return false;
  }
  function kill(st, tgt, att, fl) {
    if (tgt.dead) return; tgt.dead = true;
    const ts = st.sides[tgt.owner]; ts.deathsRound++;
    const sb = tgt.src && byUid(ts, tgt.src); let pay = 1;
    if (sb) for (const m of ts.placed) if (m.def.econ === 'deaths' && neighbors(ts, m).includes(sb) && partner(m, sb, ts)) pay = 2;
    ts.deathsPay += pay;
    for (const s of st.sides) if ((s.levels.Undead || 0) >= 6) { s.colossus++; if (s.colossus >= CFG.colossusDeaths) { s.colossus -= CFG.colossusDeaths; const c = summon(st, s.idx, 'colossus', s.team === 0 ? 3 : CFG.laneLen - 3, null); if (c) c.sf = 'Undead'; } }
    if (att && !att.dead) {
      const as = st.sides[att.owner]; att.kills = (att.kills || 0) + 1;
      const b = att.src && byUid(as, att.src); if (b) b.kills++;
      if (att.traits.growOnKill) att.growth = Math.min(1.5, att.growth + 0.15);
      if (att.traits.harvest && b) b.harvest++;
      if (att.feed) { const fb = byUid(as, att.feed); if (fb) fb.harvest++; }
      if (att.traits.summonOnKill) summon(st, att.owner, 'skeleton', tgt.pos, att, tgt.lat);
      if (fl && fl.wildfire && (as.levels.Fire || 0) >= 6 && st.depth < 6) {
        st.depth++; st.fx.push({ k: 'burst', pos: tgt.pos, lat: tgt.lat, t: 0.35, c: '#F28A3C' });
        nearestN(st, tgt.side, tgt, 3, CFG.splashCap, tgt).forEach(e => dealDamage(st, att, e, 25, 'Magic', { wildfire: true })); st.depth--;
      }
    }
    if (tgt.traits.deathBurst && st.depth < 6) {
      st.depth++; st.fx.push({ k: 'burst', pos: tgt.pos, lat: tgt.lat, t: 0.35, c: '#F28A3C' });
      nearestN(st, 1 - tgt.side, tgt, tgt.traits.deathBurst.r, CFG.splashCap, null).forEach(e => dealDamage(st, tgt, e, tgt.traits.deathBurst.dmg, 'Magic', {})); st.depth--; // owner: Cinderburst follows the splash cap
    }
    if (!tgt.summon) {
      if (tgt.traits.summonOnDeath) summon(st, tgt.owner, tgt.traits.summonOnDeath, tgt.pos, tgt, tgt.lat);
      else if (has(ts, 'Undead', tgt) && st.rng() < CFG.reanimChance) summon(st, tgt.owner, 'skeleton', tgt.pos, tgt, tgt.lat);
    }
  }
  function applyChill(st, att, tgt) {
    tgt.slowT = CFG.chillTime;
    if ((st.sides[att.owner].levels.Frost || 0) >= 6) { tgt.chill++; if (tgt.chill >= CFG.shatterStacks) { tgt.chill = 0; tgt.frozenT = CFG.shatterTime; } }
  }
  function hitUnit(st, u, tgt) {
    const as = st.sides[u.owner];
    let m = 1 + u.growth;
    if (u.first && u.traits.firstMult) m *= u.traits.firstMult;
    if (u.ambush) { m *= 2; u.ambush = false; }
    if (u.traits.execute && tgt.hp < tgt.maxHp * 0.3) m *= 2;
    if (u.traits.antiAir && tgt.flying) m *= 1.75;
    if (u.traits.ramp) m *= 1 + 0.1 * u.ramp;
    m *= 1 + overtimePush(st.round);
    m *= lastStand(st, as);
    const melee = u.rng <= 4;
    if (melee && tgt.markT > 0) m *= 1.3;
    const base = u.dmg * m;
    const tpos = tgt.pos, tside = tgt.side, tp = { pos: tgt.pos, lat: tgt.lat };
    const done = dealDamage(st, u, tgt, base, u.dt, { direct: true });
    if (done <= 0) return;
    if (u.traits.mark) tgt.markT = 3;
    if (u.traits.shred) tgt.vulnT = 3;
    if (u.traits.weaken) tgt.weakT = 3;
    if (u.traits.slow || has(as, 'Frost', u)) applyChill(st, u, tgt);
    if (u.traits.burn) { tgt.burnT = 3; tgt.burnDps = u.dmg * 0.15; tgt.burnBy = u; }
    if (u.first && u.traits.stunFirst) tgt.stunT = 1.5;
    if (u.traits.lifesteal) u.hp = Math.min(u.maxHp, u.hp + done * u.traits.lifesteal);
    if (melee && tgt.traits.thorns && !u.dead) dealDamage(st, tgt, u, done * 0.25, null, {});
    const others = () => st.units.filter(e => e.side === tside && !e.dead && e !== tgt).sort((a, b) => dist(a, tp) - dist(b, tp));
    if (u.traits.splash) nearestN(st, tside, tp, u.traits.splash.r, CFG.splashCap - 1, tgt).forEach(e => dealDamage(st, u, e, base * u.traits.splash.pct, u.dt, {}));
    if (has(as, 'Fire', u)) nearestN(st, tside, tp, CFG.wildfireR, CFG.splashCap - 1, tgt).forEach(e => dealDamage(st, u, e, base * CFG.wildfirePct, u.dt, { wildfire: true }));
    if (u.traits.chain1) { const o = others()[0]; if (o && dist(o, tp) <= 10) { dealDamage(st, u, o, base * 0.4, u.dt, {}); st.fx.push({ k: 'zap', a: tp, b: { pos: o.pos, lat: o.lat }, t: 0.2 }); } }
    if (has(as, 'Storm', u) && st.rng() < CFG.chainChance) others().slice(0, 2).forEach(o => { if (dist(o, tp) <= 10) { dealDamage(st, u, o, base * CFG.chainPct, u.dt, {}); st.fx.push({ k: 'zap', a: tp, b: { pos: o.pos, lat: o.lat }, t: 0.2 }); } });
    if (u.traits.pierce) {
      const dir = u.side === 0 ? 1 : -1; let best = null;
      for (const e of st.units) if (e.side === tside && !e.dead && e !== tgt && (e.pos - tpos) * dir >= 0 && dist(e, tp) <= 6 && (!best || dist(e, tp) < dist(best, tp))) best = e;
      if (best) dealDamage(st, u, best, base * 0.6, u.dt, {});
    }
  }
  function attack(st, u, tgt) {
    const as = st.sides[u.owner];
    const hits = ((as.levels.Elves || 0) >= 6 && (u.atk + 1) % 3 === 0) ? 2 : 1;
    const tpos = tgt === 'tower' ? enemyTowerPos(u.side) : tgt.pos, tlat = tgt === 'tower' ? u.lat * 0.4 : tgt.lat;
    for (let i = 0; i < hits; i++) {
      if (tgt === 'tower') {
        const es = st.sides[1 - u.side];
        let d = u.dmg * (1 + u.growth) * (u.dt === 'Siege' ? CFG.structSiege : CFG.structOther) * (u.traits.towerBonus || 1);
        if (u.first && u.traits.firstMult) d *= u.traits.firstMult;
        if (u.traits.ramp) d *= 1 + 0.1 * u.ramp;
        if (u.weakT > 0) d *= 0.75;
        d *= 1 + overtimePush(st.round);
        d *= lastStand(st, as);
        es.towerHp -= d; as.towerDmgRound += d; as.towerDmgTotal += d; as.dealt[u.dt] += d; es.taken[u.dt] += d; // tower hits count as damage taken too
        credit(as, u, d);
      } else if (!tgt.dead) hitUnit(st, u, tgt);
    }
    if (u.rng > 4) st.fx.push({ k: 'shot', a: { pos: u.pos, lat: u.lat }, b: { pos: tpos, lat: tlat }, s: u.side, t: 0.12, fly: u.flying });
    if (u.traits.heal) {
      let low = null; for (const a of st.units) if (a.side === u.side && !a.dead && a !== u && dist(a, u) <= 12 && a.hp < a.maxHp && (!low || a.hp / a.maxHp < low.hp / low.maxHp)) low = a;
      if (low) low.hp = Math.min(low.maxHp, low.hp + u.dmg * 0.8);
    }
    if (u.traits.launch && u.atk % 2 === 1) summon(st, u.owner, 'gobling', tpos + (u.side === 0 ? -1 : 1), u, tlat);
    u.first = false; u.cloaked = false; u.atk++; u.ramp++;
  }

  function pickTarget(st, u, met) {
    if (u.traits.towerDive) return null;
    const air = canHitAir(u), ext = u.traits.backline && u.flying && met ? 10 : 0, acq = Math.max(u.rng + ext, 9);
    let best = null, bd = 1e9, guard = null, gd = 1e9, back = null, kd = 1e9, seek = null, sd = 1e9;
    for (const e of st.units) {
      if (e.side === u.side || e.dead || e.cloaked || (e.flying && !air)) continue;
      if (Math.abs(e.pos - u.pos) > acq) continue;
      const d = dist(e, u);
      if (d > acq) continue;
      if (d < sd) { sd = d; seek = e; }
      if (d <= u.rng) { if (d < bd) { bd = d; best = e; } if (e.traits.guard && d < gd) { gd = d; guard = e; } }
      if (u.traits.backline && e.kind !== 'melee' && e.kind !== 'flying' && d <= u.rng + ext && d < kd) { kd = d; back = e; }
    }
    return guard || back || best || seek;
  }

  function tick(st, dt) {
    if (st.phase !== 'combat') return;
    st.t += dt; st.time += dt;
    const L = CFG.laneLen;
    // front ground unit of each side, for flyers that wait for the army (owner's decisions after the fourth playtest)
    const front = [null, null];
    for (const u of st.units) { if (u.dead || u.flying) continue; if (u.side === 0) { if (front[0] == null || u.pos > front[0]) front[0] = u.pos; } else if (front[1] == null || u.pos < front[1]) front[1] = u.pos; }
    const met = front[0] != null && front[1] != null && front[1] - front[0] <= CFG.meetGap;
    const atTower = [front[0] != null && L - front[0] <= CFG.towerRng, front[1] != null && front[1] <= CFG.towerRng];
    for (const u of st.units) {
      if (u.dead) continue;
      const side = st.sides[u.owner];
      if (u.hit > 0) u.hit -= dt; else if (u.hit < 0) u.hit = Math.min(0, u.hit + dt);
      if (u.markT > 0) u.markT -= dt; if (u.vulnT > 0) u.vulnT -= dt; if (u.weakT > 0) u.weakT -= dt; if (u.invT > 0) u.invT -= dt;
      if (u.slowT > 0) u.slowT -= dt;
      if (u.burnT > 0) { u.burnT -= dt; dealDamage(st, u.burnBy && !u.burnBy.dead ? u.burnBy : null, u, u.burnDps * dt, null, {}); if (u.dead) continue; }
      if (u.traits.regen && u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt);
      if (u.frozenT > 0) { u.frozenT -= dt; continue; }
      if (u.stunT > 0) { u.stunT -= dt; continue; }
      let f = (u.slowT > 0 ? CFG.chillSlow : 1) * (has(side, 'Elves', u) ? CFG.swiftness : 1);
      u.cd -= dt * f;
      const dir = u.side === 0 ? 1 : -1, tp = enemyTowerPos(u.side);
      u.tt = (u.tt || 0) - dt;
      let tgt = u.tg;
      if (!tgt || tgt.dead || tgt.cloaked || u.tt <= 0) { tgt = pickTarget(st, u, met); u.tg = tgt; u.tt = 0.15; }
      // Frostwings hold until the front lines meet; Gargoyles hold until your front line is in the enemy tower's range.
      // Owner's rule: with no ground unit on their side there is no front line to wait behind, so they fly ahead.
      const hold = u.flying && front[u.side] != null && ((u.traits.backline && !met) || (u.traits.towerDive && !atTower[u.side]));
      const holdAt = front[u.side] != null ? front[u.side] : (u.side === 0 ? 6 : L - 6);
      if (tgt) {
        const d = dist(tgt, u);
        if (d <= u.rng) { if (u.cd <= 0) { attack(st, u, tgt); u.cd = u.ivl; } }
        else { const k = u.spd * f * dt / d; u.pos += (tgt.pos - u.pos) * k; u.lat += (tgt.lat - u.lat) * k; }
      } else if (Math.abs(tp - u.pos) <= u.rng) {
        if (u.cd <= 0) { attack(st, u, 'tower'); u.cd = u.ivl; }
      } else u.pos += dir * u.spd * f * dt;
      if (u.pos < 0) u.pos = 0; if (u.pos > L) u.pos = L;
      if (hold) { if (u.side === 0 && u.pos > holdAt) u.pos = holdAt; else if (u.side === 1 && u.pos < holdAt) u.pos = holdAt; }
    }
    // units take up space: bodies on the same layer (ground or air) push each other apart
    const W = st.laneHalf, arr = st.units.filter(u => !u.dead).sort((a, b) => a.pos - b.pos);
    for (let i = 0; i < arr.length; i++) {
      const a = arr[i];
      for (let j = i + 1; j < arr.length; j++) {
        const b = arr[j]; if (b.pos - a.pos > 3.4) break;
        if (a.flying !== b.flying) continue;
        const need = a.rad + b.rad; let dx = b.pos - a.pos, dy = b.lat - a.lat; const d2 = dx * dx + dy * dy;
        if (d2 >= need * need) continue;
        let d = Math.sqrt(d2);
        if (d < 1e-4) { dy = (a.id < b.id ? 1 : -1) * 0.01; dx = 0.005; d = hyp(dx, dy); }
        const push = (need - d) / 2, ux = dx / d, uy = dy / d;
        a.pos -= ux * push; a.lat -= uy * push; b.pos += ux * push; b.lat += uy * push;
      }
    }
    for (const u of arr) { if (u.lat > W) u.lat = W; else if (u.lat < -W) u.lat = -W; if (u.pos < 0) u.pos = 0; else if (u.pos > L) u.pos = L; }
    // towers
    for (const side of st.sides) {
      side.towerCd -= dt;
      if (side.idx < 2 && side.towerCd <= 0) { // only the two leads hold a tower
        const tp = side.idx === 0 ? 0 : L; let best = null, bd = 1e9;
        for (const e of st.units) { if (e.side === side.idx || e.dead || e.cloaked) continue; const d = Math.abs(e.pos - tp); if (d <= CFG.towerRng && d < bd) { bd = d; best = e; } }
        if (best) { side.towerCd = CFG.towerIvl; st.fx.push({ k: 'tshot', s: side.idx, b: { pos: best.pos, lat: best.lat }, t: 0.15, fly: best.flying }); side.dealt.Other += dealDamage(st, null, best, CFG.towerDmg + side.towerDmgBonus, null, {}); } // the tower's shots count in Damage dealt (Other)
      }
      if ((side.levels.Storm || 0) >= 6) {
        side.thunderT += dt;
        if (side.thunderT >= CFG.thunderEvery) {
          side.thunderT = 0; let top = null;
          for (const e of st.units) if (e.side !== side.team && !e.dead && (!top || e.hp > top.hp)) top = e;
          if (top) { st.fx.push({ k: 'bolt', pos: top.pos, lat: top.lat, t: 0.3 }); side.dealt.Magic += dealDamage(st, null, top, CFG.thunderDmg, 'Magic', {}); side.thunderDmg = (side.thunderDmg || 0) + CFG.thunderDmg; }
        }
      }
    }
    for (let i = st.fx.length - 1; i >= 0; i--) { st.fx[i].t -= dt; if (st.fx[i].t <= 0) st.fx.splice(i, 1); }
    if (st.units.some(u => u.dead)) st.units = st.units.filter(u => !u.dead);
    const p = st.sides[0], e = st.sides[1];
    if (p.towerHp <= 0 || e.towerHp <= 0) {
      st.phase = 'over'; st.winner = e.towerHp <= 0 && p.towerHp > 0 ? 0 : (p.towerHp <= 0 && e.towerHp > 0 ? 1 : (p.towerHp >= e.towerHp ? 0 : 1));
      p.towerHp = Math.max(0, p.towerHp); e.towerHp = Math.max(0, e.towerHp);
      return;
    }
    if (st.t >= CFG.roundTime) endRound(st);
  }

  // ---------- round end, income ----------
  function newTally() { return { dmg: zeroTypes(), armor: { Unarmored: 0, Light: 0, Medium: 0, Heavy: 0 }, fly: 0, n: 0 }; }
  function tally(t, u) { const w = u.maxHp * (u.dmg / u.ivl); t.dmg[u.dt] += w; t.armor[u.at] += w; if (u.flying) t.fly += w; t.n += w; }
  function armyValue(st, si) { let v = 0; for (const u of st.units) if (u.side === si && !u.dead) v += (u.hp + u.shield) / 10 + 3 * (u.dmg / u.ivl); return v; }

  function endRound(st) {
    for (const side of st.sides) {
      const si = side.idx, lines = [['Base income', baseIncome(st.round)]];
      if (side.mine) lines.push(['Gold mine', CFG.mineIncome * side.mine]);
      if (side.bonusIncome) lines.push(['Bonus income', side.bonusIncome]);
      for (const b of side.placed) {
        if (b.def.kind !== 'economy') continue;
        const ns = neighbors(side, b), k = 1 + 0.5 * (b.level - 1); let g = 0;
        if (b.def.econ === 'factions') { const f = {}; side.placed.forEach(p => { f[p.def.faction] = 1; }); g = 5 * (Object.keys(f).length + ns.filter(n => partner(b, n, side)).length); }
        else if (b.def.econ === 'survivors') { let c = 0; const dbl = ns.filter(n => partner(b, n, side)).map(n => n.uid); for (const u of st.units) if (u.owner === si && !u.dead) c += dbl.includes(u.src) ? 2 : 1; g = Math.min(60, c); }
        else if (b.def.econ === 'upgrades') g = 0.4 * side.upgradeSpentPhase;
        else if (b.def.econ === 'stood') { g = 6 + 4 * b.stood + 4 * ns.filter(n => partner(b, n, side)).length; b.stood++; }
        else if (b.def.econ === 'elements') { const el = {}; side.placed.forEach(p => { el[p.def.element] = 1; }); g = 5 * (Object.keys(el).length + ns.filter(n => partner(b, n, side)).length); }
        else if (b.def.econ === 'deaths') g = Math.min(50, 2 * side.deathsPay);
        g = Math.round(g * k * (b.def.payMult || 1)); b.gold += g; lines.push([b.def.name, g]);
      }
      side.lastIncome = lines; side.gold += lines.reduce((a, l) => a + l[1], 0); side.upgradeSpentPhase = 0;
      if ((side.levels.Humans || 0) >= 6) for (const u of st.units) if (u.owner === si && !u.dead) { u.maxHp *= 1 + CFG.veteran; u.hp *= 1 + CFG.veteran; u.dmg *= 1 + CFG.veteran; }
    }
    // what the AI is allowed to know about the player's army: everything seen on the lane this round
    const t = st.sides[0].spawnTally || newTally();
    for (const s of st.sides) if (s.idx > 0 && s.team === 0 && s.spawnTally) { const x = s.spawnTally; ['dmg', 'armor'].forEach(k => { for (const j in x[k]) t[k][j] += x[k][j]; }); t.fly += x.fly; t.n += x.n; } // co-op: the whole player team
    for (const u of st.units) if (u.side === 0 && !u.dead) tally(t, u);
    st.history[st.round] = t;
    st.round++; st.phase = 'build'; st.fx.length = 0;
    for (const s of st.sides) setUnlocked(s, st.round);
    if (st.echo) st.sides[1].gold = 0; else aiBuild(st);
  }

  // ---------- enemy AI (rules from the design doc) ----------
  function aiScore(st, def, info, ei) {
    const side = st.sides[ei || 1]; let s = 0;
    const already = side.placed.some(b => b.def === def);
    if (def.kind === 'spawner') {
      s = 3;
      if (info && info.n > 0) {
        let off = 0, de = 0;
        ATYPES.forEach(a => { off += (info.armor[a] / info.n) * TYPE_TABLE[def.unit.dt][a]; });
        DTYPES.forEach(d => { de += (info.dmg[d] / info.n) / TYPE_TABLE[d][def.unit.at]; });
        s += 10 * (off + de - 2);
        const fly = info.fly / info.n, air = def.unit.kind === 'ranged' || def.unit.kind === 'caster' || def.unit.kind === 'flying' || def.unit.traits.reach;
        if (fly > 0.25) s += air ? 4 : -4;
      }
    } else if (def.kind === 'economy') s = already ? -5 : (st.round <= 5 ? 5 : 1);
    else s = already ? -5 : 2 + 1.5 * side.placed.filter(b => b.def.kind === 'spawner').length;
    if (!already) {
      [def.faction, def.element].forEach(tag => { const c = (side.counts[tag] || 0) + 1; s += (c === 2 || c === 4 || c === 6) ? 4 : 1; });
    }
    if (side.placed.some(b => b.def.element === def.element && b.def.faction !== def.faction)) s += 2;
    return s;
  }
  function aiSpot(st, def, ei) {
    const side = st.sides[ei || 1]; let best = null, bs = -1e9;
    const cx = (CFG.gridW - 1) / 2, cy = (CFG.gridH - 1) / 2;
    for (let y = 0; y < CFG.gridH; y++) for (let x = 0; x < CFG.gridW; x++) {
      if (!canPlace(side, def, x, y)) continue;
      const fake = { uid: -1, def, x, y }; let v = 0;
      for (const n of neighbors(side, fake)) {
        if (partner(n, fake, side)) v += 2;
        if (def.kind === 'aura' && n.def.kind === 'spawner') v += 1.5;
        if (def.kind === 'spawner' && n.def.kind === 'aura') v += 1.5;
      }
      v -= 0.05 * (Math.abs(x + (def.w - 1) / 2 - cx) + Math.abs(y + (def.h - 1) / 2 - cy));
      if (v > bs) { bs = v; best = [x, y]; }
    }
    return best;
  }
  function aiBuild(st) { for (const s of st.sides) if (s.team === 1) aiBuildOne(st, s.idx); }
  function aiBuildOne(st, ei) {
    const side = st.sides[ei], pool = side.loadout, r = st.rng, foe = side.foe || st.enemy;
    const info = st.history[st.round - 1 - st.ai.delay] || null;
    const tryPlace = id => { const def = DEF[id]; if (side.gold < cost(side, def)) return false; const sp = aiSpot(st, def, ei); return sp ? !!place(st, ei, id, sp[0], sp[1]) : false; };
    // themed opening
    for (const id of foe.opening) if (!side.placed.some(b => (b.def.base || b.def.id) === id) && st.round <= 3) tryPlace(id);
    if (st.round === 1) return;
    // spending rule: safe (army at least as strong) => grow the mine first; losing => buildings
    const mine = armyValue(st, 1), theirs = armyValue(st, 0), ratio = theirs > 0 ? mine / theirs : (mine > 0 ? 2 : 1);
    const mc = mineCost(side);
    let saving = false;
    if (ratio >= 1 && mc != null && side.mine < st.round) {
      if (side.gold >= mc) upgradeMine(st, ei);
      else if (ratio >= 1.15 && side.gold + incomePreview(side, st.round) >= mc) saving = true; // comfortably ahead: hold gold for the mine
    }
    // owner's decision after the sixth playtest: the enemy never buys tower upgrades
    // re-counter: sell one badly countered building if a much better one is in the pool
    if (info && side.placed.length >= 4) {
      const sp = side.placed.filter(b => b.def.kind === 'spawner' && b.placedRound <= st.round - 2);
      const worst = sp.map(b => [aiScore(st, b.def, info, ei), b]).sort((a, b) => a[0] - b[0])[0];
      const bestPool = pool.filter(d => d.kind === 'spawner').map(d => aiScore(st, d, info, ei)).sort((a, b) => b - a)[0];
      if (worst && worst[0] < -1 && bestPool > worst[0] + 8) sell(st, ei, worst[1].uid);
    }
    if (saving) return;
    // owner's decision after the fifth playtest: the enemy upgrades smartly. Each step it takes an affordable
    // milestone level first; otherwise it compares a new building with a spawner upgrade by value per gold.
    // A spawner's strength is units per spawn times the level's stat multiplier; a new copy counts as one level-1 copy.
    const strength = (b, L) => b.def.unit.n * levelMult(b.def.unit, L);
    const upGain = b => (strength(b, b.level + 1) - strength(b, b.level)) / strength(b, 1);
    for (let guard = 0; guard < 18; guard++) {
      const ups = side.placed.filter(b => b.def.kind === 'spawner').map(b => [upgradeCost(side, b), aiScore(st, b.def, info, ei), b])
        .filter(x => x[0] != null && x[0] <= side.gold && x[1] > 0);
      const miles = ups.filter(x => nextIsMilestone(x[2])).sort((a, b) => b[1] - a[1]);
      if (miles.length) { upgrade(st, ei, miles[0][2].uid); continue; }
      const opts = pool.filter(d => cost(side, d) <= side.gold && aiSpot(st, d, ei)).map(d => [aiScore(st, d, info, ei), d]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]);
      let pick = opts[0];
      if (pick && opts.length > 1 && r() < st.ai.mistake) pick = opts[Math.min(opts.length - 1, 1 + Math.floor(r() * 2))];
      const bestUp = ups.map(x => [x[1] * upGain(x[2]) / x[0], x[2]]).sort((a, b) => b[0] - a[0])[0];
      const newVal = pick ? pick[0] / cost(side, pick[1]) : -1;
      if (bestUp && bestUp[0] > newVal) { upgrade(st, ei, bestUp[1].uid); continue; }
      if (!pick || !tryPlace(pick[1].id)) break;
    }
    // then upgrades with what is left
    for (let guard = 0; guard < 6; guard++) {
      const ups = side.placed.map(b => [upgradeCost(side, b), aiScore(st, b.def, info, ei), b]).filter(x => x[0] != null && x[0] <= side.gold).sort((a, b) => b[1] - a[1]);
      if (!ups.length) break; upgrade(st, ei, ups[0][2].uid);
    }
  }

  // a fingerprint of a battle's state, for checking that two runs of the same battle came out the same
  function fingerprint(st) {
    let h = 0x811c9dc5;
    const add = v => { const s = String(v); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } h ^= 124; h = Math.imul(h, 16777619); };
    add(st.round); add(st.phase); add(st.winner);
    for (const s of st.sides) { add(s.towerHp); add(s.towerMaxHp); add(s.gold); add(s.placed.length); }
    for (const u of st.units) { add(u.id); add(u.pos); add(u.lat); add(u.hp); add(u.shield); }
    return (h >>> 0).toString(16);
  }

  const Game = { CFG, placeCost, auraTouch, snapshot, setBase, fingerprint, foot, supportMult, supportTotal, overtimePush, DEF, rollEnemy, newBattle, canPlace, place, sell, sellValue, upgrade, upgradeCost, upgradeMine, upgradeTower, mineCost, towerCost,
    incomePreview, pennantKinds, towerGain, startRound, tick, effectiveSpec, levelMult, neighbors, partner, byUid, armyValue, endRound, cost, retriggered };
  if (typeof module !== 'undefined' && module.exports) module.exports = Game; else root.Game = Game;
})(typeof window !== 'undefined' ? window : globalThis);
