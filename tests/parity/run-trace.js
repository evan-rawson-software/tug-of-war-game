// Plays N scripted runs through the browser demo's run layer (src/run.js) and prints a fingerprint after every step.
// godot/tests/run_parity_trace.gd does the same with the Godot port; tests/parity/run-compare.sh diffs them.
// Battles are not fought here (tests/parity/compare.sh covers them): a seeded coin decides each battle.
// Usage: node tests/parity/run-trace.js [first seed] [count] [--show seed step]
const R = require('../../src/run.js'), B = require('../../src/bag.js');
const hexOf = v => { const b = Buffer.alloc(8); b.writeDoubleLE(+v); return b.toString('hex'); };
// a canonical text of any JSON value: keys sorted, whole numbers as integers, other numbers as their exact bits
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
function step(run, r, out) {
  const o = run.offer;
  if (run.phase === 'reward') {
    if (o.relics && o.relics.length) return R.pick(run, 'relic', ri(r, o.relics.length));
    const x = r();
    if (x < 0.15 && R.reroll(run, 'buildings')) return true;
    if (x < 0.2 && R.reroll(run, 'upgrades')) return true;
    if (x < 0.3 && o.canSkip) return R.skip(run);
    if (x < 0.55 && o.upgrades && o.upgrades.length && R.pick(run, 'upgrade', ri(r, o.upgrades.length))) return true;
    if (o.buildings.length && R.pick(run, 'building', ri(r, o.buildings.length))) return true;
    return o.canSkip ? R.skip(run) : R.pick(run, 'building', 0);
  }
  if (run.phase === 'map') {
    if (run.pool.length) { // move a building about in the inventory: most tries don't fit
      const l = B.layoutOf(run); l[run.pool[ri(r, run.pool.length)].key] = [ri(r, 9) - 1, ri(r, 7) - 1, ri(r, 4)]; out.push('move ' + (R.arrange(run, l) ? 1 : 0));
    }
    const nx = R.reachable(run); return R.travel(run, nx[ri(r, nx.length)]); }
  if (run.phase === 'loadout') {
    out.push('beat ' + R.beatArmor({ placed: R.node(run, run.at).enemy.pool.map(id => ({ def: require('../../src/data.js').BUILDINGS.find(b => b.id === id), dmgDone: ri(r, 400) })) })); // a made-up battle's losing armor
    const keys = run.pool.map(e => e.key); for (let i = keys.length - 1; i > 0; i--) { const j = ri(r, i + 1); const t = keys[i]; keys[i] = keys[j]; keys[j] = t; }
    const s = R.battleSetup(run, keys.slice(0, 1 + ri(r, keys.length))); out.push('setup ' + fnv(canon(s)));
    return R.finishBattle(run, r() < 0.62);
  }
  if (run.phase === 'start-shop') { // the starting shop: a few buys (some refused), maybe the free reroll, then begin
    const x = r();
    if (x < 0.15 && R.shopReroll(run)) return true;
    if (x < 0.2 && R.leave(run)) return true;
    for (let k = 0; k < 4; k++) if (R.shopBuy(run, ri(r, run.shop.items.length))) return true;
    for (let i = 0; i < run.shop.items.length; i++) if (R.shopBuy(run, i)) return true;
    return R.leave(run);
  }
  if (run.phase === 'shop') {
    for (let k = 0; k < 3; k++) R.shopBuy(run, ri(r, run.shop.items.length));
    if (r() < 0.2 && run.pool.length) R.shopSell(run, run.pool[ri(r, run.pool.length)].key);
    return R.leave(run);
  }
  if (run.phase === 'event') {
    const ev = run.event;
    for (let k = 0; k < 4; k++) {
      const key = ev.keys[ri(r, ev.keys.length)], tag = ev.tags ? ev.tags[ri(r, ev.tags.length)] : null;
      if (R.eventChoose(run, { key, tag })) return true;
    }
    return R.leave(run);
  }
  if (run.phase === 'camp') {
    const x = r(), u = R.upgradable(run);
    if (x < 0.33 && R.campChoose(run, 'life')) return true;
    if (x < 0.66 && u.length && R.campChoose(run, 'head', u[ri(r, u.length)])) return true;
    return R.campChoose(run, 'shop');
  }
  if (run.phase === 'upgrade') { const u = R.upgradable(run); if (u.length && R.upgradeNode(run, u[ri(r, u.length)])) return true; return R.leave(run); }
  return false;
}
const args = process.argv.slice(2), first = +(args[0] || 1), count = +(args[1] || 20);
const show = args.indexOf('--show') >= 0 ? [+args[args.indexOf('--show') + 1], +args[args.indexOf('--show') + 2]] : null;
const lines = [];
for (let seed = first; seed < first + count; seed++) {
  const run = R.newRun(seed * 1000003), r = lcg(seed);
  lines.push(seed + ' 0 ' + fnv(canon(run)));
  for (let n = 1; n <= 300 && run.phase !== 'over'; n++) {
    const out = []; const ok = step(run, r, out);
    lines.push(seed + ' ' + n + ' ' + run.phase + ' ' + (ok ? 1 : 0) + ' ' + out.join(' ') + ' ' + fnv(canon(run)));
    if (show && show[0] === seed && show[1] === n) console.log(canon(run));
    if (!ok && run.phase !== 'over') break;
  }
  lines.push(seed + ' end ' + run.result + ' ' + run.battles.won + '-' + run.battles.lost);
}
if (!show) console.log(lines.join('\n'));
