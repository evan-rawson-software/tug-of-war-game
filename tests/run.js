// Headless bot runs through whole runs, with real Game battles. Usage: node tests/run.js [runs]
const D = require('../src/data.js'); const G = require('../src/sim.js'); const Run = require('../src/run.js');
const RUNS = +process.argv[2] || 100;
const assert = (c, m) => { if (!c) throw new Error(m); };

// ---- 0. no economy buildings remain (Evan, 2026-12-18); every building has its two upgrade paths ----
assert(D.BUILDINGS.length === 36 && D.BUILDINGS.every(b => b.kind === 'spawner' || b.kind === 'aura'), 'an economy building remains');
assert(D.BUILDINGS.every(b => !b.econ && !b.upA && b.paths && b.paths.A && b.paths.B && b.paths.A.name && b.paths.B.text), 'paths');
assert(D.BUILDINGS.filter(b => b.kind === 'spawner').length === 30, 'thirty spawners');
assert(Run.RUN_CFG.upSpawnerHp === undefined && Run.RUN_CFG.upAuraHp === undefined, 'old run upgrade numbers');
// an old save's pool entry with a version A or B loads as the plain building, and old battle ids still resolve
{ const d = Run.defFor({ key: 'k1', id: 'h_fire', up: 'A', faction: 'Humans', element: 'Fire' }); assert(d === G.DEF.h_fire, 'old e.up ignored');
  const v = Run.defForId('e_fire#B#Orcs#Fire'); assert(v && v.faction === 'Orcs' && !v.up && v.unit.hp === G.DEF.e_fire.unit.hp, 'old variant id'); }

// ---- 1. map shape: every path from floor 0 to the boss has 8 to 10 battles (elites and boss included) ----
let pathMin = 99, pathMax = 0, maps = 0, elitesOnMaps = 0;
for (let seed = 1; seed <= 1000; seed++) {
  const run = Run.newRun(seed); maps++;
  const memo = {};
  const span = id => { // [min, max] battles from this node to the end
    if (memo[id]) return memo[id];
    const n = Run.node(run, id), b = (n.type === 'battle' || n.type === 'elite' || n.type === 'boss') ? 1 : 0;
    if (n.type === 'elite') elitesOnMaps++;
    if (!n.next.length) { assert(n.type === 'boss', 'dead end that is not the boss'); return (memo[id] = [b, b]); }
    const s = n.next.map(span); return (memo[id] = [b + Math.min(...s.map(x => x[0])), b + Math.max(...s.map(x => x[1]))]);
  };
  const floors = run.map.floors;
  assert(floors[floors.length - 1].length === 1 && floors[floors.length - 1][0].type === 'boss', 'single boss on top');
  for (const row of floors) for (const n of row) {
    if (n.floor > 0) assert(floors[n.floor - 1].some(p => p.next.includes(n.id)), 'node with no way in');
    if (n.enemy) {
      const e = n.enemy; assert(e.modifier === null, 'modifier');
      assert(e.pool.length === e.poolSize, 'pool size ' + e.pool.length + ' vs ' + e.poolSize);
      assert(n.type === 'battle' ? (e.poolSize === 4 || e.poolSize === 6) : e.poolSize === 8, 'pool size by type');
      assert(e.pool.filter(id => G.DEF[id].kind === 'spawner').length >= 2, 'enemy has spawners');
      assert(e.factions.length >= 1 && e.factions.length <= 2 && e.elements.length >= 1, 'scouting info');
    }
  }
  for (const n of floors[0]) { const s = span(n.id); pathMin = Math.min(pathMin, s[0]); pathMax = Math.max(pathMax, s[1]); }
  // more forks (Evan: "More forks"): no two roads in a row without a choice, the roads into the boss aside
  for (let f = 0; f < floors.length - 3; f++) for (const n of floors[f]) if (n.next.length === 1) assert(Run.node(run, n.next[0]).next.length > 1, 'two roads in a row with no fork, floor ' + f);
  // and no two roads cross
  for (let f = 0; f < floors.length - 1; f++) { const B = floors[f + 1], k = id => B.findIndex(x => x.id === id);
    floors[f].forEach((a, i) => floors[f].forEach((b, i2) => { if (i2 > i) for (const x of a.next) for (const y of b.next) assert(k(x) <= k(y), 'roads cross'); })); }
}
assert(pathMin >= 8 && pathMax <= 10, 'battles per path ' + pathMin + '..' + pathMax);
console.log(`maps ${maps}: battles on any path ${pathMin} to ${pathMax}; elites per map avg ${(elitesOnMaps / maps).toFixed(1)}`);

// ---- 2. bot runs with real battles ----
// a simple value bot: mine early, then buy whatever spawner copy or level adds the most strength per gold
function spot(side, def) { for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) if (G.canPlace(side, def, x, y)) return [x, y]; return null; }
const power = (def, L) => { const u = def.unit; return u.n * G.levelMult(u, L) * Math.sqrt(u.hp * u.dmg / u.ivl); };
function battleBot(st, r, ids) {
  const side = st.sides[0];
  if (st.round >= 2 && st.round <= 5 && side.mine < st.round - 1) G.upgradeMine(st, 0);
  for (let g = 0; g < 30; g++) {
    const opts = [];
    for (const id of ids) {
      const d = G.DEF[id], c = G.cost(side, d), owned = side.placed.some(b => b.def === d); if (c > side.gold || !spot(side, d)) continue;
      const v = d.kind === 'spawner' ? power(d, 1) : (owned ? 0 : 60); // spawners by strength per gold, one of each aura
      opts.push([v / c * (0.9 + 0.2 * r()), () => { const p = spot(side, d); const b = G.place(st, 0, id, p[0], p[1]); if (b && G.needsPath(b, b.level)) G.choosePath(st, 0, b.uid, G.bestPath(st, 0, b)); }]); // a head start may bring it in at the path level
    }
    // upgrades; the 4th level picks the path that best fits what the enemy has shown (as the enemy AI does)
    for (const b of side.placed) if (b.def.kind === 'spawner') { const c = G.upgradeCost(side, b); if (c <= side.gold) opts.push([1.2 * (power(b.def, b.level + 1) - power(b.def, b.level)) / c, () => G.upgrade(st, 0, b.uid, G.bestPath(st, 0, b))]); }
    if (!opts.length) break; opts.sort((x, y) => y[0] - x[0]); opts[0][1]();
  }
}
function checkRun(run) {
  assert(run.lives >= 0 && run.lives <= 3, 'lives ' + run.lives);
  assert(run.crowns >= 0 && Number.isFinite(run.crowns), 'crowns ' + run.crowns);
  assert(new Set(run.pool.map(e => e.key)).size === run.pool.length, 'pool keys unique');
  assert(new Set(run.pool.map(e => e.id)).size === run.pool.length, 'one entry per building');
  assert(new Set(run.relics).size === run.relics.length, 'relics unique');
  for (const k of ['hp', 'dmg', 'bought']) assert(Number.isFinite(run.tower[k]), 'tower NaN');
  for (const e of run.pool) { const d = Run.defFor(e); assert(d && d.faction === e.faction && d.element === e.element, 'defFor'); if (d.unit) assert(Number.isFinite(d.unit.hp + d.unit.dmg), 'unit NaN'); assert(Number.isInteger(e.head) && e.head >= 0 && e.up === undefined, 'head start, no old A/B upgrade'); }
}
// drop registered variants, as a fresh page load would, so a reloaded run must register them again
function forgetVariants() { for (const id of Object.keys(G.DEF)) if (id.includes('#')) delete G.DEF[id]; }

const ends = {}, battlesDone = [], rounds = [], crowns = [], counts = { headBattles: 0, pathPicks: 0, enemyPaths: 0, dealsTaken: 0, startRerolls: 0, picks: 0, upgradesPicked: 0, skips: 0, rerolls: 0, shopBuys: 0, shopSells: 0, relicsBought: 0, towerBuys: 0, retags: 0, eventUps: 0, upgradeNodes: 0, leaves: 0, eliteRelics: 0, variantBattles: 0, relicBattles: 0 };
const rarity = { win: [], elite: [] };
let wonRuns = 0, battleWins = 0, battleCount = 0, bossFights = 0;
// forced: no real battle (outcome is a coin flip weighted to winning), used to reach every ending quickly
function playRun(s, forced, tally) {
  let a = s * 7919 + 1; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  let run = Run.newRun(s * 31337);
  assert(run.phase === 'start-pick' && run.offer.kind === 'start' && run.offer.canSkip === false, 'start state');
  assert(!Run.skip(run), 'start picks cannot be skipped');
  let steps = 0;
  while (run.phase !== 'over') {
    assert(++steps < 500, 'run stuck in ' + run.phase);
    // mid-run save/load every step, as the screens do with localStorage
    run = JSON.parse(JSON.stringify(run)); if (r() < 0.3) forgetVariants();
    checkRun(run);
    const o = run.offer;
    if (run.phase === 'start-pick' || run.phase === 'reward') {
      if (o.relics && o.relics.length) { // elite: pick 1 of the relics first; nothing else can be taken until then
        assert(o.kind === 'elite' && o.relics.length <= Run.RUN_CFG.eliteRelicChoices && new Set(o.relics).size === o.relics.length && o.relics.every(id => !run.relics.includes(id)), 'elite relic choices');
        assert(!Run.skip(run) && !(o.buildings.length && Run.pick(run, 'building', 0)), 'relic pick comes first');
        const n0 = run.relics.length, i = Math.floor(r() * o.relics.length), id = o.relics[i];
        assert(Run.pick(run, 'relic', i) && run.relics.length === n0 + 1 && run.relics.includes(id) && !run.offer.relics && run.phase === 'reward', 'pick relic'); counts.eliteRelics++; continue;
      }
      if (o.kind === 'loss') assert(o.buildings.every(id => G.DEF[id].rarity === 'Bronze') && !o.upgrades.length, 'loss offer is Bronze only');
      if (o.kind === 'loss' && o.counterArmor) { // a counter to the armour that beat you, whenever one is left to offer (Evan: "Keep it blind")
        const best = Math.max(...Object.values(D.TYPE_TABLE).map(t => t[o.counterArmor])), ok = id => G.DEF[id].unit && D.TYPE_TABLE[G.DEF[id].unit.dt][o.counterArmor] === best;
        const left = D.BUILDINGS.some(b => b.rarity === 'Bronze' && ok(b.id) && !run.pool.some(e => e.id === b.id));
        assert(!left || (o.counterId && o.buildings.includes(o.counterId) && ok(o.counterId)), 'loss offer has a counter'); counts.counters = (counts.counters || 0) + 1;
      }
      if (o.kind === 'elite') { rarity.elite.push(...o.buildings.map(id => G.DEF[id].rarity)); } else if (o.kind === 'win') rarity.win.push(...o.buildings.map(id => G.DEF[id].rarity));
      assert(o.buildings.every(id => !run.pool.some(e => e.id === id)), 'offers skip owned buildings');
      if (o.kind === 'start' && o.rerollCost.buildings === 0 && r() < 0.5) { // one free reroll per run at the start
        const before = run.crowns, old = o.buildings.join();
        if (Run.reroll(run, 'buildings')) { counts.startRerolls++; assert(run.crowns === before && run.offer.rerollCost.buildings === null && !Run.reroll(run, 'buildings'), 'start reroll is free and once'); continue; }
      }
      if (o.kind !== 'start' && r() < 0.25 && run.crowns >= Math.min(o.rerollCost.buildings, o.rerollCost.upgrades)) {
        const before = run.crowns, which = o.upgrades.length && r() < 0.5 ? 'upgrades' : 'buildings', cost = o.rerollCost[which];
        if (Run.reroll(run, which)) { counts.rerolls++; assert(run.crowns === before - cost && run.offer.rerollCost[which] > cost, 'reroll cost rises'); continue; }
      }
      if (o.canSkip && (r() < 0.12 || (!o.buildings.length && !o.upgrades.length))) { assert(Run.skip(run), 'skip'); counts.skips++; continue; }
      if (o.upgrades.length && r() < 0.4) { // a head start for one pool building (it stacks)
        const i = Math.floor(r() * o.upgrades.length), e = Run.entry(run, o.upgrades[i]), h0 = Run.headOf(e);
        assert(Run.pick(run, 'upgrade', i) && Run.headOf(Run.entry(run, e.key)) === h0 + Run.RUN_CFG.headStep, 'pick head start'); counts.upgradesPicked++; continue;
      }
      if (o.buildings.length) { assert(Run.pick(run, 'building', Math.floor(r() * o.buildings.length)), 'pick building'); counts.picks++; continue; }
      assert(Run.skip(run), 'skip empty offer'); counts.skips++; continue;
    }
    if (run.phase === 'map') {
      const opts = Run.reachable(run); assert(opts.length, 'no way on');
      assert(Run.travel(run, opts[Math.floor(r() * opts.length)]), 'travel'); continue;
    }
    if (run.phase === 'shop') {
      if (run.pool.length > 4 && r() < 0.5) { const e = run.pool[Math.floor(r() * run.pool.length)], v = Run.sellValue(run, e.key), c0 = run.crowns; assert(Run.shopSell(run, e.key) && run.crowns === c0 + v, 'sell'); counts.shopSells++; }
      const cheap = run.shop.items.filter(x => x.cheap && !x.sold);
      if (run.shopsSeen === 1 && !run.shop.checked) { run.shop.checked = true; // first market: 2 cheap Bronze buildings and 1 cheap relic
        assert(cheap.filter(x => x.kind === 'building' && G.DEF[x.id].rarity === 'Bronze' && x.price === Run.RUN_CFG.firstShopCheap).length === 2 && cheap.filter(x => x.kind === 'relic' && x.price === Run.RUN_CFG.firstShopRelic).length === 1, 'first market deals');
        assert(cheap.filter(x => x.kind === 'relic').every(x => Run.RULE_RELICS.some(r => r.id === x.id)) || Run.RULE_RELICS.every(r => run.relics.includes(r.id)), 'first market cheap relic is a rule relic'); }
      else if (run.shopsSeen > 1) assert(!cheap.length, 'deals only in the first market');
      for (let i = 0; i < run.shop.items.length; i++) {
        const it = run.shop.items[i]; if (it.sold || it.price > run.crowns || r() < 0.35) continue;
        const wasCheap = it.cheap;
        if (Run.shopBuy(run, i)) { counts.shopBuys++; if (it.kind === 'relic') counts.relicsBought++; if (it.kind === 'tower') counts.towerBuys++;
          if (wasCheap) { counts.dealsTaken++; if (Run.RUN_CFG.firstShopOneDeal) assert(!run.shop.items.some(x => x.cheap && !x.sold), 'one deal only: the others go back to full price'); else assert(run.shop.items.every(x => !x.dealGone), 'all deals stay open'); } }
      }
      assert(Run.leave(run), 'leave shop'); counts.leaves++; continue;
    }
    if (run.phase === 'event') {
      const ev = run.event, key = ev.keys[Math.floor(r() * ev.keys.length)];
      if (ev.kind === 'retag') {
        const e = Run.entry(run, key), tags = ev.tags.filter(t => t !== e.faction && t !== e.element);
        assert(Run.eventChoose(run, { key, tag: tags[Math.floor(r() * tags.length)] }), 'retag'); counts.retags++;
      } else { const h0 = Run.headOf(Run.entry(run, key)); assert(Run.eventChoose(run, { key }) && Run.headOf(Run.entry(run, key)) === h0 + 1, 'event head start'); counts.eventUps++; }
      continue;
    }
    if (run.phase === 'upgrade') {
      const ups = Run.upgradable(run);
      if (ups.length) { const key = ups[Math.floor(r() * ups.length)], h0 = Run.headOf(Run.entry(run, key)); assert(Run.upgradeNode(run, key) && Run.headOf(Run.entry(run, key)) === h0 + 1, 'Tempering Anvil head start'); counts.upgradeNodes++; }
      else { assert(Run.leave(run), 'leave upgrade'); counts.leaves++; }
      continue;
    }
    if (run.phase === 'loadout') {
      // bring up to 6: spawners first, then the rest
      const keys = run.pool.slice().sort((x, y) => (Run.defFor(y).kind === 'spawner') - (Run.defFor(x).kind === 'spawner') || r() - 0.5).slice(0, 6).map(e => e.key);
      assert(!Run.battleSetup(run, []) && !Run.battleSetup(run, run.pool.map(e => e.key).concat(['k0']).slice(0, 7)), 'bad loadouts refused');
      const setup = Run.battleSetup(run, keys); assert(setup, 'battle setup');
      if (setup.playerIds.some(id => id.includes('#'))) counts.variantBattles++;
      for (const e of keys.map(k => Run.entry(run, k))) assert((setup.opts.player.head[Run.defFor(e).id] || 0) === Run.headOf(e), 'head starts brought into battle');
      if (Object.keys(setup.opts.player.head).length) counts.headBattles++;
      if (run.relics.length) counts.relicBattles++;
      const node = Run.node(run, run.at); if (node.type === 'boss' && !forced) bossFights++;
      const st = G.newBattle(setup.playerIds, setup.enemy, setup.opts);
      assert(st.sides[0].towerMaxHp === D.CFG.towerHp + run.tower.hp, 'tower starting life');
      for (const k in setup.opts.player.tagBonus) assert(st.sides[0].counts[k] >= setup.opts.player.tagBonus[k], 'tag relic counted');
      let won;
      if (forced) won = r() < 0.8;
      else {
        while (st.phase !== 'over' && st.round < 60) {
          battleBot(st, r, setup.playerIds);
          for (const sd of st.sides) for (const b of sd.placed) {
            assert(!G.needsPath(b, b.level), 'a building at level ' + b.level + ' without a path (side ' + sd.idx + ')');
            if (b.path) counts[sd.idx === 0 ? 'pathPicks' : 'enemyPaths']++;
            if (sd.idx === 0 && b.placedRound === st.round) assert(b.level >= 1 + (st.sides[0].head[b.def.id] || 0), 'head start level');
          }
          G.startRound(st); while (st.phase === 'combat') G.tick(st, 0.05);
        }
        for (const sd of st.sides) assert(Number.isFinite(sd.gold) && Number.isFinite(sd.towerHp), 'NaN in battle');
        won = st.phase === 'over' ? st.winner === 0 : st.sides[0].towerHp >= st.sides[1].towerHp;
        rounds.push(st.round); battleCount++; if (won) battleWins++;
      }
      assert(Run.finishBattle(run, won), 'finish');
      continue;
    }
    throw new Error('unknown phase ' + run.phase);
  }
  checkRun(run);
  const done = run.battles.won + run.battles.lost;
  const reachedBoss = Run.node(run, run.at).type === 'boss';
  if (reachedBoss) { assert(done >= 8 && done <= 10, 'battles in a completed run: ' + done); }
  else assert(run.result === 'lost' && run.lives === 0 && run.battles.lost === 3, 'lost out of lives');
  const how = run.result === 'won' ? 'won (beat the boss)' : reachedBoss ? 'lost to the boss' : 'lost (out of lives)';
  tally.ends[how] = (tally.ends[how] || 0) + 1;
  if (!forced) { if (run.result === 'won') wonRuns++; battlesDone.push(done); crowns.push(run.stats.crownsEarned); }
  else if (reachedBoss) tally.bossDone.push(done);
}
const t0 = Date.now();
for (let s = 1; s <= RUNS; s++) playRun(s, false, { ends });
const avg = x => x.reduce((p, q) => p + q, 0) / Math.max(1, x.length);
console.log(`runs ${RUNS} in ${((Date.now() - t0) / 1000).toFixed(1)}s; run win rate ${(100 * wonRuns / RUNS).toFixed(0)}%`);
console.log('how runs ended:', Object.entries(ends).map(e => e.join(' ')).join(', '));
console.log(`battles per run min/avg/max ${Math.min(...battlesDone)} / ${avg(battlesDone).toFixed(1)} / ${Math.max(...battlesDone)}; boss fights ${bossFights}; battles won ${battleWins} of ${battleCount}`);
console.log(`battle length in rounds min/avg/max ${Math.min(...rounds)} / ${avg(rounds).toFixed(1)} / ${Math.max(...rounds)}`);
console.log(`crowns earned per run min/avg/max ${Math.min(...crowns)} / ${avg(crowns).toFixed(0)} / ${Math.max(...crowns)}`);
const share = (a, k) => (100 * a.filter(x => x === k).length / Math.max(1, a.length)).toFixed(0) + '%';
console.log(`offer rarity Bronze/Silver/Gold: normal win ${share(rarity.win, 'Bronze')}/${share(rarity.win, 'Silver')}/${share(rarity.win, 'Gold')}, elite ${share(rarity.elite, 'Bronze')}/${share(rarity.elite, 'Silver')}/${share(rarity.elite, 'Gold')}`);
console.log('exercised:', Object.entries(counts).map(e => e.join(' ')).join(', '));
for (const k of ['headBattles', 'pathPicks', 'enemyPaths', 'dealsTaken', 'startRerolls', 'picks', 'upgradesPicked', 'skips', 'rerolls', 'shopBuys', 'shopSells', 'relicsBought', 'towerBuys', 'retags', 'eventUps', 'upgradeNodes', 'eliteRelics', 'variantBattles', 'relicBattles']) assert(counts[k] > 0, 'never exercised: ' + k);
assert(ends['lost (out of lives)'] || ends['lost to the boss'], 'no lost run');
// forced-outcome runs: same driver and checks, battle set up but not fought, so every ending is reached
const fEnds = {}, fT = { ends: fEnds, bossDone: [] }, t1 = Date.now();
for (let s = 1; s <= 300; s++) playRun(100000 + s, true, fT);
console.log(`forced-outcome runs 300 in ${((Date.now() - t1) / 1000).toFixed(1)}s:`, Object.entries(fEnds).map(e => e.join(' ')).join(', '),
  `; battles when the boss was reached ${Math.min(...fT.bossDone)} to ${Math.max(...fT.bossDone)}`);
assert(fEnds['won (beat the boss)'] && fEnds['lost to the boss'] && fEnds['lost (out of lives)'], 'every ending reached');
console.log('all run invariants held');
