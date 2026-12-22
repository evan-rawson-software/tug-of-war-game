// Copies and rolls on the browser's screens (Evan, 2026-12-21 and 22): each copy is its own card and goes down once, cards on offer show
// the numbers they rolled, and the roll mark shows how good a copy's roll is. Needs jsdom, like ui-smoke.js:
//   JSDOM_PATH=/home/claude/scratch/node_modules/jsdom node tests/copies-ui.js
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
const Run = w.Run, C = w.Cards, menu = () => [...$('menu').children], cardOf = id => menu().find(c => c.dataset.id === id), pressed = () => menu().filter(c => c.getAttribute('aria-pressed') === 'true');
const own = (id, roll, x) => Object.assign({ key: 'k' + Math.random(), id, faction: G.DEF[id].faction, element: G.DEF[id].element, roll }, x), node = h => { const e = d.createElement('div'); e.innerHTML = h; return e; };
const tile = (x, y) => $('grid').children[y * W + x];

{ // the mark: seven ranks, each with its own colour class, its name and one more pip
  const rolls = [[-40, -40], [-20, -20], [0, 5], [15, 10], [25, 20], [35, 35], [40, 40]];
  rolls.forEach((roll, i) => { const e = node(C.preview(Run.offerDef('h_fire', roll), '', true)), p = e.querySelector('.rp');
    check(e.querySelector('.pv.rk.rk' + i) && p.querySelectorAll('i').length === 7 && p.querySelectorAll('i.on').length === i + 1 && p.getAttribute('aria-label') === Run.RUN_CFG.rollRanks[i].name + ' roll', 'rank ' + i); });
  check(node(C.preview(G.DEF.h_fire, '', true)).querySelector('.rk2') && !node(C.preview(G.DEF.h_fire)).querySelector('.rk, .rp'), 'an unrolled copy is average, and an enemy building has no mark');
  const s = node(C.sheet(Run.offerDef('h_fire', [40, -40]), { own: true })), hp = s.querySelector('.rn5'), dm = s.querySelector('.rn0');
  check(hp && +hp.textContent === Math.round(G.DEF.h_fire.unit.hp * 1.4) && dm && Math.abs(+dm.textContent - G.DEF.h_fire.unit.dmg * 0.6) < 0.06, 'health and damage show their rolled numbers, each in its own colour');
  const a = node(C.sheet(Run.offerDef('h_shadow', [40, 40]), { own: true })).querySelector('.stat .rn5'); check(a && a.textContent === '+' + Math.round(w.DATA.CFG.supportDmg * 140) + '%', 'an aura shows the damage it rolled');
}
{ // every copy has its own card, a placed one is used up, and selling hands it back
  const pool = [own('h_fire'), own('h_fire'), own('h_fire', [40, 40]), own('h_earth', [-40, -40])], ids = Run.battleDefs(pool).map(x => x.id);
  w.__battle.start(ids, G.rollEnemy(3), {}, () => {}, () => {}); const s = w.__demo.st.sides[0]; s.gold = 1e5; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) s.unlocked[x + ',' + y] = true;
  check(menu().map(c => c.dataset.id).join() === ids.join() && menu().map(c => c.querySelector('.pv').className.match(/rk(\d)/)[1]).join('') === '2260', 'four cards, each with its mark');
  if (!pressed().length) cardOf(ids[0]).click(); const price = () => +cardOf(ids[1]).textContent.match(/\d+/)[0], p0 = price();
  tile(0, 0).click();
  check(s.placed.length === 1 && cardOf(ids[0]).disabled && /Placed/.test(cardOf(ids[0]).textContent) && !pressed().length && menu()[3].dataset.id === ids[0], 'the placed copy is used up, moves last, and nothing stays picked');
  check(!cardOf(ids[1]).disabled && price() > p0, 'the next copy is still there and costs more');
  tile(5, 5).click(); check(s.placed.length === 1, 'a tap with nothing picked places nothing');
  cardOf(ids[2]).click(); tile(4, 4).click(); check(s.placed.length === 2 && s.placed[1].def.id === ids[2], 'the rolled copy goes down as itself');
  tile(...G.tilesOf(s.placed[0])[0]).click(); [...$('strip').querySelectorAll('button')].find(b => /Sell/.test(b.textContent)).click();
  check(s.placed.length === 1 && !cardOf(ids[0]).disabled && menu()[0].dataset.id === ids[0], 'selling a copy brings its card back');
}
{ // rewards and shops: the card is the building as it rolled, and the deck lists every copy
  $('btnNewRun').click(); let run = w.__run; const it = run.shop.items;
  const names = [...d.querySelectorAll('#runBody .startWares .pv:not(.big)')].map(p => +p.className.match(/rk(\d)/)[1]);
  check(names.join() === it.map(x => Run.rollRank(x.roll)).join(), 'the starting shop marks every ware');
  it[0].id = 'h_fire'; it[0].roll = [40, -40]; it[0].price = 10; it[1].id = 'h_fire'; it[1].roll = [40, 40]; it[1].price = 10; w.__runUi.go();
  for (const i of [0, 1]) { d.querySelectorAll('#runBody .startWares .wt')[i].click(); d.querySelector('#runBody .startWares button[data-shop]').click(); }
  check(run.pool.length === 2 && run.pool[1].roll.join() === '40,40' && d.querySelectorAll('#runBody .deckShelf .card').length === 2 && d.querySelectorAll('#runBody .deckShelf .rk6').length === 1, 'two copies in the deck, one of them holographic');
  check(d.querySelector('#runBody .themeN').getAttribute('aria-label') === 'Humans: 1', 'copies count once towards a bonus');
  run.phase = 'reward'; run.offer = { kind: 'win', buildings: ['h_fire', 'h_earth', 'h_shadow'], rolls: [[35, 0], [0, 0], [-40, -40]], upgrades: [run.pool[0].key], rerolls: {}, rerollCost: {}, canSkip: true, skipValue: 5 }; w.__runUi.go();
  check([...d.querySelectorAll('#runBody .wares .pv:not(.big)')].map(p => p.className.match(/rk(\d)/)[1]).join('') === '320', 'rewards show their marks');
  check(+d.querySelector('#runBody .insp .rn5').textContent === Math.round(G.DEF.h_fire.unit.hp * 1.35), 'and the numbers they rolled');
  d.querySelector('#runBody .take').click(); run = w.__run; check(run.pool.length === 3 && run.pool[2].roll.join() === '35,0', 'the copy you take is the one you saw');
}
{ // a big deck: more than twenty cards, all in the menu
  const ids = Run.battleDefs(w.DATA.BUILDINGS.slice(0, 12).concat(w.DATA.BUILDINGS.slice(0, 12)).map(b => own(b.id))).map(x => x.id);
  w.__battle.start(ids, G.rollEnemy(3), {}, () => {}, () => {}); check(menu().length === 24 && new Set(menu().map(c => c.dataset.id)).size === 24, '24 copies, 24 cards');
}
check(!errors.length, 'no page errors: ' + errors.slice(0, 2).join('\n')); console.log(n + ' checks of copies and rolls on the screens'); w.close(); process.exit();
