// Headless bot runs through whole runs, with real Game battles. Usage: node tests/run.js [runs]
const D = require('../src/data.js'); const G = require('../src/sim.js'); const Run = require('../src/run.js'); const Bag = require('../src/bag.js');
const RUNS = +process.argv[2] || 100;
const assert = (c, m) => { if (!c) throw new Error(m); };

// ---- 0. no economy buildings remain (Evan, 2026-12-18); every building has its two upgrade paths ----
assert(D.BUILDINGS.length === D.FACTIONS.length * D.ELEMENTS.length && D.BUILDINGS.every(b => b.kind === 'spawner' || b.kind === 'aura'), 'an economy building remains');
assert(D.BUILDINGS.every(b => !b.econ && !b.upA && b.paths && b.paths.A && b.paths.B && b.paths.A.name && b.paths.B.text), 'paths');
assert(D.BUILDINGS.filter(b => b.kind === 'spawner').length === D.FACTIONS.length * 5, 'five spawners in each faction');
assert(Run.RUN_CFG.upSpawnerHp === undefined && Run.RUN_CFG.upAuraHp === undefined, 'old run upgrade numbers');
// an old save's pool entry with a version A or B loads as the plain building, and old battle ids still resolve
{ const d = Run.defFor({ key: 'k1', id: 'h_fire', up: 'A', faction: 'Humans', element: 'Fire' }); assert(d === G.DEF.h_fire, 'old e.up ignored');
  const v = Run.defForId('e_fire#B#Orcs#Fire'); assert(v && v.faction === 'Orcs' && !v.up && v.unit.hp === G.DEF.e_fire.unit.hp, 'old variant id'); }

// ---- 1. map shape: every path from floor 0 to the boss has 10 to 12 battles (elites, the mid-run boss and the boss included) ----
let pathMin = 99, pathMax = 0, maps = 0, elitesOnMaps = 0; const restMax = {};
for (let seed = 1; seed <= 5000; seed++) {
  const run = Run.newRun(seed); maps++;
  const memo = {};
  const span = id => { // [min, max] battles from this node to the end
    if (memo[id]) return memo[id];
    const n = Run.node(run, id), b = Run.isFight(n) ? 1 : 0;
    if (n.type === 'elite') elitesOnMaps++;
    if (!n.next.length) { assert(n.type === 'boss', 'dead end that is not the boss'); return (memo[id] = [b, b]); }
    const s = n.next.map(span); return (memo[id] = [b + Math.min(...s.map(x => x[0])), b + Math.max(...s.map(x => x[1]))]);
  };
  const floors = run.map.floors;
  assert(floors[floors.length - 1].length === 1 && floors[floors.length - 1][0].type === 'boss', 'single boss on top');
  // two acts (Evan, 2026-12-19: "Both"): the mid-run boss alone on floor 7 (index 6) with its own rule, never the final boss's;
  // a rest site alone right below each boss (Evan, 2026-12-21: "add a rest site before the mid run boss")
  const boss = floors[floors.length - 1][0], mid = floors[6][0], camp = floors[floors.length - 2][0], rest1 = floors[5][0];
  assert(floors[6].length === 1 && mid.type === 'midboss' && mid.enemy && mid.enemy.name === Run.NAMES.midboss, 'mid-run boss alone on floor 7');
  assert(floors[5].length === 1 && rest1.type === 'camp' && rest1.next.length === 1 && rest1.next[0] === mid.id, 'rest site alone right below the mid-run boss');
  assert(Run.bossRule(mid.enemy.rule) && Run.bossRule(boss.enemy.rule) && mid.enemy.rule !== boss.enemy.rule, 'mid-run boss rule differs from the boss rule');
  assert(floors[floors.length - 2].length === 1 && camp.type === 'camp' && camp.next.length === 1 && camp.next[0] === boss.id, 'camp alone right below the boss');
  assert(floors.every((row, f) => row.every(n => (n.type === 'midboss') === (f === 6))), 'one mid-run boss floor');
  // at least one path has 3 or more rest sites (Evan, 2026-12-21), and no floor is all rest sites but the two below the bosses
  const rests = {}, most = id => { if (rests[id] == null) { const n = Run.node(run, id); rests[id] = (n.type === 'camp' ? 1 : 0) + Math.max(0, ...n.next.map(most)); } return rests[id]; };
  const best = Math.max(...floors[0].map(n => most(n.id))); assert(best >= 3, 'no path with 3 rest sites, seed ' + seed); restMax[best] = (restMax[best] || 0) + 1;
  assert(floors.every((row, f) => f === 5 || f === floors.length - 2 || row.filter(n => n.type === 'camp').length <= 1), 'side rest sites stand alone among other stops');
  // the boss is as strong as before the camp floor went in: built as if the camp floors weren't there
  const bf = floors.length - 3, C = Run.RUN_CFG;
  assert(boss.enemy.adv.towerHp === C.advTowerHp * (bf + C.boss.extraSteps) && boss.enemy.adv.startLevel === C.boss.startLevel, 'boss strength unchanged');
  assert(!boss.enemy.adv.peak || boss.enemy.adv.peak.level === C.boss.startLevel + 1 + Math.floor((bf - C.peakFrom) / C.peakEvery), 'boss strongest spawner unchanged');
  assert(mid.enemy.poolSize === C.midboss.poolSize && mid.enemy.tier === C.midboss.tier && mid.enemy.adv.towerHp === C.advTowerHp * (5 + C.midboss.extraSteps), 'mid-run boss strength');
  for (const row of floors) for (const n of row) {
    if (n.floor > 0) assert(floors[n.floor - 1].some(p => p.next.includes(n.id)), 'node with no way in');
    if (n.enemy) {
      const e = n.enemy; assert(e.modifier === null, 'modifier');
      assert(e.pool.length === e.poolSize, 'pool size ' + e.pool.length + ' vs ' + e.poolSize);
      assert(n.type === 'battle' ? (e.poolSize === 4 || e.poolSize === 6) : e.poolSize === (n.type === 'midboss' ? C.midboss.poolSize : 8), 'pool size by type');
      assert(e.pool.filter(id => G.DEF[id].kind === 'spawner').length >= 2, 'enemy has spawners');
      assert(e.factions.length >= 1 && e.factions.length <= 2 && e.elements.length >= 1, 'scouting info');
    }
  }
  for (const n of floors[0]) { const s = span(n.id); pathMin = Math.min(pathMin, s[0]); pathMax = Math.max(pathMax, s[1]); }
  // more forks (Evan: "More forks"): no two roads in a row without a choice, the roads into single stops (the boss, the mid-run
  // boss and the camp) aside
  const single = n => floors[n.floor].length === 1;
  for (let f = 0; f < floors.length - 2; f++) for (const n of floors[f]) if (n.next.length === 1) { const m = Run.node(run, n.next[0]);
    assert(m.next.length > 1 || single(Run.node(run, m.next[0])), 'two roads in a row with no fork, floor ' + f); }
  // and no two roads cross
  for (let f = 0; f < floors.length - 1; f++) { const B = floors[f + 1], k = id => B.findIndex(x => x.id === id);
    floors[f].forEach((a, i) => floors[f].forEach((b, i2) => { if (i2 > i) for (const x of a.next) for (const y of b.next) assert(k(x) <= k(y), 'roads cross'); })); }
}
assert(pathMin >= 10 && pathMax <= 12, 'battles per path ' + pathMin + '..' + pathMax);
console.log(`most rest sites on one path (sites: maps) ${JSON.stringify(restMax)}`);
console.log(`maps ${maps}: battles on any path ${pathMin} to ${pathMax}; elites per map avg ${(elitesOnMaps / maps).toFixed(1)}`);

// ---- 2. bot runs with real battles ----
// a simple value bot: mine early, then buy whatever spawner copy or level adds the most strength per gold
function spot(side, def) { for (let t = 0; t < G.turns(def); t++) for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) if (G.canPlace(side, def, x, y, t)) return [x, y, t]; return null; }
const power = (def, L) => { const u = def.unit; return u.n * G.levelMult(u, L) * Math.sqrt(u.hp * u.dmg / u.ivl); };
function battleBot(st, r, ids) {
  const side = st.sides[0];
  if (st.round >= 2 && st.round <= 5 && side.mine < st.round - 1) G.upgradeMine(st, 0);
  for (let g = 0; g < 30; g++) {
    const opts = [];
    for (const id of ids) {
      const d = G.DEF[id], c = G.cost(side, d), owned = side.placed.some(b => G.kin(b.def) === G.kin(d)); if (c > side.gold || G.usedUp(side, d) || !spot(side, d)) continue;
      const v = d.kind === 'spawner' ? power(d, 1) : (owned ? 0 : 60); // spawners by strength per gold, one of each aura
      opts.push([v / c * (0.9 + 0.2 * r()), () => { const p = spot(side, d); const b = G.place(st, 0, id, p[0], p[1], p[2]); if (b && G.needsPath(b, b.level)) G.choosePath(st, 0, b.uid, G.bestPath(st, 0, b)); }]); // a head start may bring it in at the path level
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
  for (const e of run.pool) if (e.roll) assert(goodRoll(e.id, e.roll) && e.roll.some(x => x), 'a kept roll');
  assert(new Set(run.relics).size === run.relics.length, 'relics unique');
  assert(Bag.valid(run, Bag.layoutOf(run)), 'every building has its place in the inventory');
  for (const k of ['hp', 'dmg', 'bought']) assert(Number.isFinite(run.tower[k]), 'tower NaN');
  for (const e of run.pool) { const d = Run.defFor(e); assert(d && d.faction === e.faction && d.element === e.element, 'defFor'); if (d.unit) assert(Number.isFinite(d.unit.hp + d.unit.dmg), 'unit NaN'); assert(Number.isInteger(e.head) && e.head >= 0 && e.up === undefined, 'head start, no old A/B upgrade'); }
}
const goodRoll = (id, roll) => Array.isArray(roll) && roll.length === 2 && roll.every(x => Math.abs(x) <= Run.RUN_CFG.rollMax && x % Run.RUN_CFG.rollStep === 0);
// drop registered variants, as a fresh page load would, so a reloaded run must register them again
function forgetVariants() { for (const id of Object.keys(G.DEF)) if (id.includes('#')) delete G.DEF[id]; }

const ends = {}, battlesDone = [], rounds = [], crowns = [], counts = { roomBuys: 0, midbossFights: 0, midbossPrizes: 0, campLife: 0, campHead: 0, campShop: 0, headBattles: 0, pathPicks: 0, copiesOffered: 0, enemyPaths: 0, dealsTaken: 0, startRerolls: 0, startBuys: 0, spawnerBlocks: 0, noRoom: 0, soldForRoom: 0, crownsLost: 0, picks: 0, upgradesPicked: 0, skips: 0, rerolls: 0, shopBuys: 0, shopSells: 0, relicsBought: 0, towerBuys: 0, retags: 0, eventUps: 0, upgradeNodes: 0, leaves: 0, eliteRelics: 0, variantBattles: 0, relicBattles: 0 };
const rarity = { win: [], elite: [] };
let wonRuns = 0, battleWins = 0, battleCount = 0, bossFights = 0;
// forced: no real battle (outcome is a coin flip weighted to winning), used to reach every ending quickly
function playRun(s, forced, tally) {
  let a = s * 7919 + 1; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  let run = Run.newRun(s * 31337);
  assert(run.phase === 'start-shop' && run.shop.start && !run.offer && run.crowns === Run.RUN_CFG.startCrowns && run.shop.rerolls === Run.RUN_CFG.startRerolls, 'start state');
  let steps = 0;
  while (run.phase !== 'over') {
    assert(++steps < 500, 'run stuck in ' + run.phase);
    // mid-run save/load every step, as the screens do with localStorage
    run = JSON.parse(JSON.stringify(run)); if (r() < 0.3) forgetVariants();
    checkRun(run);
    const o = run.offer;
    if (run.phase === 'start-shop') { // the starting shop: buy at random, sometimes reroll or stop early, then begin
      const sh = run.shop, C = Run.RUN_CFG;
      if (!sh.checked) { sh.checked = true;
        assert(sh.items.length === C.startStock && new Set(sh.items.map(x => x.id)).size === C.startStock && sh.items.every(x => x.kind === 'building' && x.price === C.price[G.DEF[x.id].rarity] && !x.sold), 'starting stock');
        assert(!Run.leave(run) && !Run.canStart(run) && !Run.shopSell(run, 'k1'), 'cannot begin with nothing bought'); }
      if (sh.rerolls && r() < 0.2) {
        const sold = sh.items.filter(x => x.sold).map(x => x.id).join(), old = sh.items.filter(x => !x.sold).map(x => x.id), c0 = run.crowns;
        if (Run.shopReroll(run)) { counts.startRerolls++;
          const now = run.shop.items.filter(x => !x.sold).map(x => x.id);
          assert(run.crowns === c0 && sold === run.shop.items.filter(x => x.sold).map(x => x.id).join() && now.length === old.length, 'start reroll is free, keeps what was sold');
          assert(old.filter(id => now.includes(id)).length <= 1, 'start reroll shows new buildings'); // the affordable spawner it may put back can be an old one
          assert(!Run.shopReroll(run), 'one free reroll'); continue; }
      }
      const can = sh.items.map((x, i) => i).filter(i => !Run.buyBlock(run, i));
      sh.items.forEach((x, i) => { if (Run.buyBlock(run, i) === 'spawner') { counts.spawnerBlocks++; assert(!G.DEF[x.id].unit && !Run.shopBuy(run, i), 'blocked buy refused'); } });
      if (can.length && !(Run.canStart(run) && r() < 0.1)) { const i = can[Math.floor(r() * can.length)], c0 = run.crowns, p = sh.items[i].price; assert(Run.shopBuy(run, i) && run.crowns === c0 - p && !Run.shopBuy(run, i), 'starting buy'); counts.startBuys++; continue; }
      if (run.crowns) counts.crownsLost++;
      assert(Run.leave(run) && run.phase === 'map' && run.crowns === 0 && !run.shop && run.pool.some(e => G.DEF[e.id].unit) && run.stats.crownsEarned === 0, 'begin: a spawner in hand, crowns gone'); continue;
    }
    if (run.phase === 'reward') {
      if (o.relics && o.relics.length) { // elite: pick 1 of the relics first; nothing else can be taken until then
        assert((o.kind === 'elite' || o.kind === 'midboss') && o.relics.length <= Run.RUN_CFG.eliteRelicChoices && new Set(o.relics).size === o.relics.length && o.relics.every(id => !run.relics.includes(id)), 'elite relic choices');
        assert(!Run.skip(run) && !(o.buildings.length && Run.pick(run, 'building', 0)), 'relic pick comes first');
        const n0 = run.relics.length, i = Math.floor(r() * o.relics.length), id = o.relics[i];
        assert(Run.pick(run, 'relic', i) && run.relics.length === n0 + 1 && run.relics.includes(id) && !run.offer.relics && run.phase === 'reward', 'pick relic'); counts.eliteRelics++; continue;
      }
      if (o.kind === 'loss') assert(o.buildings.every(id => G.DEF[id].rarity === 'Bronze') && !o.upgrades.length, 'loss offer is Bronze only');
      if (o.kind === 'midboss' && !o.counted) { o.counted = true; counts.midbossPrizes++; // the mid-run boss's prize: a relic (taken above), then a Gold building
        const left = D.BUILDINGS.filter(b => b.rarity === 'Gold').length;
        assert(o.buildings.every(id => G.DEF[id].rarity === 'Gold') && o.buildings.length === Math.min(Run.RUN_CFG.midboss.goldChoices, left) && !o.upgrades.length, 'mid-run boss prize is Gold buildings'); }
      if (o.kind === 'loss' && o.counterArmor) { // a counter to the armour that beat you, whenever one is left to offer (Evan: "Keep it blind")
        const best = Math.max(...Object.values(D.TYPE_TABLE).map(t => t[o.counterArmor])), ok = id => G.DEF[id].unit && D.TYPE_TABLE[G.DEF[id].unit.dt][o.counterArmor] === best;
        const left = D.BUILDINGS.some(b => b.rarity === 'Bronze' && ok(b.id));
        assert(!left || (o.counterId && o.buildings.includes(o.counterId) && ok(o.counterId)), 'loss offer has a counter'); counts.counters = (counts.counters || 0) + 1;
      }
      if (o.kind === 'elite') { rarity.elite.push(...o.buildings.map(id => G.DEF[id].rarity)); } else if (o.kind === 'win') rarity.win.push(...o.buildings.map(id => G.DEF[id].rarity));
      assert(new Set(o.buildings).size === o.buildings.length, 'no building twice in one offer');
      assert(o.rolls.length === o.buildings.length && o.buildings.every((id, i) => goodRoll(id, o.rolls[i])), 'every building on offer has its roll');
      if (o.buildings.some(id => run.pool.some(e => e.id === id))) counts.copiesOffered++;
      if (r() < 0.25 && run.crowns >= Math.min(o.rerollCost.buildings, o.rerollCost.upgrades)) {
        const before = run.crowns, which = o.upgrades.length && r() < 0.5 ? 'upgrades' : 'buildings', cost = o.rerollCost[which];
        if (Run.reroll(run, which)) { counts.rerolls++; assert(run.crowns === before - cost && run.offer.rerollCost[which] > cost, 'reroll cost rises'); continue; }
      }
      if (o.canSkip && (r() < 0.12 || (!o.buildings.length && !o.upgrades.length))) { assert(Run.skip(run), 'skip'); counts.skips++; continue; }
      if (o.upgrades.length && r() < 0.4) { // a head start for one pool building (it stacks)
        const i = Math.floor(r() * o.upgrades.length), e = Run.entry(run, o.upgrades[i]), h0 = Run.headOf(e);
        assert(Run.pick(run, 'upgrade', i) && Run.headOf(Run.entry(run, e.key)) === h0 + Run.RUN_CFG.headStep, 'pick head start'); counts.upgradesPicked++; continue;
      }
      if (o.buildings.length) {
        const i = Math.floor(r() * o.buildings.length), n0 = run.pool.length;
        if (Bag.spot(run, o.buildings[i])) { assert(Run.pick(run, 'building', i), 'pick building'); counts.picks++; continue; }
        counts.noRoom++; assert(!Run.pick(run, 'building', i) && run.pool.length === n0 && Run.needsRoom(run), 'no room: refused, nothing changed');
        if (run.pool.length > 3 && r() < 0.5) { const ok = run.pool.filter(x => Run.canSell(run, x.key)), e = ok[Math.floor(r() * ok.length)], v = Run.sellValue(run, e.key), c0 = run.crowns; assert(Run.shopSell(run, e.key) && run.crowns === c0 + v, 'sell to make room'); counts.soldForRoom++; continue; }
      }
      if (o.canSkip) { assert(Run.skip(run), 'skip without room'); counts.skips++; continue; }
      assert(Run.skip(run), 'skip empty offer'); counts.skips++; continue;
    }
    if (run.phase === 'map') {
      const opts = Run.reachable(run); assert(opts.length, 'no way on');
      assert(Run.travel(run, opts[Math.floor(r() * opts.length)]), 'travel'); continue;
    }
    if (run.phase === 'shop') {
      if (run.pool.length > 4 && r() < 0.5) { const ok = run.pool.filter(x => Run.canSell(run, x.key)), e = ok[Math.floor(r() * ok.length)], v = Run.sellValue(run, e.key), c0 = run.crowns; assert(Run.shopSell(run, e.key) && run.crowns === c0 + v, 'sell'); counts.shopSells++; }
      const cheap = run.shop.items.filter(x => x.cheap && !x.sold);
      if (run.shopsSeen === 1 && !run.shop.checked) { run.shop.checked = true; // first market: 2 cheap Bronze buildings and 1 cheap relic
        assert(cheap.filter(x => x.kind === 'building' && G.DEF[x.id].rarity === 'Bronze' && x.price === Run.RUN_CFG.firstShopCheap).length === 2 && cheap.filter(x => x.kind === 'relic' && x.price === Run.RUN_CFG.firstShopRelic).length === 1, 'first market deals');
        assert(cheap.filter(x => x.kind === 'relic').every(x => Run.RULE_RELICS.some(r => r.id === x.id)) || Run.RULE_RELICS.every(r => run.relics.includes(r.id)), 'first market cheap relic is a rule relic'); }
      else if (run.shopsSeen > 1) assert(!cheap.length, 'deals only in the first market');
      for (let i = 0; i < run.shop.items.length; i++) {
        const it = run.shop.items[i]; if (it.sold || it.price > run.crowns || r() < 0.35) continue;
        const wasCheap = it.cheap;
        if (Run.shopBuy(run, i)) { counts.shopBuys++; if (it.kind === 'relic') counts.relicsBought++; if (it.kind === 'tower') counts.towerBuys++; if (it.kind === 'room') counts.roomBuys++;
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
    if (run.phase === 'camp') { // the camp before the boss: a life back, a head start or a market
      assert(Run.reachable(run).length === 0 || Run.node(run, run.at).type === 'camp', 'at the camp');
      const op = Run.campOptions(run), lives0 = run.lives, k = r();
      assert(op.life === (run.lives < Run.RUN_CFG.lives) && op.head === (Run.upgradable(run).length > 0) && op.shop, 'camp options');
      if (op.life && k < 0.4) { assert(Run.campChoose(run, 'life') && run.lives === lives0 + 1 && run.phase === 'map', 'camp life'); counts.campLife++; }
      else if (op.head && k < 0.7) { const key = Run.upgradable(run)[0], h0 = Run.headOf(Run.entry(run, key)); assert(Run.campChoose(run, 'head', key) && Run.headOf(Run.entry(run, key)) === h0 + 1 && run.phase === 'map', 'camp head start'); counts.campHead++; }
      else { assert(Run.campChoose(run, 'shop') && run.phase === 'shop' && run.shop, 'camp market'); counts.campShop++; }
      if (!op.life) assert(!Run.campChoose(run, 'life'), 'no life past the max');
      continue;
    }
    if (run.phase === 'upgrade') {
      const ups = Run.upgradable(run);
      if (ups.length) { const key = ups[Math.floor(r() * ups.length)], h0 = Run.headOf(Run.entry(run, key)); assert(Run.upgradeNode(run, key) && Run.headOf(Run.entry(run, key)) === h0 + 1, 'Tempering Anvil head start'); counts.upgradeNodes++; }
      else { assert(Run.leave(run), 'leave upgrade'); counts.leaves++; }
      continue;
    }
    if (run.phase === 'loadout') {
      // the whole deck comes: spawners first, then the rest
      const keys = run.pool.slice().sort((x, y) => (Run.defFor(y).kind === 'spawner') - (Run.defFor(x).kind === 'spawner') || r() - 0.5).map(e => e.key);
      assert(!Run.battleSetup(run, []) && !Run.battleSetup(run, run.pool.map(e => e.key).concat(['k0'])) && !Run.battleSetup(run, [run.pool[0].key, run.pool[0].key]), 'bad loadouts refused');
      const setup = Run.battleSetup(run, keys); assert(setup, 'battle setup');
      if (setup.playerIds.some(id => id.includes('#'))) counts.variantBattles++;
      assert(new Set(setup.playerIds).size === keys.length, 'every copy is its own in battle');
      keys.map(k => Run.entry(run, k)).forEach((e, i) => assert((setup.opts.player.head[setup.playerIds[i]] || 0) === Run.headOf(e), 'head starts brought into battle'));
      if (Object.keys(setup.opts.player.head).length) counts.headBattles++;
      if (run.relics.length) counts.relicBattles++;
      const node = Run.node(run, run.at); if (node.type === 'boss' && !forced) bossFights++; if (node.type === 'midboss') counts.midbossFights++;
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
  if (reachedBoss) { assert(done >= 10 && done <= 12, 'battles in a completed run: ' + done); }
  else assert(run.result === 'lost' && run.lives === 0 && run.battles.lost >= Run.RUN_CFG.lives && run.battles.lost <= Run.RUN_CFG.lives + 2, 'lost out of lives') // a rest site can give lives back on the way;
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
for (const k of ['headBattles', 'pathPicks', 'enemyPaths', 'dealsTaken', 'startRerolls', 'startBuys', 'spawnerBlocks', 'crownsLost', 'picks', 'upgradesPicked', 'skips', 'rerolls', 'shopBuys', 'shopSells', 'relicsBought', 'towerBuys', 'roomBuys', 'retags', 'eventUps', 'upgradeNodes', 'eliteRelics', 'variantBattles', 'relicBattles']) assert(counts[k] > 0, 'never exercised: ' + k);
assert(ends['lost (out of lives)'] || ends['lost to the boss'], 'no lost run');
// forced-outcome runs: same driver and checks, battle set up but not fought, so every ending is reached
const fEnds = {}, fT = { ends: fEnds, bossDone: [] }, t1 = Date.now();
for (let s = 1; s <= 300; s++) playRun(100000 + s, true, fT);
console.log(`forced-outcome runs 300 in ${((Date.now() - t1) / 1000).toFixed(1)}s:`, Object.entries(fEnds).map(e => e.join(' ')).join(', '),
  `; battles when the boss was reached ${Math.min(...fT.bossDone)} to ${Math.max(...fT.bossDone)}`);
assert(fEnds['won (beat the boss)'] && fEnds['lost to the boss'] && fEnds['lost (out of lives)'], 'every ending reached');
for (const k of ['midbossFights', 'midbossPrizes', 'campLife', 'campHead', 'campShop']) assert(counts[k] > 0, 'never exercised: ' + k);
console.log(`mid-run boss fights ${counts.midbossFights}, prizes ${counts.midbossPrizes}; camp choices: life ${counts.campLife}, head start ${counts.campHead}, market ${counts.campShop}`);

// ---- 3. the two acts, step by step: the mid-run boss's prize and loss, and each of the camp's three choices ----
{
  const C = Run.RUN_CFG, golds = D.BUILDINGS.filter(b => b.rarity === 'Gold').map(b => b.id);
  const fresh = seed => { const run = Run.newRun(seed); for (let i = 0; i < 2; i++) for (let k = 0; k < run.shop.items.length; k++) Run.shopBuy(run, k); assert(Run.leave(run) && run.phase === 'map', 'begin'); return run; };
  // a save from the old starting draft opens the starting shop, on the same map
  { const old = Run.newRun(21), map = JSON.stringify(old.map); Object.assign(old, { phase: 'start-pick', crowns: 0, shop: null, pool: [{ key: 'k1', id: 'h_fire', head: 0, faction: 'Humans', element: 'Fire' }], offer: { kind: 'start', buildings: ['o_fire'] } });
    assert(Run.upgradeSave(old) && old.phase === 'start-shop' && !old.pool.length && !old.offer && old.crowns === Run.RUN_CFG.startCrowns && old.shop.items.length === Run.RUN_CFG.startStock && JSON.stringify(old.map) === map && !Run.upgradeSave(old), 'old draft save'); }
  const goTo = (run, type) => { const fs = run.map.floors, f = fs.findLastIndex(row => row[0].type === type); run.at = fs[f - 1][0].id; run.phase = 'map'; assert(Run.travel(run, fs[f][0].id), 'travel to ' + type); return fs[f][0]; };
  // a won mid-run boss: crowns, a pick of 3 relics first, then a pick of Gold buildings you don't own
  let run = fresh(11); goTo(run, 'midboss'); assert(run.phase === 'loadout' && Run.battleSetup(run, run.pool.map(e => e.key)).opts.enemy.rules, 'mid-run boss battle has its rule');
  const c0 = run.crowns, lives0 = run.lives; assert(Run.finishBattle(run, true) && run.phase === 'reward' && run.lives === lives0, 'mid-run boss won');
  let o = run.offer; assert(o.kind === 'midboss' && run.crowns === c0 + C.winCrowns + C.midboss.crowns && run.stats.midbossWon === 1, 'mid-run boss crowns');
  assert(o.relics.length === C.eliteRelicChoices && o.buildings.length === C.midboss.goldChoices && o.buildings.every(id => golds.includes(id)), 'relics then Gold buildings');
  assert(!Run.pick(run, 'building', 0) && !Run.skip(run), 'relic first');
  const rid = o.relics[1]; assert(Run.pick(run, 'relic', 1) && run.relics.includes(rid) && run.phase === 'reward', 'relic taken');
  const gid = o.buildings[2]; Bag.grow(run, 99); assert(Run.pick(run, 'building', 2) && run.pool.some(e => e.id === gid) && run.phase === 'map', 'Gold building taken');
  // owning every Gold building changes nothing: another copy of any of them can be the prize
  run = fresh(12); Bag.grow(run, 99); for (const id of golds) if (!run.pool.some(e => e.id === id)) run.pool.push({ key: 'k' + (run.nextKey++), id, head: 0, faction: G.DEF[id].faction, element: G.DEF[id].element });
  goTo(run, 'midboss'); Run.finishBattle(run, true); Run.pick(run, 'relic', 0); { const n = run.pool.length;
  assert(run.offer.buildings.length === C.midboss.goldChoices && Run.pick(run, 'building', 0) && run.pool.length === n + 1, 'a second copy of a Gold building'); }
  // a lost mid-run boss: a life and the normal loss pick, and the run goes on
  run = fresh(13); goTo(run, 'midboss'); assert(Run.finishBattle(run, false) && run.lives === C.lives - 1 && run.phase === 'reward' && run.offer.kind === 'loss' && !run.stats.midbossWon, 'mid-run boss lost');
  // the loss reward answers the enemy building that dealt the most damage (copies count as one), not the biggest crowd on the enemy's list
  { const b = (id, dmgDone) => ({ def: G.DEF[id], dmgDone }), at = id => G.DEF[id].unit.at, crowd = G.DEF.u_fire, ids = D.BUILDINGS.filter(x => x.unit).map(x => x.id);
    const heavy = ids.find(id => at(id) === 'Heavy'), light = ids.find(id => at(id) !== 'Heavy' && at(id) !== crowd.unit.at);
    const side = { placed: [b('u_fire', 90), b(heavy, 60), b(light, 100), b(heavy, 60), b(D.BUILDINGS.find(x => x.kind === 'aura').id, 0)] };
    assert(Run.beatArmor(side) === 'Heavy' && Run.beatArmor({ placed: [b('u_fire', 0)] }) === null && Run.beatArmor(null) === null, 'the armour that beat you');
    run = fresh(13); goTo(run, 'midboss'); Run.finishBattle(run, false, side); assert(run.offer.counterArmor === 'Heavy' && run.offer.buildings.includes(run.offer.counterId), 'loss reward counters what beat you'); }
  // the camp: a life back (never past the max), a head start (never past headMax), or a market; then the boss
  run = fresh(14); const camp = goTo(run, 'camp'); const boss = Run.node(run, camp.next[0]);
  assert(run.phase === 'camp' && Run.reachable(run).join() === String(boss.id) && boss.type === 'boss', 'camp leads to the boss');
  assert(!Run.campOptions(run).life && !Run.campChoose(run, 'life') && run.lives === C.lives, 'lives full: no life');
  run.lives = 1; assert(Run.campOptions(run).life && Run.campChoose(run, 'life') && run.lives === 2 && run.phase === 'map', 'a life back');
  run.phase = 'camp'; run.lives = C.lives - 1; Run.campChoose(run, 'life'); assert(run.lives === C.lives, 'life capped at the max');
  run.phase = 'camp'; const e0 = run.pool[0]; e0.head = C.headMax; assert(!Run.campChoose(run, 'head', e0.key) && run.phase === 'camp', 'head start past headMax refused');
  const e1 = run.pool[1]; e1.head = 0; assert(Run.campChoose(run, 'head', e1.key) && e1.head === C.headStep && run.phase === 'map', 'camp head start');
  run.phase = 'camp'; run.pool.forEach(e => { e.head = C.headMax; }); assert(!Run.campOptions(run).head && !Run.campChoose(run, 'head', e1.key), 'nothing left for a head start');
  run.crowns = 500; assert(Run.campChoose(run, 'shop') && run.phase === 'shop' && run.shop.items.length && Run.shopBuy(run, run.shop.items.findIndex(x => x.kind === 'tower')), 'camp market');
  assert(Run.leave(run) && run.phase === 'map' && Run.reachable(run).join() === String(boss.id), 'market leads on to the boss');
  run.phase = 'camp'; assert(Run.leave(run) && run.phase === 'map', 'leave the camp without choosing');
  assert(Run.travel(run, boss.id) && run.phase === 'loadout', 'on to the boss');
  console.log('mid-run boss prize and loss, and the camp\'s three choices, checked');
}

// ---- 4. a save or an Echo that holds a relic that has left the game (Kinship Rune) still loads and plays ----
{
  const run = Run.newRun(21); while (run.phase === 'start-pick') Run.pick(run, 'building', 0);
  run.relics = ['r_kinship', 'r_lone']; run.offer = { kind: 'elite', relics: ['r_fire', 'r_kinship', 'r_lattice'], buildings: ['h_fire'] };
  run.shop = { items: [{ kind: 'relic', id: 'r_kinship', price: 1, sold: true }, { kind: 'relic', id: 'r_fire', price: 1, sold: false }, { kind: 'tower', id: 'hp', price: 1, sold: false }] };
  Run.dropLostRelics(run);
  assert(run.relics.join() === 'r_lone' && run.offer.relics.join() === 'r_fire,r_lattice' && run.shop.items.map(x => x.id).join() === 'r_fire,hp', 'a lost relic is dropped');
  run.offer.relics = ['r_kinship']; Run.dropLostRelics(run); assert(run.offer.relics === null, 'an offer of only a lost relic is cleared');
  assert(!Run.RELICS.some(r => r.id === 'r_kinship'), 'Kinship Rune is not offered');
  const st = G.newBattle(['h_fire', 'h_earth'], G.rollEnemy(5), { player: { rules: { kinship: 1 } }, enemy: { rules: { kinship: 1 } } });
  G.place(st, 0, 'h_fire', 3, 2); G.startRound(st); while (st.phase === 'combat') G.tick(st, D.CFG.dt);
  assert(st.phase === 'build' || st.phase === 'over', 'an old rule on a side is ignored');
  console.log('a save or an Echo with a relic that has left the game loads');
}
console.log('all run invariants held');
