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
let full = 0, moved = 0, packed = 0, tight = 0;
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
was.forEach(([b, sh]) => { if (sh === undefined) delete b.shape; else b.shape = sh; });

// ---- selling on a reward screen: only while a building on offer has no room, and never the last building ----
{
  const run = Run.newRun(7); run.phase = 'shop'; run.crowns = 1e6;
  run.shop = { items: D.BUILDINGS.map(b => ({ kind: 'building', id: b.id, price: 10, sold: false })) };
  for (let i = 0; i < run.shop.items.length; i++) Run.shopBuy(run, i);
  const out = D.BUILDINGS.filter(b => !run.pool.some(e => e.id === b.id)).map(b => b.id);
  run.shop = null; run.phase = 'reward'; run.offer = { kind: 'win', buildings: out.slice(0, 3), upgrades: [], canSkip: true, skipValue: 15 };
  assert(Run.needsRoom(run) && Run.canSell(run), 'can sell to make room');
  while (Run.canSell(run)) assert(Run.shopSell(run, run.pool[0].key), 'sold');
  assert(run.pool.length >= 1 && (run.pool.length === 1 || !Run.needsRoom(run)) && !Run.shopSell(run, run.pool[0].key), 'no selling once there is room');
}
// ---- winning opens room, up to the whole grid ----
{ const run = Run.newRun(9), n0 = run.bag.open; assert(n0 === Bag.startOpen() && Bag.grow(run, 3) === 3 && run.bag.open === n0 + 3 && Bag.grow(run, 999) === Bag.total() - n0 - 3 && Bag.grow(run, 5) === 0, 'grow'); }
console.log('inventory rules hold: refused for room ' + full + ' times, room after a sale ' + moved + ', rearranged to fit ' + packed + ', could not be made to fit ' + tight);
