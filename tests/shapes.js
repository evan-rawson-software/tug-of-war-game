// Building shapes (Evan, 2026-12-21): every shape is one piece, turns come round, placing follows the tiles and not the box, and
// sets of six fit the board if you plan. Run: node tests/shapes.js
const D = require('../src/data.js'), G = require('../src/sim.js');
let n = 0; const check = (c, m) => { if (!c) { console.error('FAIL ' + m); process.exitCode = 1; } else n++; };
const W = D.CFG.gridW, H = D.CFG.gridH, key = c => c.map(p => p.join()).sort().join(';');
const DEF = G.DEF, ids = D.BUILDINGS.map(b => b.id);
for (const d of D.BUILDINGS) {
  check(d.shape.every(r => r.length === d.w && /^[#.]+$/.test(r)) && d.shape.length === d.h, d.id + ': rows are even and give w and h');
  const c = G.tiles(d, 0), seen = new Set([c[0].join()]), todo = [c[0]], has = new Set(c.map(p => p.join()));
  while (todo.length) { const [x, y] = todo.pop(); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = (x + a) + ',' + (y + b); if (has.has(k) && !seen.has(k)) { seen.add(k); todo.push([x + a, y + b]); } } }
  check(seen.size === c.length, d.id + ': one piece');
  check([1, 2, 4].includes(G.turns(d)), d.id + ': 1, 2 or 4 ways round');
  for (let t = 0; t < 4; t++) {
    const q = G.tiles(d, t), [w, h] = G.foot(d, t);
    check(q.length === c.length && Math.min(...q.map(p => p[0])) === 0 && Math.min(...q.map(p => p[1])) === 0 && Math.max(...q.map(p => p[0])) === w - 1 && Math.max(...q.map(p => p[1])) === h - 1, d.id + ': turn ' + t + ' fills its box');
    // a quarter turn clockwise takes (x, y) to (height - 1 - y, x)
    check(key(q.map(p => [h - 1 - p[1], p[0]])) === key(G.tiles(d, t + 1)), d.id + ': turn ' + t + ' leads to the next one');
  }
}
const battle = (loadout, open) => { const st = G.newBattle(loadout, G.rollEnemy(3)), s = st.sides[0]; s.gold = 1e6; if (open) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) s.unlocked[x + ',' + y] = true; return { st, s }; };
{ // the hole in the Moonwell is free, and what stands in it touches the Moonwell
  const { st, s } = battle(['e_light', 'de_earth', 'h_storm', 'd_storm'], true);
  const m = G.place(st, 0, 'e_light', 1, 1); check(m && Object.keys(s.cells).length === 8, 'the Moonwell covers 8 tiles');
  check(!G.place(st, 0, 'de_earth', 1, 1), 'not on top of a building');
  const g = G.place(st, 0, 'de_earth', 2, 2); check(g && G.neighbors(s, g).length === 1 && G.retriggered(s).includes(g), 'a Gargoyle Perch stands in its middle and is triggered again');
  const u = G.place(st, 0, 'h_storm', 4, 4, 2); check(u && u.rot === 2 && s.cells['4,4'] === u.uid && !s.cells['5,5'], 'the horseshoe turned half way round opens to the front');
  const rod = G.place(st, 0, 'd_storm', 5, 5); check(rod && G.auraTouch(s, rod).includes(u), 'a Lightning Rod fits in the horseshoe and touches it');
  const snap = JSON.parse(JSON.stringify(G.snapshot(s))), b2 = battle(['e_light', 'de_earth', 'h_storm', 'd_storm'], true);
  G.setBase(b2.st, 0, snap); check(JSON.stringify(b2.s.cells) === JSON.stringify(Object.assign({}, b2.s.cells)) && Object.keys(b2.s.cells).sort().join() === Object.keys(s.cells).sort().join() && JSON.stringify(G.snapshot(b2.s)) === JSON.stringify(snap), 'a recorded base comes back the same, turns included');
  const old = JSON.parse(JSON.stringify(snap)); old.b[2][3] = true; const b3 = battle(['e_light', 'de_earth', 'h_storm', 'd_storm'], true); G.setBase(b3.st, 0, old); check(b3.s.placed[2].rot === 1 && b3.s.placed[2].w === 2, 'an old save with true for turned still loads, as one turn');
  G.sell(st, 0, u.uid); check(!s.cells['4,4'] && G.canPlace(s, DEF.h_storm, 4, 4, 2), 'selling frees the tiles');
}
{ // the opening board: 5 by 5 in the middle, and shapes may not hang over its edge
  const { s } = battle(['de_frost']); check(G.canPlace(s, DEF.de_frost, 1, 1) && !G.canPlace(s, DEF.de_frost, 0, 1) && G.canPlace(s, DEF.de_frost, 1, 1, 1), 'the long gallery just fits the opening board, both ways');
}
{ // Surveyor's Stakes: 6 more tiles from the first round, and never past the whole board
  const n = r => { const st = G.newBattle(['h_fire'], G.rollEnemy(3), { player: { rules: r } }); return Object.keys(st.sides[0].unlocked).length; };
  check(n({ stakes: 1 }) === n({}) + D.CFG.stakesTiles && n({}) === 25, "Surveyor's Stakes opens more tiles");
}
// ---- the puzzle: random sets of six (picked as often as the draft and rewards offer each rarity), one of each ----
const bit = (x, y) => 1n << BigInt(y * W + x), open = r => { let m = 0n; D.START_CELLS.concat(D.UNLOCK_ORDER.slice(0, (r - 1) * D.CFG.unlockPerRound)).forEach(c => { m |= bit(c[0], c[1]); }); return m; };
const spots = {}; for (const id of ids) { spots[id] = []; for (let t = 0; t < G.turns(DEF[id]); t++) { const [w, h] = G.foot(DEF[id], t); for (let y = 0; y + h <= H; y++) for (let x = 0; x + w <= W; x++) { let m = 0n; G.tiles(DEF[id], t).forEach(c => { m |= bit(x + c[0], y + c[1]); }); spots[id].push(m); } } }
let sd = 7; const rnd = () => { sd = (Math.imul(sd, 1103515245) + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
const wt = { Bronze: 5, Silver: 2.2, Gold: 1 }, size = id => G.tiles(DEF[id], 0).length;
function pick() { const s = []; while (s.length < 6) { const left = ids.filter(i => !s.includes(i)); let t = rnd() * left.reduce((a, i) => a + wt[DEF[i].rarity], 0); s.push(left.find(i => (t -= wt[DEF[i].rarity]) <= 0) || left[0]); } return s.sort((a, b) => size(b) - size(a)); }
let left; const fits = (s, i, free) => { if (i === s.length) return true; if (left-- < 0) return false; for (const m of spots[s[i]]) if ((m & free) === m && fits(s, i + 1, free & ~m)) return true; return false; };
const N = +process.argv[2] || 300, by = {}; let never = 0;
for (let k = 0; k < N; k++) { const s = pick(); let r = 1; for (; r <= 9; r++) { left = 60000; if (fits(s, 0, open(r))) break; } if (r > 9) never++; else by[r] = (by[r] || 0) + 1; }
check(!never, 'every set of six fits once the board is open'); const early = [1, 2, 3, 4].reduce((a, r) => a + (by[r] || 0), 0);
check(early >= 0.9 * N, 'nine sets in ten fit by round 4');
console.log(n + ' checks; sets of six that fit, by the first round they do: ' + JSON.stringify(by));
