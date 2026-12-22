// The grid inventory's rules (src/bag.js): shapes turn, nothing overlaps or leaves the open tiles, buildings are only taken
// when they have a place, and old saves get one. Usage: node tests/bag.js
const D = require('../src/data.js'); require('../src/sim.js'); const Run = require('../src/run.js'); const Bag = require('../src/bag.js');
const assert = (c, m) => { if (!c) throw new Error(m); };
const C = Bag.CFG, key = t => t.join(',');

// ---- the order the tiles open in: every tile once, the start block first, each new one beside an open one ----
const o = Bag.order();
assert(o.length === C.w * C.h && new Set(o.map(key)).size === o.length, 'every tile opens once');
assert(o.slice(0, Bag.startOpen()).every(t => t[0] < C.start[0] && t[1] < C.start[1]), 'the start block opens first');
o.forEach((t, i) => { if (i) assert(o.slice(0, i).some(p => Math.abs(p[0] - t[0]) + Math.abs(p[1] - t[1]) === 1), 'tile ' + key(t) + ' opens beside an open one'); });

// ---- shapes: a cell list or w by h, turned clockwise ----
const T = { cells: [[0, 0], [1, 0], [2, 0], [1, 1], [1, 2]] };
assert(Bag.shape({ w: 2, h: 1 }).map(key).join(' ') === '0,0 1,0', 'w by h');
assert(Bag.turned(Bag.shape(T), 1).map(key).join(' ') === '2,0 0,1 1,1 2,1 2,2', 'a T turned clockwise points left');
assert(Bag.turned(Bag.shape(T), 4).join() === Bag.shape(T).join(), 'four turns are none');
assert(Bag.turns([[0, 0]]).length === 1 && Bag.turns(Bag.shape({ w: 4, h: 1 })).length === 2 && Bag.turns(Bag.shape(T)).length === 4, 'turns that differ');

// ---- taking, refusing, moving, selling: random shapes stand in for every building, so this holds whatever the roster looks like ----
let a = 12345; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
const was = D.BUILDINGS.map(b => [b, b.shape]);
const BITS = [[[0, 0]], [[0, 0], [0, 1]], [[0, 0], [1, 0], [2, 0]], [[0, 0], [0, 1], [1, 1]], [[0, 0], [1, 0], [2, 0], [0, 1], [2, 1]], T.cells, [[0, 0], [0, 1], [0, 2], [0, 3], [1, 3]],
  [[0, 0], [1, 0], [2, 0], [0, 1], [2, 1], [0, 2], [1, 2], [2, 2]], [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0]]];
let full = 0, moved = 0, packed = 0, tight = 0, stuck = 0, doors = 0;
for (let s = 1; s <= 400; s++) {
  D.BUILDINGS.forEach(b => { b.shape = BITS[Math.floor(r() * BITS.length)]; });
  let run = Run.newRun(s); run.phase = 'shop'; run.crowns = 1e6; run.bag.open = Bag.startOpen() + Math.floor(r() * 29);
  run.shop = { items: D.BUILDINGS.map(b => ({ kind: 'building', id: b.id, price: 10, sold: false })).sort(() => r() - 0.5) };
  for (let i = 0; i < run.shop.items.length; i++) {
    const id = run.shop.items[i].id, at = Bag.spot(run, id), n = run.pool.length, why = Run.buyBlock(run, i);
    assert((why === 'room') === !at && Run.shopBuy(run, i) === !!at && run.pool.length === n + (at ? 1 : 0), 'bought only with a place');
    if (!at) full++;
  }
  assert(Bag.valid(run, Bag.layoutOf(run)), 'whole layout');
  run = JSON.parse(JSON.stringify(run));
  // bad layouts change nothing
  const before = JSON.stringify(run.pool), l = Bag.layoutOf(run), k = run.pool[0].key, other = run.pool[1];
  for (const bad of [null, {}, Object.assign({}, l, { [k]: null }), Object.assign({}, l, { [k]: [0, 0] }), Object.assign({}, l, { [k]: [-1, 0, 0] }), Object.assign({}, l, { [k]: [0.5, 0, 0] }), Object.assign({}, l, { [k]: ['0', 0, 0] }), Object.assign({}, l, { [k]: [C.w - 1, C.h, 0] })])
    assert(!Run.arrange(run, bad) && JSON.stringify(run.pool) === before, 'bad layout refused');
  if (other) { const def = e => D.BUILDINGS.find(b => b.id === e.id), on = Bag.tilesAt(def(other), l[other.key]).map(key);
    if (Bag.tilesAt(def(run.pool[0]), l[other.key]).some(t => on.includes(key(t)))) assert(!Run.arrange(run, Object.assign({}, l, { [k]: l[other.key] })), 'no two in one place'); }
  // moving one, then selling one, frees its tiles
  Run.shopSell(run, k); const at = Bag.spot(run, run.shop.items.find(it => !run.pool.some(e => e.id === it.id)).id);
  if (at) { moved++; }
  // the player's own layout takes a building that has no place as things lie: pack finds one, then the buy sends it
  const left = run.shop.items.findIndex(it => !it.sold);
  if (left >= 0 && Run.buyBlock(run, left) === 'room') {
    const all = run.pool.map(e => D.BUILDINGS.find(b => b.id === e.id)).concat([D.BUILDINGS.find(b => b.id === run.shop.items[left].id)]), p = Bag.pack(all, run.bag.open);
    if (p) { packed++; const nl = {}; run.pool.forEach((e, i) => { nl[e.key] = p[i]; }); nl.new = p[p.length - 1]; const n = run.pool.length;
      const on = Bag.tilesAt(all[0], p[0]).map(key), clash = Bag.tilesAt(all[n], p[0]).some(t => on.includes(key(t)));
      if (clash) assert(!Run.shopBuy(run, left, Object.assign({}, nl, { new: p[0] })) && run.pool.length === n, 'a layout with an overlap buys nothing');
      assert(Run.shopBuy(run, left, nl) && run.pool.length === n + 1 && Bag.valid(run, Bag.layoutOf(run)), 'bought with the player\'s layout'); } else tight++;
  }
  // a save from before the grid
  const old = JSON.parse(JSON.stringify(run)); delete old.bag; old.pool.forEach(e => { delete e.at; }); Run.upgradeSave(old);
  assert(Bag.valid(old, Bag.layoutOf(old)) || old.bag.open === Bag.total(), 'an old save gets its places');
}
// ---- the starting shop: buying auras first, greedily, still leaves room for a first unit whatever the shapes and the reroll bring ----
for (let s = 1; s <= 300; s++) {
  D.BUILDINGS.forEach(b => { b.shape = BITS[Math.floor(r() * BITS.length)]; });
  const run = Run.newRun(5000 + s), unit = it => D.BUILDINGS.find(b => b.id === it.id).kind === 'spawner', sh = run.shop.items;
  run.crowns = 400; sh.forEach((it, i) => { if (i < 5) { it.id = D.BUILDINGS.filter(b => b.kind === 'aura' && !sh.some(x => x.id === b.id))[0]?.id || it.id; it.price = 40; } });
  for (let g = 0; g < 2; g++) { sh.forEach((it, i) => { if (!unit(it) && r() < 0.8) Run.shopBuy(run, i); }); if (!g) Run.shopReroll(run); }
  if (run.pool.some(unit)) continue; doors++;
  const i = sh.findIndex(it => !it.sold && unit(it) && it.price <= run.crowns);
  assert(i >= 0 && Bag.spot(run, sh[i].id) && Run.shopBuy(run, i) && Run.canStart(run), 'the first unit has a place');
}
was.forEach(([b, sh]) => { if (sh === undefined) delete b.shape; else b.shape = sh; });

// ---- selling: any time between battles, never the last building nor the last unit building ----
{
  const run = Run.newRun(7); run.phase = 'shop'; run.crowns = 1e6;
  run.shop = { items: D.BUILDINGS.map(b => ({ kind: 'building', id: b.id, price: 10, sold: false })) };
  for (let i = 0; i < run.shop.items.length; i++) Run.shopBuy(run, i);
  const out = D.BUILDINGS.filter(b => !run.pool.some(e => e.id === b.id)).map(b => b.id);
  run.shop = null; run.phase = 'reward'; run.offer = { kind: 'win', buildings: out.slice(0, 3), upgrades: [], canSkip: true, skipValue: 15 };
  assert(Run.needsRoom(run) && Run.canSell(run), 'can sell to make room');
  run.offer.upgrades = run.pool.map(e => e.key);
  const unit = e => D.BUILDINGS.find(b => b.id === e.id).kind === 'spawner';
  for (const phase of ['map', 'shop', 'event', 'upgrade', 'camp', 'reward']) { run.phase = phase; assert(Run.canSell(run), 'can sell on ' + phase); }
  for (const phase of ['start-shop', 'loadout', 'over']) { run.phase = phase; assert(!Run.canSell(run) && !Run.shopSell(run, run.pool[0].key), 'no selling on ' + phase); }
  run.phase = 'reward';
  for (const e of run.pool.filter(unit).slice(1)) assert(Run.shopSell(run, e.key) && !run.offer.upgrades.includes(e.key), 'sold, and out of the head starts on offer');
  assert(run.pool.length > 1 && !Run.shopSell(run, run.pool.find(unit).key), 'the last unit building stays');
  for (const e of run.pool.filter(x => !unit(x))) assert(Run.shopSell(run, e.key), 'the others sell');
  assert(run.pool.length === 1 && !Run.canSell(run), 'never the last building');
}
// ---- more room is bought at markets: a buy opens tiles, costs more each time and stays for sale until the whole grid is open ----
{
  const run = Run.newRun(9), n0 = run.bag.open; assert(n0 === Bag.startOpen(), 'opens at the start block');
  const f = run.map.floors[0][0]; f.type = 'shop'; run.phase = 'map'; run.shop = null; assert(Run.travel(run, f.id) && run.phase === 'shop', 'a market');
  const i = run.shop.items.findIndex(x => x.kind === 'room'), it = run.shop.items[i], C = Bag.CFG; run.crowns = 0;
  assert(it && it.amount === C.tiles && it.price === C.price && Run.buyBlock(run, i) === 'crowns' && !Run.shopBuy(run, i), 'room for sale, for crowns');
  run.crowns = 1e5;
  for (let n = 0; run.bag.open < Bag.total(); n++) {
    if (n && n % C.perShop === 0) { assert(it.sold && !Run.shopBuy(run, i), 'only ' + C.perShop + ' a market'); it.sold = false; it.left = C.perShop; it.price = Bag.roomPrice(run); } // the next market
    const open = run.bag.open, c = run.crowns, p = it.price; assert(!it.sold && p === C.price + n * C.priceStep, 'price ' + p);
    assert(Run.shopBuy(run, i) && run.crowns === c - p && run.bag.open === Math.min(Bag.total(), open + C.tiles), 'opened tiles');
  }
  assert(it.sold && Run.buyBlock(run, i) === 'sold' && !Run.shopBuy(run, i), 'nothing left to open'); Run.leave(run);
  run.phase = 'map'; run.at = -1; const g = run.map.floors[0][1]; g.type = 'shop'; run.at = null; run.visited = [];
  if (Run.reachable(run).includes(g.id)) { Run.travel(run, g.id); assert(!run.shop.items.some(x => x.kind === 'room'), 'no room for sale once the grid is open'); }
  // winning opens nothing by itself (Evan, 2026-12-22: "Buy it at markets")
  const w = Run.newRun(4); for (let k = 0; k < w.shop.items.length; k++) Run.shopBuy(w, k); Run.leave(w);
  const b = w.map.floors[0].find(n => n.enemy); w.phase = 'loadout'; w.at = b.id; w.visited.push(b.id); const was0 = w.bag.open; assert(Run.finishBattle(w, true) && w.bag.open === was0, 'a win opens no room');
}
// ---- never stuck: with a full inventory every kind of reward can still be left, and the first building always fits ----
{
  const kinds = ['win', 'elite', 'midboss', 'loss'];
  for (let s = 1; s <= 40; s++) for (const kind of kinds) {
    const run = Run.newRun(s); run.crowns = 1e6; run.shop.items = D.BUILDINGS.map(b => ({ kind: 'building', id: b.id, price: 10, sold: false }));
    for (let i = 0; i < run.shop.items.length; i++) Run.shopBuy(run, i);
    const n = run.map.floors[0].find(x => x.enemy); if (!n) continue;
    n.type = kind === 'loss' ? 'battle' : kind === 'win' ? 'battle' : kind; run.shop = null; run.phase = 'loadout'; run.at = n.id; run.visited.push(n.id);
    assert(Run.finishBattle(run, kind !== 'loss') && run.phase === 'reward', 'a reward');
    if (run.offer.relics && run.offer.relics.length) assert(Run.pick(run, 'relic', 0), 'the relic needs no room');
    if (Run.needsRoom(run)) { stuck++; assert(Run.canSell(run), 'can sell'); }
    assert(Run.skip(run) && run.phase === 'map', 'can always skip: ' + kind);
  }
  assert(stuck > 40, 'full inventories met');
}
console.log('left ' + stuck + ' rewards with no room; the starting shop never closed the door on a first unit in ' + doors + ' greedy tries');
console.log('inventory rules hold: refused for room ' + full + ' times, room after a sale ' + moved + ', rearranged to fit ' + packed + ', could not be made to fit ' + tight);
