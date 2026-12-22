// Building shapes on the build screen (Evan, 2026-12-21): turning goes through every way round, a tap puts one of the shape's own tiles
// on the tapped tile, and tiles, names, the ghost and picking follow the shape and not the box around it. The flat grid in jsdom.
// Needs jsdom, like ui-smoke.js:  JSDOM_PATH=/home/claude/scratch/node_modules/jsdom node tests/shapes-ui.js
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require(process.env.JSDOM_PATH || '/home/claude/scratch/node_modules/jsdom');
const SRC = path.join(__dirname, '..', 'src'), errors = []; let n = 0;
const check = (c, m) => { if (c) n++; else { console.error('FAIL ' + m); process.exitCode = 1; } };
const vc = new VirtualConsole(); vc.on('error', (...a) => errors.push(a.join(' '))); vc.on('jsdomError', e => { if (!/Not implemented: HTMLCanvasElement/.test(e.message)) errors.push(e.stack || e.message); });
const html = fs.readFileSync(path.join(SRC, 'index.html'), 'utf8').replace(/<script src="([^"]+)"><\/script>/g, (m, f) => '<script>' + fs.readFileSync(path.join(SRC, f), 'utf8').replace(/<\/script>/g, '<\\/script>') + '</script>');
const w = new JSDOM(html, { url: 'https://tug-of-war.test/?skipintro', runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc, beforeParse(win) {
  const ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : (k === 'measureText' ? () => ({ width: 10 }) : () => {}), set: (t, k, v) => { t[k] = v; return true; } });
  win.HTMLCanvasElement.prototype.getContext = () => ctx; win.HTMLCanvasElement.prototype.toDataURL = () => 'data:,'; win.scrollTo = () => {};
} }).window, d = w.document, $ = id => d.getElementById(id), G = w.Game, W = G.CFG.gridW, H = G.CFG.gridH;
const start = (ids, gold = 1e5, open = true) => { w.__battle.start(ids, G.rollEnemy(3), {}, () => {}); const st = w.__demo.st, s = st.sides[0]; s.gold = gold; if (open) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) s.unlocked[x + ',' + y] = true;
  $('menu').children[0].click(); if ($('menu').children[0].getAttribute('aria-pressed') !== 'true') $('menu').children[0].click(); return { st, s }; };
const card = id => { const c = [...$('menu').children].find(x => x.dataset.id === id); if (c.getAttribute('aria-pressed') !== 'true') c.click(); };
const cell = (x, y) => $('grid').children[y * W + x], turnBtn = () => [...$('strip').querySelectorAll('button')].find(b => /Turn/.test(b.textContent)), R = () => d.body.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'r', bubbles: true }));
const hover = (x, y) => { const e = new w.Event('pointerenter'); e.pointerType = 'mouse'; cell(x, y).onpointerenter(e); return [...$('grid').children].map((c, i) => /gh(ok|no)/.test(c.className) ? (i % W) + ',' + Math.floor(i / W) : '').filter(Boolean).sort().join(' '); };
const last = s => s.placed[s.placed.length - 1], tilesOf = b => G.tilesOf(b).map(String).sort().join(' ');

{ // turning: four ways, two ways, none; the button and the R key
  start(['de_storm', 'u_storm', 'de_earth']); const says = [];
  for (let i = 0; i < 5; i++) { says.push(turnBtn().getAttribute('aria-label').match(/way (\d) of (\d)/).slice(1).join('/')); if (i % 2) R(); else turnBtn().click(); }
  check(says.join(' ') === '1/4 2/4 3/4 4/4 1/4', 'Turn and R go through all four ways and round again: ' + says);
  card('u_storm'); R(); check(/way 2 of 2/.test(turnBtn().getAttribute('aria-label')), 'a straight row has two ways'); R(); check(/way 1 of 2/.test(turnBtn().getAttribute('aria-label')), 'and comes back');
  card('de_earth'); check(!turnBtn(), 'no Turn for a building that looks the same every way'); R();
}
for (const id of ['e_light', 'de_storm', 'h_storm', 'u_shadow', 'e_earth']) for (let t = 0; t < G.turns(G.DEF[id]); t++) { // the ghost shows exactly where a tap places it, with a tile of the shape under the pointer
  const { s } = start([id]); for (let i = 0; i < t; i++) turnBtn().click();
  const at = [[3, 3], [1, 1], [5, 5], [5, 1]][t], ghost = hover(...at); cell(...at).click(); const b = last(s);
  check(b && b.rot === t && tilesOf(b) === ghost && ghost.split(' ').includes(at.join()), id + ' turned ' + t + ': the ghost, the tap and the building agree');
}
{ // a notch and a hole are free ground, whoever stands in them is who a tap picks, and names stand on real tiles
  const { s } = start(['e_light', 'de_earth', 'o_storm', 'de_storm']); cell(1, 0).click(); const m = last(s); check(m.x === 0 && m.y === 0, 'the Moonwell goes in the corner');
  card('de_earth'); check(cell(1, 1).classList.contains('ok') && !cell(1, 0).classList.contains('ok'), 'its hole is marked as free'); cell(1, 1).click(); check(last(s).def.id === 'de_earth' && s.cells['1,1'] === last(s).uid, 'a Gargoyle Perch goes in the hole');
  cell(1, 1).click(); check(/Gargoyle Perch/.test($('strip').textContent) && cell(1, 1).classList.contains('sel') && !cell(1, 0).classList.contains('sel'), 'a tap in the hole picks the Perch'); cell(2, 1).click(); check(/Moonwell/.test($('strip').textContent), 'and a tap on the ring the Moonwell');
  card('de_storm'); turnBtn().click(); turnBtn().click(); cell(4, 4).click(); const b = last(s), names = [...$('grid').children].filter(c => /Tempest/.test(c.innerHTML) && c.querySelector('b'));
  check(b.def.id === 'de_storm' && names.length === 1 && names[0] === cell(...G.tilesOf(b)[0]), 'its name is written once, on a tile of its own');
}
{ // what fits: hints look at every way round, and name the biggest building left
  const gal = w.Run.battleDefs([1, 2, 3, 4, 5].map(() => { const g = G.DEF.de_frost; return { id: g.id, faction: g.faction, element: g.element }; })).map(x => x.id); // five copies
  const { s } = start(gal.concat('e_light', 'de_earth'), 1e5, false); check(/Leave room for Moonwell/.test($('strip').textContent), 'the biggest building left is named');
  card('e_light'); check(!/Leave room/.test($('strip').textContent), 'nothing to say while it is the one in hand');
  [2, 3, 4, 5].forEach((y, i) => { card(gal[i]); cell(3, y).click(); }); card(gal[4]); check(s.placed.length === 4 && /Turn|turn it|No room/.test($('strip').textContent), 'four galleries across');
  for (const p of s.placed.splice(0)) for (const k in s.cells) if (s.cells[k] === p.uid) delete s.cells[k]; for (let y = 0; y < H; y++) for (let x = 2; x < W; x++) s.cells[x + ',' + y] = 999; // only one column is left
  card('de_earth'); card(gal[0]); check(/doesn't fit this way. Tap Turn/.test($('strip').textContent), 'a column is free: it fits turned'); turnBtn().click(); check(/Tap a highlighted tile/.test($('strip').textContent), 'and after Turn it does');
}
for (const def of w.DATA.BUILDINGS) check(/polygon/.test(w.Cards.flatPreview(def)) && !/NaN|undefined/.test(w.Cards.flatPreview(def)), def.id + ': the flat picture draws');
check(w.Cards.cellsOf(G.DEF.de_storm, 3).map(String).sort().join() === G.tiles(G.DEF.de_storm, 3).map(String).sort().join() && w.Cards.cellsOf(G.DEF.h_fire, true).map(String).sort().join() === G.tiles(G.DEF.h_fire, 1).map(String).sort().join(), 'the card\'s outline turns the way the rules do');
check(!errors.length, 'no page errors: ' + errors.slice(0, 2).join('\n')); console.log(n + ' checks of the shapes on the build screen'); w.close(); process.exit();
