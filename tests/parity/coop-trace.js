// Plays N scripted co-op runs (2, 3 and 4 players) through the browser demo's co-op layer (src/coop.js) and prints a
// fingerprint after every step. godot/tests/coop_parity_trace.gd does the same with the Godot port; tests/parity/coop-compare.sh
// diffs them. Battles are not fought here (tests/parity/compare.sh covers them): a seeded coin decides each battle.
// Each step one player (picked by a seeded coin) takes an action through Coop.act, sometimes one that should be refused;
// now and then a guest leaves (Coop.setAway) and their part plays on by itself.
// Usage: node tests/parity/coop-trace.js [first seed] [count] [--show seed step]
const D = require('../../src/data.js');
const C = require('../../src/coop.js');
const R = require('../../src/run.js');
const hexOf = v => { const b = Buffer.alloc(8); b.writeDoubleLE(+v); return b.toString('hex'); };
function canon(v) {
  if (v === null || v === undefined) return 'null';
  if (typeof v === 'boolean') return v ? 'true' : 'false';
  if (typeof v === 'number') return Number.isInteger(v) ? String(v) : 'f' + hexOf(v);
  if (typeof v === 'string') return JSON.stringify(v);
  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
  return '{' + Object.keys(v).filter(k => v[k] !== undefined && v[k] !== null).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}';
}
function fnv(s) { let h = 0x811c9dc5 >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h.toString(16); }
function lcg(seed) { let a = (seed * 7777) >>> 0; return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; }
const ri = (r, n) => Math.floor(r() * n);
// the co-op state with each run's links to the shared map, tower and visited list written as "@" (and checked to be links)
function canonCoop(c) {
  const runs = c.runs.map(r => Object.assign({}, r, { map: r.map === c.map ? '@' : r.map, tower: r.tower === c.tower ? '@' : r.tower, visited: r.visited === c.visited ? '@' : r.visited }));
  return canon(Object.assign({}, c, { runs, map: '@map' })); // the shared map is hashed at the start and the end of the run
}
function canonViews(c) {
  const out = [];
  for (let p = 0; p < c.n; p++) { const v = C.view(c, p); out.push(canon(v.coop) + '|' + v.lives + '|' + v.at + '|' + v.result + '|' + (v.map === c.map ? '@' : 'x')); }
  return out.join(';');
}
function act(c, p, name, args, out) { const ok = C.act(c, p, name, args); out.push(p + ':' + name + '=' + (ok ? 1 : 0)); return ok; }
const shuffled = (r, a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = ri(r, i + 1); const t = a[i]; a[i] = a[j]; a[j] = t; } return a; };
function step(c, r, out) {
  if (c.phase === 'battle') {
    const s = C.battleSetup(c); out.push('setup ' + fnv(canon(s)));
    const st = { sides: [] }; for (let k = 0; k < c.n; k++) st.sides.push(null, { placed: R.node(c.runs[0], c.at).enemy.pool.map(id => ({ def: D.BUILDINGS.find(b => b.id === id), dmgDone: ri(r, 400) })) }); // a made-up battle for the loss rewards to read
    const ok = C.finishBattle(c, r() < 0.66, st); out.push('finish=' + (ok ? 1 : 0)); return ok;
  }
  // now and then a guest leaves (at most two of them, never the host)
  if (r() < 0.006) { const p = 1 + ri(r, c.n - 1); if (c.away.filter(Boolean).length < 2) { const ok = C.setAway(c, p, true); out.push(p + ':away=' + (ok ? 1 : 0)); return true; } }
  const here = []; for (let p = 0; p < c.n; p++) if (!c.away[p]) here.push(p);
  const p = here[ri(r, here.length)], run = c.runs[p], o = run.offer;
  // sometimes an action that should be refused at this point
  const x0 = r();
  if (x0 < 0.03) return act(c, p, ['vote', 'ready', 'unready', 'pick', 'leave', 'shopBuy', 'bogus'][ri(r, 7)], [ri(r, 5)], out) || true;
  if (c.phase === 'loadout') {
    if (c.ready[p] && r() < 0.15) return act(c, p, 'unready', [], out);
    if (c.ready[p]) return act(c, p, 'vote', [0], out) || true; // waiting: a refused action
    const keys = shuffled(r, run.pool.map(e => e.key)).slice(0, 6);
    if (r() < 0.05) keys.push(keys[0]); // a duplicate: refused
    return act(c, p, 'ready', [keys], out) || true;
  }
  if (c.phase !== 'prep' && c.phase !== 'vote') return false;
  const ph = run.phase;
  if (ph === 'reward') {
    if (o.relics && o.relics.length) return act(c, p, 'pick', ['relic', ri(r, o.relics.length)], out);
    const x = r();
    if (x < 0.15 && act(c, p, 'reroll', ['buildings'], out)) return true;
    if (x < 0.2 && act(c, p, 'reroll', ['upgrades'], out)) return true;
    if (x < 0.3 && o.canSkip) return act(c, p, 'skip', [], out);
    if (x < 0.55 && o.upgrades && o.upgrades.length && act(c, p, 'pick', ['upgrade', ri(r, o.upgrades.length)], out)) return true;
    if (o.buildings.length && act(c, p, 'pick', ['building', ri(r, o.buildings.length)], out)) return true;
    return o.canSkip ? act(c, p, 'skip', [], out) : act(c, p, 'pick', ['building', 0], out);
  }
  if (ph === 'map') {
    const nx = C.reachable(c);
    if (c.votes[p] != null && r() < 0.2) return act(c, p, 'unvote', [], out);
    return act(c, p, 'vote', [nx[ri(r, nx.length)]], out);
  }
  if (ph === 'start-shop') {
    const x = r();
    if (x < 0.15 && act(c, p, 'shopReroll', [], out)) return true;
    if (x < 0.8) return act(c, p, 'shopBuy', [ri(r, run.shop.items.length)], out) || true;
    return act(c, p, 'leave', [], out) || true; // refused until there is a spawner
  }
  if (ph === 'shop') {
    const x = r();
    if (x < 0.55) return act(c, p, 'shopBuy', [ri(r, run.shop.items.length)], out) || true;
    if (x < 0.65 && run.pool.length) return act(c, p, 'shopSell', [run.pool[ri(r, run.pool.length)].key], out) || true;
    return act(c, p, 'leave', [], out);
  }
  if (ph === 'event') {
    const ev = run.event;
    for (let k = 0; k < 4; k++) {
      const key = ev.keys[ri(r, ev.keys.length)], tag = ev.tags ? ev.tags[ri(r, ev.tags.length)] : null;
      if (act(c, p, 'eventChoose', [{ key, tag }], out)) return true;
    }
    return act(c, p, 'leave', [], out);
  }
  if (ph === 'camp') {
    const x = r(), u = R.upgradable(run);
    if (x < 0.4 && act(c, p, 'campChoose', ['life'], out)) return true;
    if (x < 0.7 && u.length && act(c, p, 'campChoose', ['head', u[ri(r, u.length)]], out)) return true;
    if (x < 0.85) return act(c, p, 'campChoose', ['shop'], out);
    return act(c, p, 'leave', [], out);
  }
  if (ph === 'upgrade') { const u = R.upgradable(run); if (u.length && act(c, p, 'upgradeNode', [u[ri(r, u.length)]], out)) return true; return act(c, p, 'leave', [], out); }
  return false;
}
const args = process.argv.slice(2), first = +(args[0] || 1), count = +(args[1] || 20);
const show = args.indexOf('--show') >= 0 ? [+args[args.indexOf('--show') + 1], +args[args.indexOf('--show') + 2]] : null;
const lines = [];
for (let seed = first; seed < first + count; seed++) {
  const n = 2 + seed % 3, names = ['Ash', ' Bryn ', '', 'Dov the Very Long Named'].slice(0, n);
  const c = C.newCoop(seed * 1000003, names), r = lcg(seed);
  lines.push(seed + ' map ' + fnv(canon(c.map)));
  lines.push(seed + ' 0 ' + n + ' ' + fnv(canonCoop(c)) + ' ' + fnv(canonViews(c)));
  let idle = 0;
  for (let k = 1; k <= 3000 && c.phase !== 'over'; k++) {
    const out = []; const ok = step(c, r, out);
    lines.push(seed + ' ' + k + ' ' + c.phase + ' ' + (ok ? 1 : 0) + ' ' + out.join(' ') + ' ' + fnv(canonCoop(c)) + ' ' + fnv(canonViews(c)));
    if (show && show[0] === seed && show[1] === k) console.log(canonCoop(c));
    idle = ok ? 0 : idle + 1; if (idle > 50) break;
  }
  lines.push(seed + ' map ' + fnv(canon(c.map)));
  lines.push(seed + ' end ' + c.result + ' ' + c.battles.won + '-' + c.battles.lost + ' battle ' + c.battle);
}
if (!show) console.log(lines.join('\n'));
