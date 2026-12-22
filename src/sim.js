// Tug of War battle demo: rules and enemy AI. No DOM in this file.
(function (root) {
  const D = (typeof module !== 'undefined' && module.exports) ? require('./data.js') : root.DATA;
  const { CFG, TYPE_TABLE, FACTIONS, ELEMENTS, SUMMONS, BUILDINGS, START_CELLS, UNLOCK_ORDER } = D;
  const DEF = {}; BUILDINGS.forEach(b => { DEF[b.id] = b; });
  // the building a definition stands for: retagged and rolled copies ("base#...") are all copies of their base
  const kin = d => d.base || d.id;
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
    const pool = []; let aura = 0;
    for (const b of cands) {
      if (pool.length >= 6) break;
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
  // an enemy's deck: its pool, and for an Automata enemy a second copy of its cheapest Automata spawners (CFG.enemyTwins of them; none since balance pass 4)
  function enemyDeck(pool) {
    const own = pool.map(id => DEF[id]).filter(d => d && !d.base && d.faction === 'Automata' && d.kind === 'spawner'), costs = own.map(d => d.cost).sort((a, b) => a - b);
    const twins = []; for (const c of costs) for (const d of own) if (d.cost === c && twins.length < CFG.enemyTwins && !twins.includes(d)) twins.push(d);
    return pool.concat(twins.map(d => { // the same id a second copy of yours has (run.js defFor)
      const id = [d.id, '-', d.faction, d.element, '', 2].join('#'); if (!DEF[id]) DEF[id] = Object.assign({}, d, { id, base: d.id }); return id;
    }));
  }
  function newSide(idx, loadoutIds) {
    return {
      idx, team: idx & 1, gold: CFG.startGold, mine: 0, towerLvl: 0, towerHp: CFG.towerHp, towerMaxHp: CFG.towerHp, towerCd: 0,
      cells: {}, unlocked: {}, placed: [], loadout: loadoutIds.map(id => DEF[id]),
      counts: {}, levels: {}, dealt: zeroTypes(), taken: zeroTypes(), towerDmgRound: 0, towerDmgTotal: 0,
      deathsRound: 0, spawnTally: null, lastIncome: [], thunderT: 0, colossus: 0,
      nextUid: 1, soldThisPhase: false, towerDmgBonus: 0, spawnLog: {}, rules: {}, head: {}, scout: [], trophies: 0,
    };
  }

  // co-op (optional): opts.coop = [{ ids, enemy, player, foe }, ...] for players 2 to 4, each with its own enemy base
  function newBattle(playerIds, enemy, opts) {
    opts = opts || {};
    const extra = opts.coop || [], n = 1 + extra.length;
    const sides = [newSide(0, playerIds), newSide(1, opts.echo ? enemy.pool : enemyDeck(enemy.pool))];
    extra.forEach((c, k) => { sides.push(newSide(2 + 2 * k, c.ids), newSide(3 + 2 * k, enemyDeck(c.enemy.pool))); });
    const st = {
      round: 1, phase: 'build', t: 0, units: [], sides,
      winner: null, fx: [], zones: [], rubble: [], history: {}, history1: {}, rng: rngFrom((enemy.seed || 1) * 7919 + 13), enemy, nextUnit: 1, depth: 0,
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
      s.head = Object.assign({}, x.head || {}); // run layer: head starts (Evan, 2026-12-19, "Head start"): { building id: extra levels it arrives with }
      s.rules = Object.assign({}, x.rules || {}); // rule relics (owner's decision after the ninth playtest): { lattice, stakes, pennant, skyhook, lone }; boss rules: { swarm, laststand }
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
  // one entry per building, in placement order (spawn order follows it): [building id, x, y, quarter turns 0-3, level, harvest, path]
  // (the path, 'A' or 'B', only once one is picked)
  function snapshot(side) {
    return {
      b: side.placed.map(b => { const e = [b.def.id, b.x, b.y, b.rot || 0, b.level, b.harvest || 0]; if (b.path) e.push(b.path); return e; }),
      mine: side.mine, towerLvl: side.towerLvl,
    };
  }
  function setBase(st, si, snap) {
    const side = st.sides[si], old = side.placed, next = [];
    side.cells = {};
    for (const [id, x, y, rot, level, harvest, path] of snap.b) {
      const def = DEF[id]; if (!def) continue;
      const [w, h] = foot(def, rot), rt = turnOf(def, rot);
      // a building standing in the same spot keeps its battle stats (damage done, kills) from round to round
      let b = old.find(o => o.def === def && o.x === x && o.y === y && (o.rot || 0) === rt && !next.includes(o));
      if (!b) b = { uid: side.nextUid++, def, x, y, w, h, rot: rt, level, placedRound: st.round, spent: 0, harvest: 0, dmgDone: 0, supDone: 0, kills: 0, path: null };
      b.level = level; b.harvest = harvest || 0; b.path = path === 'A' || path === 'B' ? path : null;
      next.push(b);
      for (const c of tilesAt(def, x, y, rt)) side.cells[c[0] + ',' + c[1]] = b.uid;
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
    // Surveyor's Stakes: the base is stakesTiles ahead from the first round on
    const n = Math.min(UNLOCK_ORDER.length, (round - 1) * CFG.unlockPerRound + (side.rules && side.rules.stakes ? CFG.stakesTiles : 0));
    for (let i = 0; i < n; i++) side.unlocked[UNLOCK_ORDER[i][0] + ',' + UNLOCK_ORDER[i][1]] = true;
  }

  // ---------- base building ----------
  // a Turn button turns a building a quarter clockwise while placing (Evan, after the sixth playtest); with shapes there are up to
  // four ways round. SHAPES[id][turn] lists the tiles as [dx, dy] from the shape's box corner, row by row.
  const SHAPES = {};
  BUILDINGS.forEach(d => {
    let c = d.cells, h = d.h; const ways = [], seen = {};
    for (let i = 0; i < 4; i++) {
      const key = c.map(p => p.join()).join(';'); if (seen[key]) break; seen[key] = true; ways.push(c);
      const w2 = h; h = Math.max(...c.map(p => p[0])) + 1; // a quarter turn clockwise: (x, y) goes to (height - 1 - y, x)
      c = c.map(p => [w2 - 1 - p[1], p[0]]).sort((p, q) => p[1] - q[1] || p[0] - q[0]);
    }
    SHAPES[d.id] = ways;
  });
  // the copies a run makes of a building (retags) keep their base's shape
  const waysOf = def => SHAPES[def.id] || SHAPES[def.base];
  const turns = def => waysOf(def).length;                           // how many ways round look different: 1, 2 or 4
  const turnOf = (def, rot) => (+rot || 0) % turns(def);             // true (an old save's turned building) counts as one turn
  const tiles = (def, rot) => waysOf(def)[turnOf(def, rot)];         // [[dx, dy], ...]
  const tilesAt = (def, x, y, rot) => tiles(def, rot).map(c => [x + c[0], y + c[1]]);
  const tilesOf = b => tilesAt(b.def, b.x, b.y, b.rot);              // the board tiles a placed building covers
  // the box around the shape at this turn: [width, height]
  const foot = (def, rot) => turnOf(def, rot) % 2 ? [def.h, def.w] : [def.w, def.h];
  function canPlace(side, def, x, y, rot) {
    for (const c of tiles(def, rot)) {
      const cx = x + c[0], cy = y + c[1], k = cx + ',' + cy;
      if (cx < 0 || cy < 0 || cx >= CFG.gridW || cy >= CFG.gridH || side.cells[k] || !side.unlocked[k]) return false;
    }
    return true;
  }
  // the price of placing a building at this spot (kept as its own call; Pathfinder's Chalk, which raised it on rubble, was replaced by Skyhook Charm)
  function placeCost(side, def) { return cost(side, def); }
  function recount(side) {
    const seen = {}; const counts = {};
    for (const b of side.placed) {
      // copies of a building count once for each tag (a retagged copy still counts for its own new tag)
      for (const tag of [b.def.faction, b.def.element]) { const k = kin(b.def) + '#' + tag; if (seen[k]) continue; seen[k] = true; counts[tag] = (counts[tag] || 0) + 1; }
    }
    if (side.tagBonus) for (const k in side.tagBonus) counts[k] = (counts[k] || 0) + side.tagBonus[k]; // tag relics
    side.counts = counts; side.levels = {};
    for (const k in counts) side.levels[k] = counts[k] >= 6 ? 6 : counts[k] >= 4 ? 4 : counts[k] >= 2 ? 2 : 0;
  }
  // one placement for each copy you own (Evan, 2026-12-21: "Instead of being able to place the same building multiple times, you need to
  // acquire another copy to be able to place it"): every entry a side brings is one copy. Selling it in battle hands it back.
  // Enemies follow the same rule (Evan, 2026-12-22: "Yes, only once"), so a small pool puts its gold into upgrades.
  const usedUp = (side, def) => side.placed.some(b => b.def === def);
  function place(st, si, defId, x, y, rot) {
    const side = st.sides[si], def = DEF[defId];
    if (st.phase !== 'build' || !def || !side.loadout.includes(def) || usedUp(side, def)) return false;
    if (!canPlace(side, def, x, y, rot)) return false;
    const price = placeCost(side, def, x, y, rot);
    if (side.gold < price) return false;
    const [w, h] = foot(def, rot), rt = turnOf(def, rot);
    side.gold -= price;
    const b = { uid: side.nextUid++, def, x, y, w, h, rot: rt, level: 1, placedRound: st.round, spent: price, harvest: 0, dmgDone: 0, supDone: 0, kills: 0, path: null };
    for (const c of tilesAt(def, x, y, rt)) side.cells[c[0] + ',' + c[1]] = b.uid;
    side.placed.push(b); recount(side);
    if ((side.levels.Dwarves || 0) >= 6) b.level = 2; // Masterwork
    overclock(side, b);
    if (side.startLevel > b.level) b.level = side.startLevel; // run layer: buildings arrive at this level
    if (side.peak && (def.base || def.id) === side.peak.id && side.peak.level > b.level) b.level = side.peak.level; // run layer: strongest spawner arrives higher
    if (side.head && side.head[def.id]) b.level += side.head[def.id]; // run layer: a head start, one level higher per pick (Evan: "Head start")
    // a building that arrives at the path level or higher waits for its path pick (choosePath); the enemy AI picks at once
    logAct(st, si, ['place', defId, x, y, rt]);
    return b;
  }
  // Overclock (6 Automata): the first copy placed each battle arrives at the level of the best one already in the base
  function overclock(side, b) {
    if ((side.levels.Automata || 0) < 6 || side.overclocked) return;
    let L = 0; for (const o of copies(side, b)) if (o !== b && o.level > L) L = o.level;
    if (L) { side.overclocked = true; b.level = Math.max(b.level, L); }
  }
  // every copy of b in the base, itself included (a building whose tag an event changed still counts as the same building)
  const copies = (side, b) => side.placed.filter(o => kin(o.def) === kin(b.def));
  // the open tiles with nothing on them that touch b (Open Range)
  function openAround(side, b) {
    const set = {}, cs = tilesOf(b), own = {}; for (const c of cs) own[c[0] + ',' + c[1]] = true;
    for (const [x, y] of cs) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = (x + dx) + ',' + (y + dy); if (side.unlocked[k] && !side.cells[k] && !own[k]) set[k] = true; }
    return Object.keys(set).length;
  }
  // each copy of a building already in the base makes the next one dearer
  function cost(side, def) { const n = side.placed.filter(b => kin(b.def) === kin(def)).length; return Math.round(def.cost * (1 + CFG.copyStep * n)); }
  function byUid(side, uid) { return side.placed.find(b => b.uid === uid); }
  function sellValue(st, b, side) { return b.placedRound === st.round ? b.spent : Math.floor(b.spent * CFG.sellLater); }
  function sell(st, si, uid) {
    const side = st.sides[si], b = byUid(side, uid);
    if (st.phase !== 'build' || !b) return false;
    side.gold += sellValue(st, b, side);
    for (const k in side.cells) if (side.cells[k] === uid) delete side.cells[k];
    side.placed = side.placed.filter(p => p !== b); recount(side);
    logAct(st, si, ['sell', uid]);
    return true;
  }
  function neighbors(side, b) {
    const set = {};
    for (const [cx, cy] of tilesOf(b)) {
      [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(o => { const u = side.cells[(cx + o[0]) + ',' + (cy + o[1])]; if (u && u !== b.uid) set[u] = true; });
    }
    return Object.keys(set).map(u => byUid(side, +u)).filter(Boolean);
  }
  // buildings that touch b for aura effects. Lattice Compass (Evan, 2026-12-19: "Reach 2 tiles"): an aura reaches every building
  // within 2 tiles of it (at most one tile between them), diagonals included. A Spymaster's Lodge on its Wider net path adds its
  // own diagonal corners.
  const widerNet = x => !!x && x.def.kind === 'aura' && (x.def.base || x.def.id) === 'h_shadow' && x.path === 'B';
  function auraTouch(side, b) {
    const ns = neighbors(side, b), lat = !!(side.rules && side.rules.lattice);
    if (!lat && !widerNet(b) && !side.placed.some(widerNet)) return ns;
    const set = {}; ns.forEach(n => { set[n.uid] = true; });
    const mine = tilesOf(b);
    if (lat) for (const n of side.placed) { // Lattice: a tile of each within 2 tiles, when one of the two is an aura
      if (n === b || set[n.uid] || (n.def.kind !== 'aura' && b.def.kind !== 'aura')) continue;
      if (tilesOf(n).some(p => mine.some(q => Math.max(Math.abs(p[0] - q[0]), Math.abs(p[1] - q[1])) <= CFG.latticeReach))) { set[n.uid] = true; ns.push(n); }
    }
    for (const [mx, my] of mine) for (const o of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const cx = mx + o[0], cy = my + o[1];
      const u = side.cells[cx + ',' + cy]; if (!u || u === b.uid || set[u]) continue;
      const n = byUid(side, u); if (n && ((lat && (n.def.kind === 'aura' || b.def.kind === 'aura')) || widerNet(n) || widerNet(b))) { set[u] = true; ns.push(n); }
    }
    return ns;
  }
  // Evan's decision (2026-12-19, "Drop it"): every level gets the same discounts (the old full-price milestone levels are gone)
  function upgradeCost(side, b) {
    let c = b.def.cost * (CFG.upBase + CFG.upStep * (b.level - 1));
    const lv = side.levels.Dwarves || 0;
    if (lv >= 4 || (lv >= 2 && b.def.faction === 'Dwarves')) c *= CFG.masterCraft;
    return Math.round(c);
  }
  // Upgrade paths (Evan, 2026-12-18/19: "Pick in battle"): the level that reaches CFG.pathLevel needs path 'A' or 'B'
  // (and so does any later level of a building that arrived that high without one); the pick stays for the battle.
  const needsPath = (b, L) => L >= CFG.pathLevel && !b.path;
  function upgrade(st, si, uid, path) {
    const side = st.sides[si], b = byUid(side, uid); if (st.phase !== 'build' || !b) return false;
    const need = needsPath(b, b.level + 1); if (need && path !== 'A' && path !== 'B') return false;
    const c = upgradeCost(side, b); if (c == null || side.gold < c) return false;
    side.gold -= c; b.spent += c; b.level++; if (need) b.path = path;
    logAct(st, si, need ? ['upgrade', uid, path] : ['upgrade', uid]); return true;
  }
  // the path pick of a building that arrived at the path level or higher (a head start, or the enemy's start levels)
  function choosePath(st, si, uid, path) {
    const side = st.sides[si], b = byUid(side, uid);
    if (st.phase !== 'build' || !b || !needsPath(b, b.level) || (path !== 'A' && path !== 'B')) return false;
    b.path = path; logAct(st, si, ['path', uid, path]); return true;
  }
  // a path's number at level L: after the pick each level adds CFG.pathGrow of it (Evan: "Path grows too"), if it has one
  const pathK = L => 1 + CFG.pathGrow * Math.max(0, L - CFG.pathLevel);
  const pathDef = b => (b && b.path && b.def.paths && b.def.paths[b.path]) || null;
  function pathVal(b, L) { const p = pathDef(b); if (!p || p.v == null) return 0; return p.grow ? p.v * pathK(L || b.level) : p.v; }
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
  const capRng = r => Math.min(r, CFG.towerRng - CFG.rangeGap); // the tower outranges every unit (Evan, first playtest)
  function levelMult(u, L) { return (1 + CFG.upgradeStat * (L - 1)) * (1 + CFG.levelUnitWorth * (L - 1) / u.n); }
  function effectiveSpec(side, b, levelOverride) {
    const u = b.def.unit; if (!u) return null;
    const L = levelOverride || b.level, lvl = levelMult(u, L);
    const s = { name: u.name, n: u.n, hp: u.hp * lvl, dmg: u.dmg * lvl, ivl: u.ivl, rng: u.rng, spd: u.spd, kind: u.kind, dt: u.dt, at: u.at, rad: u.rad || 0, traits: Object.assign({}, u.traits), sup: [] };
    const apply = m => {
      if (m.traits) Object.assign(s.traits, m.traits);
      if (m.hpMult) s.hp *= m.hpMult; if (m.dmgMult) s.dmg *= m.dmgMult;
    };
    for (const n of auraTouch(side, b)) {
      if (n.def.kind === 'aura') {
        let a = n.def.aura; const boost = 1 + 0.1 * (n.level - 1), ak = n.path ? (n.def.base || n.def.id) + n.path : '', av = pathVal(n);
        if (ak === 'de_fireA') a = Object.assign({}, a, { dmgMult: 1 + av });            // Hellfire: bigger bonus, the health cost stays
        else if (ak === 'de_fireB') a = Object.assign({}, a, { dmgMult: 1 + av, hpMult: 1 }); // Bound pact: smaller bonus, no health cost
        apply(a); s.hp *= boost; s.sup.push([n.uid, (supportMult(n.level) - 1) * supRoll(n.def)]);
        auraPath(s, ak, av);
        if (a.pride) { // Pride: stronger for each different spawner the Sunmane Rock touches
          const kinds = new Set(auraTouch(side, n).filter(x => x.def.kind === 'spawner').map(x => kin(x.def))).size;
          const m = 1 + (ak === 'b_lightA' ? av : a.pride) * kinds; s.hp *= m; s.dmg *= m;
          if (ak === 'b_lightB') s.ivl /= 1 + av * kinds; // Swift pride
        }
      }
    }
    selfPath(s, b, L);
    s.dmg *= 1 + supportTotal(s.sup);
    const lv = side.levels.Orcs || 0;
    if (lv >= 4 || (lv >= 2 && b.def.faction === 'Orcs')) s.n += 1;
    const has2 = tag => (side.levels[tag] || 0) >= 4 || ((side.levels[tag] || 0) >= 2 && b.def.faction === tag);
    if (has2('Beastkin')) s.dmg *= 1 + Math.min(CFG.openCap, CFG.openStep * openAround(side, b)); // Open Range
    if (has2('Automata')) { const k = 1 + CFG.assembly * copies(side, b).length; s.hp *= k; s.dmg *= k; } // Assembly Line
    if (b.harvest) { const k = 1 + Math.min(1, (s.traits.hungerStep || 0.02) * b.harvest); s.hp *= k; s.dmg *= k; }
    if (side.rules && side.rules.skyhook && s.kind === 'melee') s.traits.reach = true; // Skyhook Charm: melee units can hit flyers
    if (side.rules && side.rules.pennant) s.dmg *= 1 + CFG.pennantStep * pennantKinds(side); // Mixed Ranks Pennant: more damage per kind of spawner placed
    s.rng = capRng(s.rng);
    return s;
  }
  // ---------- upgrade paths: what each path does to the units (the approved draft; numbers in data.js PATHS) ----------
  // an aura's path, on the units of a spawner it touches
  function auraPath(s, ak, v) {
    const t = s.traits;
    if (ak === 'd_stormA') { t.chainN = 2; t.chainPct = v; }                       // Overcharge: the arc hits 2 extra enemies
    else if (ak === 'd_stormB') t.magicWard = Math.max(t.magicWard || 0, Math.min(0.75, v)); // Grounding
    else if (ak === 'e_earthA') t.regenRate = Math.max(t.regenRate || 0, v);       // Deep roots
    else if (ak === 'e_earthB') t.bark = Math.max(t.bark || 0, Math.min(0.75, v));  // Barkskin
    else if (ak === 'u_frostA') t.boneArmy = Math.max(t.boneArmy || 0, v);         // Bone army
    else if (ak === 'u_frostB') t.graveChill = Math.max(t.graveChill || 0, v);     // Grave chill
    else if (ak === 'a_lightA') t.chargedN = v;                                    // Spare shells
    else if (ak === 'a_lightB') t.liveShell = Math.max(t.liveShell || 0, v);       // Live shells
  }
  // a spawner's own path, on its units
  function selfPath(s, b, L) {
    if (!b.path) return;
    const t = s.traits, v = pathVal(b, L), k = (b.def.base || b.def.id) + b.path;
    switch (k) {
      case 'h_fireA': t.volley = v; break;                       // Opening volley
      case 'h_fireB': t.markBurn = v; break;                     // Fire arrows
      case 'h_frostA': t.deathFreeze = v; break;                 // Frozen last stand
      case 'h_frostB': t.shieldWall = Math.min(0.75, v); break;  // Shield wall
      case 'h_stormA': t.clap = v; break;                        // Thunderclap
      case 'h_stormB': t.rideThrough = true; break;              // Ride through
      case 'h_earthA': { const p = pathDef(b); t.spearsRe = p.v / pathK(L || b.level); break; } // Bristling line: Set spears comes back; growing shortens the wait
      case 'h_earthB': t.skyguard = v; break;                    // Skyguard
      case 'h_lightA': t.holy = v; break;                        // Holy ground
      case 'h_lightB': t.avenger = v; break;                     // Avenger
      case 'd_fireA': t.molten = v; break;                       // Molten ground
      case 'd_fireB': t.blastShield = Math.min(0.75, v); break;  // Blast shield
      case 'd_frostA': t.shatter = v; break;                     // Shatterstrike
      case 'd_frostB': t.unstoppable = true; s.spd *= 1 + v; break; // Unstoppable
      case 'd_earthA': t.aftershock = v; break;                  // Aftershock
      case 'd_earthB': t.livingStone = v; break;                 // Living stone
      case 'd_shadowA': t.binding = Math.min(0.6, v); break;     // Rune of Binding
      case 'd_shadowB': t.spreadRune = true; break;              // Spreading rune
      case 'd_lightA': t.breachEvery = v; break;                 // Siege shells: a breach shot every 2nd shell
      case 'd_lightB': t.flak = true; break;                     // Flak
      case 'e_fireA': t.wildfire = v; break;                     // Wildfire
      case 'e_fireB': t.phoenix = true; break;                   // Phoenix
      case 'e_frostA': t.frostbite = v; break;                   // Frostbite
      case 'e_frostB': t.skyScreen = v; break;                   // Sky screen
      case 'e_stormA': t.pierceN = 2; t.piercePct = v; break;    // Storm arrows
      case 'e_stormB': s.rng *= 1 + v; break;                    // Longbow
      case 'e_shadowA': t.vanish = v; break;                     // Vanish
      case 'e_shadowB': t.bleed = v; break;                      // Bleed
      case 'o_fireA': t.bigGob = v; break;                       // Big goblins
      case 'o_fireB': t.pitch = v; break;                        // Burning pitch
      case 'o_frostA': t.packAll = true; break;                  // Pack hunt
      case 'o_frostB': t.hamstring = Math.min(0.6, v); break;    // Hamstring
      case 'o_stormA': t.diveBomb = v; break;                    // Dive bomb
      case 'o_stormB': t.net = v; break;                         // Net throw
      case 'o_earthA': t.growCap = v; break;                     // Blood frenzy
      case 'o_earthB': t.warCry = v; break;                      // War cry
      case 'o_shadowA': t.trophies = v; break;                   // Trophies
      case 'o_shadowB': t.poison = v; break;                     // Poison darts
      case 'o_lightA': t.bristle = v; break;                     // Barbed hide
      case 'o_lightB': t.guard = true; break;                    // Taunt
      case 'u_fireA': { const d = b.def.unit.traits.deathBurst || { r: 3, dmg: 30 }; t.deathBurst = { r: d.r * (1 + v), dmg: d.dmg * (1 + v) }; break; } // Bigger blast
      case 'u_fireB': t.ashCloud = Math.min(0.6, v); break;      // Ash cloud
      case 'u_stormA': t.lifesteal = v; break;                   // Soul siphon
      case 'u_stormB': t.wither = v; break;                      // Withering touch
      case 'u_earthA': t.shrapnel = v; break;                    // Bone shrapnel
      case 'u_earthB': t.plague = v; break;                      // Plague shot
      case 'u_shadowA': t.hungerStep = v; break;                 // Endless hunger
      case 'u_shadowB': t.phase = Math.min(0.6, v); break;       // Phase
      case 'u_lightA': t.massMend = Math.min(1, v); break;       // Mass mend
      case 'u_lightB': t.darkRite = v; break;                    // Dark rite
      case 'de_frostA': t.frozenSolid = v; break;                // Frozen solid
      case 'de_frostB': t.pierce = true; t.piercePct = v; break; // Ice lance
      case 'de_stormA': t.eye = true; break;                     // Eye of the storm
      case 'de_stormB': t.staticShield = Math.min(0.75, v); break; // Static shield
      case 'de_earthA': t.stoneForm = Math.min(0.8, v); break;   // Stone form
      case 'de_earthB': t.crushDive = v; break;                  // Crushing dive
      case 'de_shadowA': t.shadowStep = true; break;             // Shadow step
      case 'de_shadowB': t.soulFeast = v; break;                 // Soul feast
      // Second charge: "every 6 s"; growing shortens the wait
      case 'de_lightA': { const p = pathDef(b); t.recharge = p.v / pathK(L || b.level); break; }
      case 'de_lightB': t.wings = true; break;                   // Fallen wings
      case 'b_fireA': t.embers = v; break;                       // Lingering embers
      case 'b_fireB': t.lastSpark = v; break;                    // Last spark
      case 'b_frostA': t.frostHoof = v; break;                   // Frozen hooves
      case 'b_frostB': t.crush = v; break;                       // Crushing hooves
      case 'b_stormA': t.mob = v; break;                         // Murder of crows
      case 'b_stormB': t.peck = Math.min(0.6, v); break;         // Eye peck
      case 'b_earthA': t.caveIn = v; break;                      // Cave-in
      case 'b_earthB': t.packed = v; break;                      // Packed earth
      case 'b_shadowA': t.leap = v; break;                       // Long leap
      case 'b_shadowB': t.pounce = 2 + v; break;                 // Savage pounce
      case 'a_fireA': t.meltAt = v; break;                       // Overheat
      case 'a_fireB': t.deathBurst = { r: 3, dmg: v }; break;    // Core blast
      case 'a_frostA': t.frostRound = v; break;                  // Frost rounds
      case 'a_frostB': t.relock = v; break;                      // Quick relock
      case 'a_stormA': t.relay = v; break;                       // Strong relay
      case 'a_stormB': t.shortCircuit = v; break;                // Short circuit
      case 'a_earthA': t.bond = v; break;                        // Solid bond
      case 'a_earthB': t.looseStones = v; break;                 // Loose stones
      case 'a_shadowA': t.mirror = Math.min(0.9, v); break;      // Mirror shards
      case 'a_shadowB': t.smoke = v; break;                      // Smoke and glass
    }
  }
  // Mixed Ranks Pennant: how many kinds of spawner (melee, ranged, caster, siege, flying) this base has placed
  function pennantKinds(side) { const k = new Set(); for (const p of side.placed) if (p.def.kind === 'spawner' && p.def.unit) k.add(p.def.unit.kind); return k.size; }
  function has(side, tag, u) { const lv = side.levels[tag] || 0; return lv >= 4 || (lv >= 2 && (u.sf === tag || u.se === tag)); }

  function makeUnit(st, si, spec, pos, src, sf, se, summon, lat) {
    const side = st.sides[si];
    const u = {
      id: st.nextUnit++, side: side.team, owner: si, pos, lat: lat != null ? lat : (st.rng() * 2 - 1) * (st.laneHalf - 1), rad: spec.rad || (spec.kind === 'siege' ? 1.2 : spec.hp >= 200 ? 1.0 : 0.8), name: spec.name, kind: spec.kind, flying: spec.kind === 'flying',
      hp: spec.hp, maxHp: spec.hp, shield: 0, dmg: spec.dmg, ivl: spec.ivl, rng: capRng(spec.rng), spd: spec.spd, dt: spec.dt, at: spec.at,
      traits: spec.traits || {}, src: src || 0, sup: spec.sup || null, sf, se, cd: st.rng() * 0.4, first: true, atk: 0, growth: 0,
      slowT: 0, slowP: 0, chill: 0, frozenT: 0, stunT: 0, markT: 0, vulnT: 0, weakT: 0, burnT: 0, burnDps: 0, burnBy: null, invT: 0,
      divine: false, ambush: false, cloaked: !!(spec.traits && spec.traits.cloak), summon: !!summon, ramp: 0, dead: false, hit: 0,
      // upgrade paths and the six new spawners: Hex, misses (Ash cloud), no healing (Withering touch), Dark rite, Avenger, Vanish,
      // pinned flyers (Net throw), damage over time (Bleed, Poison darts), hits landed, Second charge
      hexT: 0, hexP: 0, blindT: 0, blindP: 0, witherT: 0, riteT: 0, riteP: 0, avengeT: 0, vanishT: 0, pinT: 0, dotT: 0, dotDps: 0, dotBy: null, nh: 0, rechargeT: 0, recharged: false,
      // unit abilities: statuses (Challenge taunt, Howl, Bristle spikes, consecrated ground) and each ability's own timers and counts
      // Beastkin and Automata: distance run since the last patch of fire, tunnelling (seconds left underground, from, to, done), enemies already
      // pounced on or trampled, Trample's and Lure's timers, Lock on's target and count, Meltdown, risen from two (Reassemble)
      trailD: 0, dugT: 0, digA: 0, digB: 0, dug: false, met: null, trampT: 0, lureT: 0, lockId: 0, lockN: 0, melt: false, reborn: false,
      tauntT: 0, tauntBy: null, howlT: 0, howlP: 0, bristleT: 0, consT: 0, consP: 0,
      chalCd: 0, howlCd: 0, bristleCd: 0, consCd: 0, stompCd: 0, spearOn: true, spearT: 0, harpN: 0, breachN: 0, holding: false,
    };
    if (u.traits.wings) u.flying = true; // Fallen wings: flies over the front line until its charge lands
    if (has(side, 'Earth', u)) u.shield = u.maxHp * CFG.stoneskin;
    if (u.traits.livingStone) u.shield = Math.max(u.shield, u.maxHp * u.traits.livingStone);
    st.units.push(u);
    if (side.spawnTally) tally(side.spawnTally, u);
    const lg = side.spawnLog[u.name] || (side.spawnLog[u.name] = { n: 0, kind: u.kind, dt: u.dt, at: u.at }); lg.n++;
    return u;
  }
  function summon(st, si, key, pos, parent, lat) {
    if (st.units.length > SAFETY_MAX_UNITS) return null;
    return makeUnit(st, si, Object.assign({}, SUMMONS[key], { traits: Object.assign({}, SUMMONS[key].traits) }), pos, parent ? parent.src : 0, parent ? parent.sf : null, parent ? parent.se : null, true, lat);
  }
  function spawnBuilding(st, si, b, hpMult) {
    const side = st.sides[si], spec = effectiveSpec(side, b); if (!spec) return;
    if (hpMult) spec.hp *= hpMult; // Moonwell's Full moon: the second trigger's units have more health
    if (lonely(st, side, b) && b.loneRound !== st.round) { spec.n += CFG.loneN; b.loneRound = st.round; } // Lone Banner, once a round even when War Drums or a Moonwell fires it again
    if (side.rules && side.rules.swarm && b.def.kind === 'spawner') { spec.n += CFG.swarmN; spec.hp *= CFG.swarmHp; } // boss rule Swarm Lord
    // Charged shells: the first unit it sends each round (Spare shells: the first 2) gets a shield
    const shells = spec.traits.charged && b.shellRound !== st.round ? spec.traits.chargedN || 1 : 0; if (shells) b.shellRound = st.round;
    for (let i = 0; i < spec.n; i++) {
      const u = makeUnit(st, si, spec, side.team === 0 ? 2 + st.rng() * 4 : CFG.laneLen - 2 - st.rng() * 4, b.uid, b.def.faction, b.def.element, false);
      if (i < shells) { u.shield += u.maxHp * spec.traits.charged; ab(st, 'charged', u, u, 0.5); }
    }
  }
  // boss rule Last Stand: once a side's tower is below CFG.lastStandAt of its life, its units hit CFG.lastStandDmg times as hard
  const lastStand = (st, as) => { const t = st.sides[as.team]; return as.rules && as.rules.laststand && t.towerHp < t.towerMaxHp * CFG.lastStandAt ? CFG.lastStandDmg : 1; };
  // Lone Banner: a spawner with no copies in the base spawns CFG.loneN extra units, every CFG.loneEvery rounds
  const lonely = (st, side, b) => !!(side.rules && side.rules.lone && b.def.kind === 'spawner' && st.round % CFG.loneEvery === 0 && side.placed.filter(p => kin(p.def) === kin(b.def)).length === 1);
  // spawners that a retrigger aura (Moonwell) fires a second time, each as [building, health multiplier or 0]
  function retrigList(side) {
    const out = [];
    for (const a of side.placed) {
      if (!a.def.aura || !a.def.aura.retrigger) continue;
      const sp = auraTouch(side, a).filter(n => n.def.kind === 'spawner'); if (!sp.length) continue;
      const order = sp.slice().sort((p, q) => q.def.cost * q.level - p.def.cost * p.level), best = order[0];
      const moon = a.path === 'A' ? 1 + pathVal(a) : 0; // Full moon
      out.push([best, moon]);
      if (a.path === 'B' && order[1]) out.push([order[1], 0]); // Twin wells: the second-strongest triggers again too
    }
    return out;
  }
  const retriggered = side => retrigList(side).map(x => x[0]);
  function triggerSide(st, si) {
    const side = st.sides[si];
    for (const b of side.placed) if (b.def.kind === 'spawner') spawnBuilding(st, si, b);
    for (const [b, moon] of retrigList(side)) spawnBuilding(st, si, b, moon);
  }
  // an aura's stat roll scales the damage it adds (run.js applyRoll)
  const supRoll = def => def.supRoll || 1;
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
      side.towerDmgRound = 0; side.deathsRound = 0; side.spawnTally = newTally(); side.soldThisPhase = false; side.spawnLog = {};
      for (const u of st.units) if (u.owner === si) {
        if (!u.traits.eye) u.ramp = 0; // Eye of the storm keeps the Tempest build-up
        if ((side.levels.Earth || 0) >= 6) u.shield = Math.max(u.shield, u.maxHp * CFG.stoneskin);
        if (u.traits.livingStone) u.shield = Math.max(u.shield, u.maxHp * u.traits.livingStone); // Living stone
      }
      triggerSide(st, si);
      if ((side.levels.Orcs || 0) >= 6 && st.round % CFG.warDrumsEvery === 0) triggerSide(st, si);
      if ((side.levels.Demons || 0) >= 6 && st.round % CFG.hellgateEvery === 0) {
        let front = tm === 0 ? 2 : CFG.laneLen - 2;
        for (const u of st.units) if (u.side === tm && !u.dead) front = tm === 0 ? Math.max(front, u.pos) : Math.min(front, u.pos);
        const g = summon(st, si, 'greaterDemon', front, null); if (g) { g.sf = 'Demons'; }
      }
    }
    // Opening volley: at round start every Ember Archer on the lane fires one volley at the enemies in range (up to the splash cap)
    palRefresh(st);
    for (const u of st.units.slice()) {
      if (u.dead || !u.traits.volley) continue;
      const hit = [];
      for (const e of st.units) if (e.side !== u.side && !e.dead && !e.cloaked && !(e.vanishT > 0) && !(e.dugT > 0) && dist(e, u) <= u.rng) hit.push([dist(e, u), e]);
      hit.sort((a, b) => a[0] - b[0]).slice(0, CFG.splashCap).forEach(([, e]) => { dealDamage(st, u, e, u.dmg * u.traits.volley, u.dt, {}); st.fx.push({ k: 'shot', a: { pos: u.pos, lat: u.lat }, b: { pos: e.pos, lat: e.lat }, s: u.side, t: 0.12, fly: false }); });
    }
    return true;
  }

  // ---------- combat ----------
  const canHitAir = u => u.kind === 'ranged' || u.kind === 'caster' || u.kind === 'flying' || u.flying || !!u.traits.reach || !!u.traits.flak; // Flak: the Dawn Cannon hits flyers
  // a unit an enemy can aim at: not cloaked, not vanished, and a flyer only for units that hit flyers (unless a net pinned it)
  const aimable = (e, air) => !e.cloaked && !(e.vanishT > 0) && !(e.dugT > 0) && (!e.flying || air || e.pinT > 0);
  const heal = (u, x) => { if (u.dead || u.witherT > 0 || !(x > 0)) return; u.hp = Math.min(u.maxHp, u.hp + x); }; // Withering touch stops healing
  // slows: the strongest slow on a unit wins while it lasts; Unstoppable units ignore them
  function applySlow(tgt, time, pct) { if (tgt.traits.unstoppable) return; if (!(tgt.slowT > 0) || pct >= tgt.slowP) tgt.slowP = pct; tgt.slowT = Math.max(tgt.slowT, time); }
  const stun = (tgt, t) => { if (!tgt.traits.unstoppable) tgt.stunT = Math.max(tgt.stunT, t); };
  const freeze = (tgt, t) => { if (!tgt.traits.unstoppable) tgt.frozenT = Math.max(tgt.frozenT, t); };
  // Paladins on the lane, by team (for Avenger); refreshed every tick
  function palRefresh(st) { const p = [[], []]; for (const u of st.units) if (!u.dead && u.traits.consecrate) p[u.side].push(u); st._pal = p; }
  // an ability event for the visuals (src/lane3d.js): { k: 'ab', a: name, id, s, pos, lat, t, ... }. Visuals only: nothing reads it back
  const ab = (st, a, u, at, t, x) => { st.fx.push(Object.assign({ k: 'ab', a, id: u.id, s: u.side, pos: at.pos, lat: at.lat, t }, x || {})); };
  const pt = e => ({ pos: e.pos, lat: e.lat });
  // an enemy the unit can see within r (Consecrate, Howl, Bristle and Challenge wait for one)
  function foeNear(st, u, r) { for (const e of st.units) if (e.side !== u.side && !e.dead && !e.cloaked && !(e.vanishT > 0) && !(e.dugT > 0) && dist(e, u) <= r) return true; return false; }
  // ground fire and poison clouds (Molten ground, Burning pitch, Plague shot): one per unit, which moves to the newest spot
  function zoneAt(st, u, at, secs, poison) {
    let z = st.zones.find(q => q.by === u);
    if (!z) { z = { by: u, owner: u.owner, foe: 1 - u.side }; st.zones.push(z); }
    Object.assign(z, { pos: at.pos, lat: at.lat, r: CFG.zoneR, t: secs, dps: u.dmg * CFG.zoneDps, poison: !!poison, fxT: 0 });
  }
  // a patch of fire a Cinderfox leaves (Ember trail, Last spark). A patch on burning ground of the same base renews it instead of adding one
  function emberAt(st, u, at, secs, r) {
    let z = null;
    for (const q of st.zones) if (q.ember && q.owner === u.owner && hyp(q.pos - at.pos, q.lat - at.lat) <= 1.2) { z = q; break; }
    if (!z) { z = { by: u, owner: u.owner, foe: 1 - u.side, pos: at.pos, lat: at.lat, r: 0, t: 0, dps: 0, poison: false, fxT: 0, ember: true }; st.zones.push(z); }
    z.by = u; z.r = Math.max(z.r, r); z.t = Math.max(z.t, secs); z.dps = Math.max(z.dps, u.dmg * CFG.trailDps);
    ab(st, 'embertrail', u, at, secs, { r });
  }
  // Trample: an enemy on the ground small enough for the Rimehorn to walk through
  const small = (u, e) => !e.flying && e.maxHp < u.maxHp * CFG.trampleSmall;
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
    if (tgt.dead || tgt.invT > 0 || tgt.dugT > 0 || amount <= 0) return 0; // nothing reaches a unit underground (Tunnel)
    const ts = st.sides[tgt.owner];
    if (fl.direct && has(ts, 'Shadow', tgt) && st.rng() < CFG.evasion) { if ((ts.levels.Shadow || 0) >= 6) tgt.ambush = true; tgt.hit = -0.25; return 0; }
    const phys = dtype === 'Piercing' || dtype === 'Slashing', T = tgt.traits;
    if (fl.direct && T.phase && phys && st.rng() < T.phase) { tgt.hit = -0.25; return 0; } // Phase: Wraiths dodge
    let m = dtype ? TYPE_TABLE[dtype][tgt.at] : 1;
    if (tgt.vulnT > 0) m *= 1.25;
    if (tgt.frozenT > 0) m *= 2;
    if (has(ts, 'Humans', tgt)) m *= CFG.discipline;
    if (T.magicWard && dtype === 'Magic') m *= 1 - T.magicWard;             // Grounding
    if (T.bark && phys) m *= 1 - T.bark;                                     // Barkskin
    if (T.staticShield && tgt.ramp >= 5) m *= 1 - T.staticShield;            // Static shield
    if (T.stoneForm && !tgt.dived) m *= 1 - T.stoneForm;                     // Stone form
    if (tgt.consT > 0) m *= 1 - tgt.consP;                                   // Consecrate
    if (att) {
      if (att.weakT > 0) m *= 0.75;
      if (att.hexT > 0) m *= 1 - att.hexP;                                   // Hex
      if (terrorOn(st, att)) m *= CFG.terror;
      if (T.shieldWall && (att.kind === 'ranged' || att.kind === 'caster')) m *= 1 - T.shieldWall; // Shield wall
      if (T.blastShield && (att.pos - tgt.pos) * (tgt.side === 0 ? 1 : -1) >= 0) m *= 1 - T.blastShield; // Blast shield: hits from in front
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
    if (tgt.dead) return;
    const ts = st.sides[tgt.owner];
    if (tgt.traits.phoenix && !tgt.summon) { // Phoenix: the first Adept of this spawner to die each round rises at full health
      const pb = tgt.src && byUid(ts, tgt.src);
      if (pb && pb.phoenixRound !== st.round) { pb.phoenixRound = st.round; tgt.hp = tgt.maxHp; tgt.invT = 0.3; st.fx.push({ k: 'burst', pos: tgt.pos, lat: tgt.lat, t: 0.4, c: '#F28A3C' }); return; }
    }
    tgt.dead = true; ts.deathsRound++;
    for (const s of st.sides) if ((s.levels.Undead || 0) >= 6) { s.colossus++; if (s.colossus >= CFG.colossusDeaths) { s.colossus -= CFG.colossusDeaths; const c = summon(st, s.idx, 'colossus', s.team === 0 ? 3 : CFG.laneLen - 3, null); if (c) c.sf = 'Undead'; } }
    if (att && !att.dead) {
      const as = st.sides[att.owner]; att.kills = (att.kills || 0) + 1;
      const b = att.src && byUid(as, att.src); if (b) b.kills++;
      if (att.traits.growOnKill) att.growth = Math.min(att.traits.growCap || 1.5, att.growth + 0.15); // Blood frenzy raises the cap
      if (att.traits.harvest && b) { b.harvest++; ab(st, 'harvest', att, tgt, 0.6); }
      if (att.traits.trophies) as.trophies++;                     // Trophies
      if (att.traits.vanish) att.vanishT = att.traits.vanish;      // Vanish
      if (att.traits.warCry) near(st, att.side, att, CFG.pathR, a => { if (a.name === att.name) heal(a, a.maxHp * att.traits.warCry); }); // War cry
      if (att.traits.summonOnKill) {
        const sk = summon(st, att.owner, 'skeleton', tgt.pos, att, tgt.lat);
        if (sk) ab(st, 'grave', att, tgt, 0.6);                       // Grave shot
        if (sk && att.traits.shrapnel) sk.traits = Object.assign({}, sk.traits, { deathBurst: { r: 3, dmg: att.traits.shrapnel } }); // Bone shrapnel
      }
      if (fl && fl.wildfire && (as.levels.Fire || 0) >= 6 && st.depth < 6) {
        st.depth++; st.fx.push({ k: 'burst', pos: tgt.pos, lat: tgt.lat, t: 0.35, c: '#F28A3C' });
        nearestN(st, tgt.side, tgt, 3, CFG.splashCap, tgt).forEach(e => dealDamage(st, att, e, 25, 'Magic', { wildfire: true })); st.depth--;
      }
    }
    if (tgt.traits.deathBurst && st.depth < 6) {
      st.depth++; st.fx.push({ k: 'burst', pos: tgt.pos, lat: tgt.lat, t: 0.35, c: '#F28A3C' }); ab(st, 'cinder', tgt, tgt, 0.5, { r: tgt.traits.deathBurst.r }); // Cinderburst
      nearestN(st, 1 - tgt.side, tgt, tgt.traits.deathBurst.r, CFG.splashCap, null).forEach(e => {
        dealDamage(st, tgt, e, tgt.traits.deathBurst.dmg, 'Magic', {});
        if (tgt.traits.ashCloud) { e.blindT = 3; e.blindP = Math.max(e.blindT > 0 ? e.blindP : 0, tgt.traits.ashCloud); } // Ash cloud
      }); st.depth--; // owner: Cinderburst follows the splash cap
    }
    if (tgt.traits.lastSpark) emberAt(st, tgt, tgt, tgt.traits.lastSpark, CFG.zoneR); // Last spark
    if (tgt.traits.smoke) near(st, tgt.side, tgt, CFG.pathR, a => { if (a !== tgt) a.vanishT = Math.max(a.vanishT, tgt.traits.smoke); }); // Smoke and glass
    if (tgt.traits.reassemble && !tgt.reborn) reassemble(st, tgt);
    // Frozen last stand / Grave chill: the enemies around the fallen unit (up to the splash cap)
    if (tgt.traits.deathFreeze) nearestN(st, 1 - tgt.side, tgt, 3, CFG.splashCap, null).forEach(e => freeze(e, tgt.traits.deathFreeze));
    if (tgt.traits.graveChill) nearestN(st, 1 - tgt.side, tgt, 3, CFG.splashCap, null).forEach(e => applySlow(e, tgt.traits.graveChill, 1 - CFG.chillSlow));
    // Avenger: Paladins near a fallen ally deal double damage for a while
    if (st._pal) for (const p of st._pal[tgt.side]) if (!p.dead && p !== tgt && p.traits.avenger && dist(p, tgt) <= CFG.devotionR) p.avengeT = Math.max(p.avengeT, p.traits.avenger);
    // Bone feast: a Bone Colossus near any unit that dies (either side) draws its bones in and heals
    for (const c of st.units) if (c !== tgt && !c.dead && c.traits.feast && dist(c, tgt) <= CFG.feastR && c.hp < c.maxHp) { heal(c, c.maxHp * c.traits.feast); ab(st, 'feast', c, tgt, 0.5, { b: { pos: c.pos, lat: c.lat } }); }
    // Soul feast: Imps near any enemy that dies heal
    for (const e of st.units) if (e.side !== tgt.side && !e.dead && e.traits.soulFeast && dist(e, tgt) <= CFG.pathR) heal(e, e.maxHp * e.traits.soulFeast);
    if (!tgt.summon) {
      let sk = null;
      if (tgt.traits.summonOnDeath) sk = summon(st, tgt.owner, tgt.traits.summonOnDeath, tgt.pos, tgt, tgt.lat);
      else if (has(ts, 'Undead', tgt) && st.rng() < CFG.reanimChance) sk = summon(st, tgt.owner, 'skeleton', tgt.pos, tgt, tgt.lat);
      if (sk && tgt.traits.boneArmy) { sk.maxHp *= 1 + tgt.traits.boneArmy; sk.hp = sk.maxHp; } // Bone army
    }
  }
  // Reassemble: a fallen Cobblekin leaves rubble; when a second falls near it in time, one rises between them at full health.
  // One that rose this way leaves no rubble.
  function reassemble(st, u) {
    let best = null, bd = CFG.rubbleR;
    for (const q of st.rubble) if (q.owner === u.owner) { const d = hyp(q.pos - u.pos, q.lat - u.lat); if (d <= bd) { bd = d; best = q; } }
    if (!best) { st.rubble.push({ owner: u.owner, pos: u.pos, lat: u.lat, t: CFG.rubbleTime }); return; }
    st.rubble.splice(st.rubble.indexOf(best), 1);
    if (st.units.length > SAFETY_MAX_UNITS) return;
    const k = 1 + (u.traits.bond || 0); // Solid bond
    const r = makeUnit(st, u.owner, { name: u.name, kind: u.kind, hp: u.maxHp * k, dmg: u.dmg * k, ivl: u.ivl, rng: u.rng, spd: u.spd, dt: u.dt, at: u.at, rad: u.rad, traits: Object.assign({}, u.traits, { cloak: false }), sup: u.sup }, (u.pos + best.pos) / 2, u.src, u.sf, u.se, true, (u.lat + best.lat) / 2);
    r.reborn = true; ab(st, 'reassemble', r, r, 0.6);
    if (u.traits.looseStones) nearestN(st, 1 - u.side, r, 3, CFG.splashCap, null).forEach(e => stun(e, u.traits.looseStones)); // Loose stones
  }
  function applyChill(st, att, tgt) {
    applySlow(tgt, CFG.chillTime, 1 - CFG.chillSlow);
    if ((st.sides[att.owner].levels.Frost || 0) >= 6) { tgt.chill++; if (tgt.chill >= CFG.shatterStacks) { tgt.chill = 0; tgt.frozenT = CFG.shatterTime; } }
  }
  // a burn: the longest burn on a unit lasts, at the stronger rate
  function setBurn(tgt, u, secs, dps) { if (!(tgt.burnT > 0) || dps >= tgt.burnDps) { tgt.burnDps = dps; tgt.burnBy = u; } tgt.burnT = Math.max(tgt.burnT, secs); }
  // damage over time (Bleed, Poison darts): the stronger one runs
  function setDot(tgt, u, dps) { if (!(tgt.dotT > 0) || dps >= tgt.dotDps) { tgt.dotDps = dps; tgt.dotBy = u; } tgt.dotT = 3; }
  function hitUnit(st, u, tgt) {
    const as = st.sides[u.owner], T = u.traits;
    let m = 1 + u.growth;
    if ((u.first || u.recharged) && T.firstMult) { m *= T.firstMult; ab(st, 'lance', u, u, 0.35, { b: pt(tgt) }); } // Lance charge
    if (u.first && T.diveBomb) m *= 1 + T.diveBomb;                       // Dive bomb
    if (u.ambush) { m *= 2; u.ambush = false; }
    if (T.execute && tgt.hp < tgt.maxHp * 0.3) { m *= 2; ab(st, 'execute', u, tgt, 0.3); } // Finisher
    // Harpoon: every CFG.harpoonEvery-th javelin at a flyer deals T.harpoon times the damage
    if (T.harpoon && tgt.flying && ++u.harpN % CFG.harpoonEvery === 0) { m *= T.harpoon; ab(st, 'harpoon', u, u, 0.25, { b: pt(tgt), fly: true }); }
    if (T.ramp) m *= 1 + 0.1 * u.ramp;
    if (T.pounce && !(u.met || (u.met = [])).includes(tgt.id)) { u.met.push(tgt.id); m *= T.pounce; ab(st, 'pounce', u, u, 0.35, { b: pt(tgt) }); } // Pounce
    if (T.mob) { // Mob: every other Stormcrow on this target
      let n = 0; for (const a of st.units) if (a !== u && a.side === u.side && !a.dead && a.traits.mob && a.tg === tgt) n++;
      if (n) { m *= 1 + T.mob * Math.min(CFG.mobCap, n); ab(st, 'mob', u, tgt, 0.25, { n }); }
    }
    if (T.lock) { // Lock on: shots in a row at one enemy
      if (u.lockId === tgt.id) u.lockN = Math.min(CFG.lockMax, u.lockN + 1); else { u.lockId = tgt.id; u.lockN = T.relock ? Math.floor(u.lockN * T.relock) : 0; }
      if (u.lockN) { m *= 1 + CFG.lockStep * u.lockN; ab(st, 'lockon', u, tgt, 0.25, { n: u.lockN }); }
    }
    if (u.melt) m *= CFG.meltDmg;                                         // Meltdown
    if (T.liveShell && u.shield > 0) m *= 1 + T.liveShell;                // Live shells
    const spear = T.spears && u.spearOn;                                  // Set spears: the first hit to land (Bristling line: again after a wait)
    if (spear) m *= T.spears;
    if (T.skyguard && tgt.flying) m *= 1 + T.skyguard;                    // Skyguard
    if (T.skyScreen && tgt.flying) m *= 1 + T.skyScreen;                  // Sky screen
    if (u.avengeT > 0) m *= 2;                                            // Avenger
    if (u.riteT > 0) m *= 1 + u.riteP;                                    // Dark rite
    if (T.trophies) m *= 1 + T.trophies * as.trophies;                    // Trophies
    if (u.howlT > 0) m *= 1 + u.howlP;                                    // Howl
    m *= 1 + overtimePush(st.round);
    m *= lastStand(st, as);
    const melee = u.rng <= 4;
    if (melee && tgt.markT > 0) m *= 1.3;
    const base = u.dmg * m;
    const tpos = tgt.pos, tside = tgt.side, tp = { pos: tgt.pos, lat: tgt.lat };
    const done = dealDamage(st, u, tgt, base, u.dt, { direct: true });
    if (done <= 0) return;
    u.nh++;
    if (spear) { // Set spears landed: knock the target back (flyers stay put), then wait for Bristling line if it has it
      u.spearOn = false; if (T.spearsRe) u.spearT = T.spearsRe;
      if (!tgt.dead && !tgt.flying) tgt.pos = Math.max(0, Math.min(CFG.laneLen, tgt.pos + (u.side === 0 ? 1 : -1) * CFG.spearsKnock));
      ab(st, 'spears', u, u, 0.35, { b: pt(tgt) });
    }
    if (T.mark) { tgt.markT = 3; if (T.markBurn) setBurn(tgt, u, T.markBurn, u.dmg * 0.15); } // Fire arrows
    if (T.shred) tgt.vulnT = 3;
    if (T.weaken) { tgt.weakT = 3; if (T.spreadRune) nearestN(st, tside, tp, 3, CFG.splashCap - 1, tgt).forEach(e => { e.weakT = 3; }); } // Spreading rune
    if (T.slow || has(as, 'Frost', u)) applyChill(st, u, tgt);
    if (T.binding) applySlow(tgt, CFG.chillTime, T.binding);              // Rune of Binding
    if (T.hamstring) applySlow(tgt, CFG.chillTime, T.hamstring);          // Hamstring
    if (T.quake) { nearestN(st, tside, tp, CFG.quakeR, CFG.splashCap, null).forEach(e => applySlow(e, T.quake, 1 - CFG.chillSlow)); ab(st, 'quake', u, tp, 0.5, { r: CFG.quakeR }); } // Quake
    if (T.aftershock && u.nh % 3 === 0) nearestN(st, tside, tp, CFG.quakeR, CFG.splashCap, null).forEach(e => stun(e, T.aftershock)); // Aftershock
    if (T.burn) setBurn(tgt, u, T.burn === true ? 3 : T.burn, u.dmg * 0.15);
    if (T.wildfire && T.burn) { const o = nearestN(st, tside, tp, CFG.wildfireR, 1, tgt)[0]; if (o) setBurn(o, u, 3, u.dmg * 0.15 * T.wildfire); } // Wildfire
    if (u.first && T.charge) { // Thunder charge, and Thunderclap around the target
      stun(tgt, T.charge); ab(st, 'charge', u, u, 0.3, { b: tp });
      if (T.clap) nearestN(st, tside, tp, 2, CFG.splashCap - 1, tgt).forEach(e => stun(e, T.clap));
    }
    if (u.first && T.frostbite) freeze(tgt, T.frostbite);                  // Frostbite: the dive freezes
    if (T.frozenSolid && u.nh % 4 === 0) freeze(tgt, T.frozenSolid);       // Frozen solid
    if (T.hex) { tgt.hexT = CFG.hexTime; tgt.hexP = Math.max(tgt.hexP || 0, T.hex); } // Hex
    if (T.wither) tgt.witherT = Math.max(tgt.witherT, T.wither);           // Withering touch
    if (T.bleed) setDot(tgt, u, done * T.bleed / 3);                       // Bleed
    if (T.poison) setDot(tgt, u, done * T.poison / 3);                     // Poison darts
    if (T.net && tgt.flying) tgt.pinT = Math.max(tgt.pinT, T.net);         // Net throw
    if (T.lifesteal) { heal(u, done * T.lifesteal); ab(st, 'drain', u, tp, 0.4, { b: pt(u) }); } // Life drain
    if (melee && tgt.traits.bristle && tgt.bristleT > 0 && !u.dead) dealDamage(st, tgt, u, done * tgt.traits.bristle, null, {}); // Bristle: spikes up
    if (!melee && tgt.traits.mirror && !u.dead) dealDamage(st, tgt, u, done * tgt.traits.mirror, null, {}); // Mirror shards
    if (T.peck) { tgt.blindT = 3; tgt.blindP = Math.max(tgt.blindP || 0, T.peck); } // Eye peck
    if (T.frostRound && u.lockN % 5 === 4) freeze(tgt, T.frostRound);     // Frost rounds: the 5th shot in a row
    if (T.shortCircuit && u.nh % 4 === 0) stun(tgt, T.shortCircuit);      // Short circuit
    const others = () => st.units.filter(e => e.side === tside && !e.dead && e !== tgt).sort((a, b) => dist(a, tp) - dist(b, tp));
    if (T.splash) nearestN(st, tside, tp, T.splash.r, CFG.splashCap - 1, tgt).forEach(e => dealDamage(st, u, e, base * T.splash.pct, u.dt, {}));
    if (T.splash && (T.pitch || T.plague)) zoneAt(st, u, tp, T.pitch || T.plague, !T.pitch); // Burning pitch / Plague shot
    if (T.spray) { // Flame spray: the burst also hits enemies in front of it, up to the splash cap
      const dir = u.side === 0 ? 1 : -1, c = [];
      for (const e of st.units) if (e.side === tside && !e.dead && e !== tgt && (e.pos - u.pos) * dir >= -0.5 && dist(e, u) <= u.rng + 1 && aimable(e, true)) c.push([dist(e, u), e]);
      c.sort((a, b) => a[0] - b[0]).slice(0, CFG.splashCap - 1).forEach(([, e]) => dealDamage(st, u, e, base, u.dt, {}));
      ab(st, 'spray', u, u, 0.3, { b: tp, r: u.rng });
      if (T.molten) zoneAt(st, u, tp, T.molten, false);                    // Molten ground
    }
    if (T.shatter) nearestN(st, tside, tp, 3, CFG.splashCap - 1, tgt).forEach(e => dealDamage(st, u, e, base * T.shatter, u.dt, {})); // Shatterstrike
    if (has(as, 'Fire', u)) nearestN(st, tside, tp, CFG.wildfireR, CFG.splashCap - 1, tgt).forEach(e => dealDamage(st, u, e, base * CFG.wildfirePct, u.dt, { wildfire: true }));
    if (T.chain1 || T.chainN) { const n = T.chainN || 1; others().slice(0, Math.min(n, CFG.splashCap - 1)).forEach(o => { if (dist(o, tp) <= 10) { dealDamage(st, u, o, base * (T.chainPct || 0.4), u.dt, {}); st.fx.push({ k: 'zap', a: tp, b: { pos: o.pos, lat: o.lat }, t: 0.2 }); } }); }
    if (T.relay) { // Relay: one more jump for every other drone nearby, up to the splash cap
      let n = 0; for (const a of st.units) if (a !== u && a.side === u.side && !a.dead && a.traits.relay && dist(a, u) <= CFG.relayR) n++;
      if (n) others().slice(0, Math.min(n, CFG.splashCap - 1)).forEach(o => { if (dist(o, tp) <= 10) { dealDamage(st, u, o, base * T.relay, u.dt, {}); st.fx.push({ k: 'zap', a: tp, b: { pos: o.pos, lat: o.lat }, t: 0.2 }); ab(st, 'relay', u, tp, 0.2, { b: pt(o) }); } });
    }
    if (has(as, 'Storm', u) && st.rng() < CFG.chainChance) others().slice(0, 2).forEach(o => { if (dist(o, tp) <= 10) { dealDamage(st, u, o, base * CFG.chainPct, u.dt, {}); st.fx.push({ k: 'zap', a: tp, b: { pos: o.pos, lat: o.lat }, t: 0.2 }); } });
    if (T.pierce) { // Piercing shot (Storm arrows: 2 behind; Ice lance)
      const dir = u.side === 0 ? 1 : -1, c = [];
      for (const e of st.units) if (e.side === tside && !e.dead && e !== tgt && (e.pos - tpos) * dir >= 0 && dist(e, tp) <= 6) c.push([dist(e, tp), e]);
      c.sort((a, b) => a[0] - b[0]).slice(0, Math.min(T.pierceN || 1, CFG.splashCap - 1)).forEach(([, e]) => { ab(st, 'pierce', u, tp, 0.2, { b: pt(e) }); dealDamage(st, u, e, base * (T.piercePct || 0.6), u.dt, {}); });
    }
  }
  function attack(st, u, tgt) {
    const as = st.sides[u.owner];
    const hits = ((as.levels.Elves || 0) >= 6 && (u.atk + 1) % 3 === 0) ? 2 : 1;
    const tpos = tgt === 'tower' ? enemyTowerPos(u.side) : tgt.pos, tlat = tgt === 'tower' ? u.lat * 0.4 : tgt.lat;
    for (let i = 0; i < hits; i++) {
      if (u.blindT > 0 && st.rng() < u.blindP) continue; // Ash cloud: a miss
      if (tgt === 'tower') {
        const es = st.sides[1 - u.side];
        let d = u.dmg * (1 + u.growth) * (u.dt === 'Siege' ? CFG.structSiege : CFG.structOther);
        // Breach shot: every CFG.breachEvery-th shell at the tower (Siege shells: every 2nd) deals T.breach times the damage
        if (u.traits.breach && ++u.breachN % (u.traits.breachEvery || CFG.breachEvery) === 0) { d *= u.traits.breach; ab(st, 'breach', u, u, 0.45, { b: { pos: tpos, lat: tlat } }); }
        if ((u.first || u.recharged) && u.traits.firstMult) { d *= u.traits.firstMult; ab(st, 'lance', u, u, 0.35, { b: { pos: tpos, lat: tlat } }); }
        if (u.traits.crushDive && !u.towerHit) d *= 1 + u.traits.crushDive; // Crushing dive
        u.towerHit = true;
        if (u.traits.ramp) d *= 1 + 0.1 * u.ramp;
        if (u.weakT > 0) d *= 0.75;
        if (u.melt) d *= CFG.meltDmg; // Meltdown
        if (u.traits.liveShell && u.shield > 0) d *= 1 + u.traits.liveShell; // Live shells
        d *= 1 + overtimePush(st.round);
        d *= lastStand(st, as);
        es.towerHp -= d; as.towerDmgRound += d; as.towerDmgTotal += d; as.dealt[u.dt] += d; es.taken[u.dt] += d; // tower hits count as damage taken too
        credit(as, u, d);
      } else if (!tgt.dead) {
        // Snipe: a back-line marksman (Headhunter) shooting a ranged unit, caster or siege
        if (u.traits.backline && u.kind === 'ranged' && tgt.kind !== 'melee' && !tgt.flying) ab(st, 'snipe', u, u, 0.25, { b: pt(tgt) });
        hitUnit(st, u, tgt);
      }
    }
    if (u.rng > 4) st.fx.push({ k: 'shot', a: { pos: u.pos, lat: u.lat }, b: { pos: tpos, lat: tlat }, s: u.side, t: 0.12, fly: u.flying });
    if (u.traits.heal) { // Mend (Mass mend: 2 more allies for less; Dark rite: healed allies hit harder)
      const hurt = []; for (const a of st.units) if (a.side === u.side && !a.dead && a !== u && dist(a, u) <= 12 && a.hp < a.maxHp && !(a.witherT > 0)) hurt.push(a);
      hurt.sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp || a.id - b.id);
      hurt.slice(0, u.traits.massMend ? 3 : 1).forEach((a, i) => {
        heal(a, u.dmg * 0.8 * (i ? u.traits.massMend : 1)); ab(st, 'mend', u, u, 0.35, { b: pt(a) });
        if (u.traits.darkRite) { a.riteT = 2; a.riteP = u.traits.darkRite; }
      });
    }
    if (u.traits.launch && u.atk % 2 === 1) {
      const g = summon(st, u.owner, 'gobling', tpos + (u.side === 0 ? -1 : 1), u, tlat);
      if (g) ab(st, 'fling', u, g, 0.5);
      if (g && u.traits.bigGob) { const k = 1 + u.traits.bigGob; g.maxHp *= k; g.hp = g.maxHp; g.dmg *= k; } // Big goblins
    }
    if (u.traits.recharge && (u.first || u.recharged)) { u.recharged = false; u.rechargeT = u.traits.recharge; } // Second charge
    if (u.traits.wings && u.first) u.flying = false; // Fallen wings: lands with its charge
    u.first = false; u.cloaked = false; u.atk++; u.ramp++;
  }

  function pickTarget(st, u, met) {
    if (u.traits.towerDive) return null;
    // Challenge: a taunted unit goes for the Knight that challenged it while it lives and can be aimed at
    if (u.tauntT > 0 && u.tauntBy && !u.tauntBy.dead && aimable(u.tauntBy, canHitAir(u))) return u.tauntBy;
    // the back line first: Frostwings and Headhunters; riders after their charge (Ride through); a winged Lancer before it (Fallen wings)
    const T = u.traits, backPref = T.backline || (T.rideThrough && !u.first) || (T.wings && u.first) || (T.tunnel && u.dug);
    const air = canHitAir(u), ext = (T.backline && u.flying && (met || u.dived)) || (met && ((T.rideThrough && !u.first) || (T.wings && u.first) || (T.tunnel && u.dug))) ? 10 : 0, acq = Math.max(u.rng + ext, 9);
    let best = null, bd = 1e9, guard = null, gd = 1e9, lure = null, ld = 1e9, back = null, kd = 1e9, seek = null, sd = 1e9, fly = null, fd = 1e9;
    for (const e of st.units) {
      if (e.side === u.side || e.dead || !aimable(e, air)) continue;
      if (Math.abs(e.pos - u.pos) > acq) continue;
      const d = dist(e, u);
      if (d > acq) continue;
      if (d < sd) { sd = d; seek = e; }
      if (d <= u.rng) { if (d < bd) { bd = d; best = e; } if (e.traits.guard && d < gd) { gd = d; guard = e; } if (e.traits.lure && u.rng > 4 && d < ld) { ld = d; lure = e; } } // Lure: whoever attacks from range shoots it first
      if (backPref && e.kind !== 'melee' && e.kind !== 'flying' && d <= u.rng + ext && d < kd) { kd = d; back = e; }
      if (T.skyScreen && e.flying && d <= u.rng + ext && d < fd) { fd = d; fly = e; } // Sky screen: flyers first
    }
    if (lure && !(lure.lureT > 0)) { lure.lureT = 3; ab(st, 'lure', lure, lure, 0.5); }
    return lure || guard || fly || back || best || seek;
  }

  // ---------- unit abilities on a timer (Evan approved "Unit abilities (draft)", 2026-12-19). Each waits for an enemy nearby ----------
  function abilities(st, u) {
    const T = u.traits;
    // Challenge: the Knight bangs its shield; the nearest enemies in reach (up to the splash cap) must attack it for a while
    if (T.challenge && u.chalCd <= 0) {
      const r = u.rng + CFG.challengeR, c = [];
      for (const e of st.units) if (e.side !== u.side && !e.dead && !e.cloaked && !(e.vanishT > 0) && !(e.dugT > 0) && dist(e, u) <= r) c.push([dist(e, u), e]);
      if (c.length) {
        const hit = c.sort((a, b) => a[0] - b[0]).slice(0, CFG.splashCap).map(x => x[1]);
        hit.forEach(e => { e.tauntT = CFG.challengeTime; e.tauntBy = u; e.tt = 0; });
        u.chalCd = CFG.challengeEvery; ab(st, 'challenge', u, u, 0.5, { r, ids: hit.map(e => e.id) });
      }
    }
    // Consecrate: the Paladin strikes the ground; allies on it (itself too) take less damage for a while (Holy ground: and heal)
    if (T.consecrate && u.consCd <= 0 && foeNear(st, u, CFG.abNear)) {
      near(st, u.side, u, CFG.devotionR, a => { a.consP = Math.max(a.consT > 0 ? a.consP : 0, T.consecrate); a.consT = CFG.consTime; if (T.holy) heal(a, a.maxHp * T.holy); });
      u.consCd = CFG.consEvery; ab(st, 'consecrate', u, u, CFG.consTime, { r: CFG.devotionR });
    }
    // Howl: wolves near the wolf (Pack hunt: every ally) deal more damage for a while
    if (T.howl && u.howlCd <= 0 && foeNear(st, u, CFG.abNear)) {
      near(st, u.side, u, CFG.packR, a => { if (T.packAll || a.name === u.name) { a.howlP = Math.max(a.howlT > 0 ? a.howlP : 0, T.howl); a.howlT = CFG.howlTime; } });
      u.howlCd = CFG.howlEvery; ab(st, 'howl', u, u, 0.6, { r: CFG.packR });
    }
    // Bristle: the spikes rise for a while; melee attackers take damage back (hitUnit)
    // Brimstone stomp: the Greater Demon stomps; the nearest enemies around it (up to the splash cap) burn for a while
    if (T.stomp && u.stompCd <= 0) {
      const hit = nearestN(st, 1 - u.side, u, CFG.stompR, CFG.splashCap, null);
      if (hit.length) { hit.forEach(e => setBurn(e, u, T.stomp, u.dmg * 0.15)); u.stompCd = CFG.stompEvery; ab(st, 'stomp', u, u, 0.5, { r: CFG.stompR }); }
    }
    if (T.bristle && u.bristleCd <= 0 && foeNear(st, u, CFG.abNear)) { u.bristleT = CFG.bristleTime; u.bristleCd = CFG.bristleEvery; ab(st, 'bristle', u, u, CFG.bristleTime); }
  }

  // Tunnel: near the enemy front line, once the lines have met, a Burrowback digs in and comes up behind it. True while it is underground.
  function tunnel(st, u, front, met, dt) {
    const dir = u.side === 0 ? 1 : -1;
    if (u.dugT > 0) {
      u.dugT -= dt; const k = Math.min(1, 1 - u.dugT / CFG.digTime); u.pos = u.digA + (u.digB - u.digA) * Math.max(0, k);
      if (u.dugT > 0) return true;
      u.dugT = 0; u.tg = null; u.tt = 0; ab(st, 'surface', u, u, 0.5);
      if (u.traits.packed) u.shield = Math.max(u.shield, u.maxHp * u.traits.packed); // Packed earth
      if (u.traits.caveIn) nearestN(st, 1 - u.side, u, 3, CFG.splashCap, null).forEach(e => stun(e, u.traits.caveIn)); // Cave-in
      return false;
    }
    const ef = front[1 - u.side];
    if (u.dug || !met || ef == null || (ef - u.pos) * dir < 0 || (ef - u.pos) * dir > CFG.digNear) return false;
    u.dug = true; u.dugT = CFG.digTime; u.digA = u.pos; u.digB = Math.max(0, Math.min(CFG.laneLen, ef + CFG.digPast * dir)); ab(st, 'dig', u, u, 0.4);
    return true;
  }
  // Trample: small enemies under its feet (up to the splash cap) are slowed; the first time it tramples each one, Frozen hooves and Crushing hooves act
  function trample(st, u) {
    const hit = []; for (const e of st.units) if (e.side !== u.side && !e.dead && !(e.dugT > 0) && small(u, e)) { const d = dist(e, u); if (d <= u.rad + e.rad + 0.6) hit.push([d, e]); }
    if (!hit.length) return;
    u.trampT = 0.5; if (!u.met) u.met = [];
    hit.sort((a, b) => a[0] - b[0]).slice(0, CFG.splashCap).forEach(([, e]) => {
      applySlow(e, CFG.trampleSlow, 1 - CFG.chillSlow); if (u.met.includes(e.id)) return; u.met.push(e.id);
      if (u.traits.frostHoof) freeze(e, u.traits.frostHoof);
      if (u.traits.crush) dealDamage(st, u, e, u.dmg * u.traits.crush, u.dt, {});
    });
    ab(st, 'trample', u, u, 0.5, { r: u.rad + 1 });
  }

  function tick(st, dt) {
    if (st.phase !== 'combat') return;
    st.t += dt; st.time += dt;
    const L = CFG.laneLen;
    // front ground unit of each side, for flyers that wait for the army (owner's decisions after the fourth playtest)
    const front = [null, null];
    for (const u of st.units) { if (u.dead || u.flying || u.dugT > 0) continue; if (u.side === 0) { if (front[0] == null || u.pos > front[0]) front[0] = u.pos; } else if (front[1] == null || u.pos < front[1]) front[1] = u.pos; }
    const met = front[0] != null && front[1] != null && front[1] - front[0] <= CFG.meetGap;
    const atTower = [front[0] != null && L - front[0] <= CFG.towerRng, front[1] != null && front[1] <= CFG.towerRng];
    palRefresh(st); st.tickN = (st.tickN || 0) + 1;
    // ground fire and poison clouds burn the nearest enemies in them (up to the splash cap)
    for (let i = st.zones.length - 1; i >= 0; i--) {
      const z = st.zones[i]; z.t -= dt;
      nearestN(st, z.foe, z, z.r, CFG.splashCap, null).forEach(e => dealDamage(st, z.by && !z.by.dead ? z.by : null, e, z.dps * dt, null, {}));
      z.fxT -= dt; if (z.fxT <= 0) { z.fxT = 0.6; st.fx.push({ k: 'burst', pos: z.pos, lat: z.lat, t: 0.3, c: z.poison ? '#8FC85A' : '#F28A3C' }); }
      if (z.t <= 0) st.zones.splice(i, 1);
    }
    for (let i = st.rubble.length - 1; i >= 0; i--) if ((st.rubble[i].t -= dt) <= 0) st.rubble.splice(i, 1);
    const drums = CFG.stampedeEvery && st.round % CFG.stampedeEvery === 0 && st.t < CFG.stampedeTime; // Stampede
    for (const u of st.units) {
      if (u.dead) continue;
      const side = st.sides[u.owner];
      if (u.hit > 0) u.hit -= dt; else if (u.hit < 0) u.hit = Math.min(0, u.hit + dt);
      if (u.markT > 0) u.markT -= dt; if (u.vulnT > 0) u.vulnT -= dt; if (u.weakT > 0) u.weakT -= dt; if (u.invT > 0) u.invT -= dt;
      if (u.slowT > 0) u.slowT -= dt;
      if (u.hexT > 0) u.hexT -= dt; if (u.blindT > 0) u.blindT -= dt; if (u.witherT > 0) u.witherT -= dt; if (u.riteT > 0) u.riteT -= dt;
      if (u.avengeT > 0) u.avengeT -= dt; if (u.vanishT > 0) u.vanishT -= dt; if (u.pinT > 0) u.pinT -= dt;
      if (u.rechargeT > 0) { u.rechargeT -= dt; if (u.rechargeT <= 0) u.recharged = true; }
      // unit abilities: statuses run out, cooldowns count down, Set spears comes back (Bristling line)
      if (u.tauntT > 0) u.tauntT -= dt; if (u.howlT > 0) u.howlT -= dt; if (u.bristleT > 0) u.bristleT -= dt; if (u.consT > 0) u.consT -= dt;
      if (u.chalCd > 0) u.chalCd -= dt; if (u.howlCd > 0) u.howlCd -= dt; if (u.bristleCd > 0) u.bristleCd -= dt; if (u.consCd > 0) u.consCd -= dt; if (u.stompCd > 0) u.stompCd -= dt;
      if (u.trampT > 0) u.trampT -= dt; if (u.lureT > 0) u.lureT -= dt;
      if (u.spearT > 0) { u.spearT -= dt; if (u.spearT <= 0) u.spearOn = true; }
      if (u.burnT > 0) { u.burnT -= dt; dealDamage(st, u.burnBy && !u.burnBy.dead ? u.burnBy : null, u, u.burnDps * dt, null, {}); if (u.dead) continue; }
      if (u.dotT > 0) { u.dotT -= dt; dealDamage(st, u.dotBy && !u.dotBy.dead ? u.dotBy : null, u, u.dotDps * dt, null, {}); if (u.dead) continue; }
      if (u.traits.meltdown) { // Meltdown: below its mark it hits harder and burns itself down
        if (!u.melt && u.hp < u.maxHp * (u.traits.meltAt || CFG.meltAt)) { u.melt = true; ab(st, 'meltdown', u, u, 0.6); }
        if (u.melt) { dealDamage(st, null, u, u.maxHp * CFG.meltBurn * dt, null, {}); if (u.dead) continue; }
      }
      if (u.traits.regen && u.hp < u.maxHp) heal(u, u.maxHp * (u.traits.regenRate || 0.02) * dt);
      if (u.traits.unstoppable) { u.frozenT = 0; u.stunT = 0; u.slowT = 0; } // Unstoppable
      if (u.frozenT > 0) { u.frozenT -= dt; continue; }
      if (u.stunT > 0) { u.stunT -= dt; continue; }
      if (u.traits.challenge || u.traits.consecrate || u.traits.howl || u.traits.bristle || u.traits.stomp) abilities(st, u);
      // Shadow step: once the lines meet, Imps blink behind the enemy front line (never back: one already past it stays)
      if (u.traits.shadowStep && !u.stepped && met) { u.stepped = true; const ef = front[1 - u.side]; if (ef != null) u.pos = u.side === 0 ? Math.max(u.pos, Math.min(L, ef + 3)) : Math.min(u.pos, Math.max(0, ef - 3)); u.tg = null; u.tt = 0; }
      if (u.traits.tunnel && tunnel(st, u, front, met, dt)) continue;
      let f = (u.slowT > 0 ? 1 - u.slowP : 1) * (has(side, 'Elves', u) ? CFG.swiftness : 1);
      if (drums && (side.levels.Beastkin || 0) >= 6) f *= CFG.stampedeMult; // Stampede
      u.cd -= dt * f;
      const dir = u.side === 0 ? 1 : -1, tp = enemyTowerPos(u.side);
      u.tt = (u.tt || 0) - dt;
      let tgt = u.tg;
      if (!tgt || tgt.dead || tgt.cloaked || u.tt <= 0) { tgt = pickTarget(st, u, met); u.tg = tgt; u.tt = 0.15; }
      // Frostwings hold until the front lines meet; Gargoyles hold until your front line is in the enemy tower's range.
      // Owner's rule: with no ground unit on their side there is no front line to wait behind, so they fly ahead.
      // A dive (or a flight ahead) that has begun is never undone, whatever happens to the front lines after it.
      const hold = u.flying && !u.dived && front[u.side] != null && ((u.traits.backline && !met) || (u.traits.towerDive && !atTower[u.side]));
      if (u.traits.towerDive && !hold && !u.dived) { u.dived = true; ab(st, 'gdive', u, u, 0.5); } // Stone form lasts until the dive starts
      if (u.traits.backline && u.flying) { if (hold) u.holding = true; else { u.dived = true; if (u.holding) { u.holding = false; ab(st, 'dive', u, u, 0.5); } } } // Frostwing dives
      const holdAt = front[u.side] != null ? front[u.side] : (u.side === 0 ? 6 : L - 6), p0 = u.pos, l0 = u.lat;
      if (u.traits.trample && tgt && small(u, tgt)) { // Trample: a small enemy doesn't stop it; it hits what it passes and walks on, to the tower's edge
        if (dist(tgt, u) <= u.rng && u.cd <= 0) { attack(st, u, tgt); u.cd = u.ivl; }
        if (Math.abs(tp - u.pos) > u.rng) u.pos += dir * u.spd * f * CFG.trampleSpd * dt;
      } else if (tgt) {
        let d = dist(tgt, u);
        if (u.traits.leap && d > u.rng && d <= u.traits.leap && u.cd <= 0 && !(u.met && u.met.includes(tgt.id))) { // Long leap: lands beside a new enemy and pounces
          const k = (d - 1.5) / d; u.pos += (tgt.pos - u.pos) * k; u.lat += (tgt.lat - u.lat) * k; d = 1.5;
        }
        if (d <= u.rng) { if (u.cd <= 0) { attack(st, u, tgt); u.cd = u.ivl; } }
        else { const k = u.spd * f * dt / d; u.pos += (tgt.pos - u.pos) * k; u.lat += (tgt.lat - u.lat) * k; }
      } else if (Math.abs(tp - u.pos) <= u.rng) {
        if (u.cd <= 0) { attack(st, u, 'tower'); u.cd = u.ivl; }
      } else u.pos += dir * u.spd * f * dt;
      if (u.pos < 0) u.pos = 0; if (u.pos > L) u.pos = L;
      if (u.traits.trample && u.trampT <= 0) trample(st, u);
      if (u.traits.trail) { // Ember trail: a patch of fire every CFG.trailGap m it runs near enemies
        u.trailD += Math.abs(u.pos - p0);
        if (u.trailD >= CFG.trailGap) { u.trailD = 0; if (foeNear(st, u, CFG.abNear)) { emberAt(st, u, { pos: p0, lat: l0 }, CFG.trailTime + (u.traits.embers || 0), CFG.trailR); } }
      }
      // a waiting flyer stays behind its front line; when that line falls back it flies straight back at its own speed
      if (hold) {
        const s = u.spd * f * dt;
        if (u.side === 0 && u.pos > holdAt) { if (p0 > holdAt) u.lat = l0; u.pos = Math.max(holdAt, p0 - s); }
        else if (u.side === 1 && u.pos < holdAt) { if (p0 < holdAt) u.lat = l0; u.pos = Math.min(holdAt, p0 + s); }
      }
    }
    // units take up space: bodies on the same layer (ground or air) push each other apart
    const W = st.laneHalf, arr = st.units.filter(u => !u.dead).sort((a, b) => a.pos - b.pos);
    for (let i = 0; i < arr.length; i++) {
      const a = arr[i];
      for (let j = i + 1; j < arr.length; j++) {
        const b = arr[j]; if (b.pos - a.pos > 3.4) break;
        if (a.flying !== b.flying || a.dugT > 0 || b.dugT > 0) continue;
        if (a.side !== b.side && ((a.traits.trample && small(a, b)) || (b.traits.trample && small(b, a)))) continue; // Trample: it walks through small enemies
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
        for (const e of st.units) { if (e.side === side.idx || e.dead || e.cloaked || e.vanishT > 0 || e.dugT > 0) continue; const d = Math.abs(e.pos - tp); if (d <= CFG.towerRng && d < bd) { bd = d; best = e; } }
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
  function newTally() { return { dmg: zeroTypes(), armor: { Unarmored: 0, Light: 0, Medium: 0, Heavy: 0 }, kind: { melee: 0, ranged: 0, caster: 0, siege: 0, flying: 0 }, fly: 0, n: 0 }; }
  function tally(t, u) { const w = u.maxHp * (u.dmg / u.ivl); t.dmg[u.dt] += w; t.armor[u.at] += w; t.kind[u.kind] = (t.kind[u.kind] || 0) + w; if (u.flying) t.fly += w; t.n += w; }
  function armyValue(st, si) { let v = 0; for (const u of st.units) if (u.side === si && !u.dead) v += (u.hp + u.shield) / 10 + 3 * (u.dmg / u.ivl); return v; }

  function endRound(st) {
    for (const side of st.sides) {
      const si = side.idx, lines = [['Base income', baseIncome(st.round)]];
      if (side.mine) lines.push(['Gold mine', CFG.mineIncome * side.mine]);
      if (side.bonusIncome) lines.push(['Bonus income', side.bonusIncome]);
      side.lastIncome = lines; side.gold += lines.reduce((a, l) => a + l[1], 0); // the gold mine is the only income booster (Evan, 2026-12-18)
      if ((side.levels.Humans || 0) >= 6) for (const u of st.units) if (u.owner === si && !u.dead) { u.maxHp *= 1 + CFG.veteran; u.hp *= 1 + CFG.veteran; u.dmg *= 1 + CFG.veteran; }
    }
    // what the AI is allowed to know about the player's army: everything seen on the lane this round
    const t = st.sides[0].spawnTally || newTally();
    for (const s of st.sides) if (s.idx > 0 && s.team === 0 && s.spawnTally) { const x = s.spawnTally; ['dmg', 'armor', 'kind'].forEach(k => { for (const j in x[k]) t[k][j] += x[k][j]; }); t.fly += x.fly; t.n += x.n; } // co-op: the whole player team
    for (const u of st.units) if (u.side === 0 && !u.dead) tally(t, u);
    st.history[st.round] = t;
    // and what the player's side saw of the enemy (bots pick their paths from it)
    const t1 = newTally(); for (const s of st.sides) if (s.team === 1 && s.spawnTally) { const x = s.spawnTally; ['dmg', 'armor', 'kind'].forEach(k => { for (const j in x[k]) t1[k][j] += x[k][j]; }); t1.fly += x.fly; t1.n += x.n; }
    st.history1[st.round] = t1;
    st.round++; st.phase = 'build'; st.fx.length = 0; st.zones.length = 0;
    for (const s of st.sides) setUnlocked(s, st.round);
    // Scouting (Spymaster's Lodge, path A): at the start of each build phase, reveals buildings in the enemy base this side faces
    for (const s of st.sides) {
      let n = 0; for (const b of s.placed) if ((b.def.base || b.def.id) === 'h_shadow' && b.path === 'A') n += Math.floor(pathVal(b) + 1e-9);
      const foe = st.sides[s.idx ^ 1]; if (!n || !foe) continue;
      for (const b of foe.placed) { if (n <= 0) break; if (!s.scout.includes(b.uid)) { s.scout.push(b.uid); n--; } }
    }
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
    } else s = already ? -5 : 2 + 1.5 * side.placed.filter(b => b.def.kind === 'spawner').length;
    if (!already) {
      [def.faction, def.element].forEach(tag => { const c = (side.counts[tag] || 0) + 1; s += (c === 2 || c === 4 || c === 6) ? 4 : 1; });
    }
    if (already && def.kind === 'spawner' && ((side.levels.Automata || 0) >= 4 || ((side.levels.Automata || 0) >= 2 && def.faction === 'Automata'))) s += 2; // Assembly Line: a copy strengthens the others
    return s;
  }
  // the enemy tries every spot and every way round. It wants auras touching spawners; after that it packs snugly (each side against
  // another building, or a tile that isn't open) and toward the middle, so big shapes still find room.
  function aiSpot(st, def, ei) {
    const side = st.sides[ei || 1]; let best = null, bs = -1e9;
    const cx = (CFG.gridW - 1) / 2, cy = (CFG.gridH - 1) / 2;
    for (let rot = 0; rot < turns(def); rot++) for (let y = 0; y < CFG.gridH; y++) for (let x = 0; x < CFG.gridW; x++) {
      if (!canPlace(side, def, x, y, rot)) continue;
      const fake = { uid: -1, def, x, y, rot }; let v = 0;
      for (const n of neighbors(side, fake)) {
        if (def.kind === 'aura' && n.def.kind === 'spawner') v += 1.5;
        if (def.kind === 'spawner' && n.def.kind === 'aura') v += 1.5;
      }
      const cs = tilesOf(fake), own = {}; for (const c of cs) own[c[0] + ',' + c[1]] = true;
      let snug = 0, far = 0;
      for (const c of cs) {
        far += Math.abs(c[0] - cx) + Math.abs(c[1] - cy);
        for (const o of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = (c[0] + o[0]) + ',' + (c[1] + o[1]); if (!own[k] && (side.cells[k] || !side.unlocked[k])) snug++; }
      }
      const beasts = def.kind === 'spawner' && ((side.levels.Beastkin || 0) >= 4 || def.faction === 'Beastkin'); // Open Range: these want room around them, not a snug fit
      v += beasts ? 0.2 * openAround(side, fake) : 0.05 * snug; v -= 0.05 * far / cs.length;
      if (v > bs) { bs = v; best = [x, y, rot]; }
    }
    return best;
  }
  // ---------- upgrade paths: the best fit (Evan, 2026-12-19: "Best fit") ----------
  // a path's fit: its base value plus its weights times what the side has seen of the other army (the AI sees the player's
  // army with its usual delay; the player's side, for bots, sees the enemy's), as aiScore judges counters
  function seenArmy(st, si) {
    const side = st.sides[si];
    return side.team === 1 ? st.history[st.round - 1 - st.ai.delay] || null : st.history1[st.round - 1] || null;
  }
  function pathFit(st, si, b, path) {
    const p = b.def.paths && b.def.paths[path]; if (!p) return -1e9;
    const f = p.fit || {}, info = seenArmy(st, si); let s = f.base || 0;
    if (info && info.n > 0) {
      const k = info.kind || {}, sh = x => x / info.n;
      s += 4 * ((f.fly || 0) * sh(info.fly) + (f.melee || 0) * sh(k.melee || 0) + (f.ranged || 0) * sh((k.ranged || 0) + (k.caster || 0)) +
        (f.phys || 0) * sh(info.dmg.Piercing + info.dmg.Slashing) + (f.magic || 0) * sh(info.dmg.Magic));
    }
    return s;
  }
  const bestPath = (st, si, b) => pathFit(st, si, b, 'B') > pathFit(st, si, b, 'A') ? 'B' : 'A';
  function aiBuild(st) { for (const s of st.sides) if (s.team === 1) aiBuildOne(st, s.idx); }
  function aiBuildOne(st, ei) {
    const side = st.sides[ei], pool = side.loadout, r = st.rng, foe = side.foe || st.enemy;
    const info = st.history[st.round - 1 - st.ai.delay] || null;
    // the enemy picks its path the moment a building reaches or arrives at the path level
    const pickPaths = () => { for (const b of side.placed) if (needsPath(b, b.level)) choosePath(st, ei, b.uid, bestPath(st, ei, b)); };
    const aiUp = b => upgrade(st, ei, b.uid, bestPath(st, ei, b));
    const tryPlace = id => { const def = DEF[id]; if (side.gold < cost(side, def)) return false; const sp = aiSpot(st, def, ei); const ok = sp ? !!place(st, ei, id, sp[0], sp[1], sp[2]) : false; if (ok) pickPaths(); return ok; };
    pickPaths();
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
      const bestPool = pool.filter(d => d.kind === 'spawner' && !usedUp(side, d)).map(d => aiScore(st, d, info, ei)).sort((a, b) => b - a)[0];
      if (worst && worst[0] < -1 && bestPool > worst[0] + 8) sell(st, ei, worst[1].uid);
    }
    if (saving) return;
    // owner's decision after the fifth playtest: the enemy upgrades smartly. Each step it compares a new building with a
    // spawner upgrade by value per gold (milestone levels, which it used to take first, no longer exist).
    // A spawner's strength is units per spawn times the level's stat multiplier; a new building counts as one level-1 copy.
    const strength = (b, L) => b.def.unit.n * levelMult(b.def.unit, L);
    const upGain = b => (strength(b, b.level + 1) - strength(b, b.level)) / strength(b, 1);
    for (let guard = 0; guard < 18; guard++) {
      const ups = side.placed.filter(b => b.def.kind === 'spawner').map(b => [upgradeCost(side, b), aiScore(st, b.def, info, ei), b])
        .filter(x => x[0] != null && x[0] <= side.gold && x[1] > 0);
      const opts = pool.filter(d => !usedUp(side, d) && cost(side, d) <= side.gold && aiSpot(st, d, ei)).map(d => [aiScore(st, d, info, ei), d]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]);
      let pick = opts[0];
      if (pick && opts.length > 1 && r() < st.ai.mistake) pick = opts[Math.min(opts.length - 1, 1 + Math.floor(r() * 2))];
      const bestUp = ups.map(x => [x[1] * upGain(x[2]) / x[0], x[2]]).sort((a, b) => b[0] - a[0])[0];
      const newVal = pick ? pick[0] / cost(side, pick[1]) : -1;
      if (bestUp && bestUp[0] > newVal) { aiUp(bestUp[1]); continue; }
      if (!pick || !tryPlace(pick[1].id)) break;
    }
    // then upgrades with what is left
    for (let guard = 0; guard < 6; guard++) {
      const ups = side.placed.map(b => [upgradeCost(side, b), aiScore(st, b.def, info, ei), b]).filter(x => x[0] != null && x[0] <= side.gold).sort((a, b) => b[1] - a[1]);
      if (!ups.length) break; aiUp(ups[0][2]);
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

  const Game = { CFG, kin, usedUp, supRoll, placeCost, auraTouch, snapshot, setBase, fingerprint, foot, turns, turnOf, tiles, tilesOf, supportMult, supportTotal, overtimePush, DEF, rollEnemy, newBattle, canPlace, place, sell, sellValue, upgrade, upgradeCost, upgradeMine, upgradeTower, mineCost, towerCost,
    incomePreview, pennantKinds, openAround, copies, towerGain, startRound, tick, effectiveSpec, levelMult, neighbors, byUid, armyValue, endRound, cost, retriggered,
    choosePath, needsPath, pathVal, pathK, pathFit, bestPath };
  if (typeof module !== 'undefined' && module.exports) module.exports = Game; else root.Game = Game;
})(typeof window !== 'undefined' ? window : globalThis);
