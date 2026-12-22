// Headless check of the new-player Guide (src/tutorial.js, src/tutorial-steps.js) in jsdom. Needs jsdom, like ui-smoke.js:
//   JSDOM_PATH=/path/to/node_modules/jsdom node tests/tutorial.js
// jsdom has no layout, so every element gets a fake box: this checks the logic (chapters start on their screens,
// steps move on, Skip is remembered, Settings replays it, tests don't see it), not the look. 3D can't start here,
// so it runs on the flat screens.
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require(process.env.JSDOM_PATH || '/home/claude/scratch/node_modules/jsdom');
const SRC = path.join(__dirname, '..', 'src');
const sleep = ms => new Promise(r => setTimeout(r, ms));
let errors = [], fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
function html() {
  return fs.readFileSync(path.join(SRC, 'index.html'), 'utf8')
    .replace(/<script src="([^"]+)"><\/script>/g, (m, f) => '<script>' + fs.readFileSync(path.join(SRC, f), 'utf8').replace(/<\/script>/g, '<\\/script>') + '</script>');
}
async function open(storage, query, webdriver) {
  errors = [];
  const vc = new VirtualConsole();
  vc.on('error', (...a) => errors.push('console.error: ' + a.join(' ')));
  vc.on('jsdomError', e => { if (!/Not implemented/.test(e.message)) errors.push(e.stack || e.message); });
  // skipintro: no Muster screen (boot.js), which the Guide waits for
  const dom = new JSDOM(html(), { url: 'https://tug-of-war.test/' + (query ? query + '&skipintro' : '?skipintro'), runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      const ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : (k === 'measureText' ? () => ({ width: 10 }) : () => {}), set: (t, k, v) => { t[k] = v; return true; } });
      w.HTMLCanvasElement.prototype.getContext = () => ctx;
      w.scrollTo = () => {};
      w.Element.prototype.scrollIntoView = function () {};
      w.Element.prototype.getBoundingClientRect = function () { return { left: 10, top: 300, right: 200, bottom: 350, width: 190, height: 50, x: 10, y: 300 }; };
      let a = 11; w.Math.random = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      Object.defineProperty(w, 'innerHeight', { value: 844 }); Object.defineProperty(w, 'innerWidth', { value: 390 });
      if (webdriver) Object.defineProperty(w.navigator, 'webdriver', { value: true });
      if (storage) for (const [k, v] of Object.entries(storage)) w.localStorage.setItem(k, v);
    } });
  await sleep(600);
  return dom.window;
}
(async () => {
  let w = await open();
  const d = () => w.document, $ = id => d().getElementById(id);
  const on = () => { const l = $('tutLayer'); return !!l && !l.hidden; };
  const h = () => on() ? $('tutCard').querySelector('h3').textContent : null;
  const click = el => el.dispatchEvent(new w.MouseEvent('click', { bubbles: true }));
  const next = async () => { click($('tutCard').querySelector('.tutNext')); await sleep(30); };
  const tick = () => sleep(320); // the Guide looks at the screen every 250 ms
  const waitFor = async title => { for (let i = 0; i < 12 && h() !== title; i++) await sleep(250); }; // a slow machine can miss one look
  const titles = [];
  async function readChapter(stop) { // press Next through a chapter, noting each heading, until `stop` (a heading) or the end
    for (let i = 0; i < 20 && on() && h() !== stop; i++) { titles.push(h()); await next(); }
  }

  ok(on() && h() === 'Welcome to Tug of War', 'title: the guide opens on the first visit');
  await readChapter('Start a run');
  ok(h() === 'Start a run', 'steps move on with Next');
  click($('btnNewRun')); await tick(); await tick();
  const shopping = () => d().body.dataset.tutScreen === 'start-shop';
  ok(shopping() && h() === 'Your first buildings', 'tapping New run moves on and the starting shop chapter starts: ' + h());
  await next();
  ok(h() === 'Free reroll', 'the free reroll is pointed out');
  click($('btnRerollB')); await waitFor('Spend it or lose it');
  ok(h() === 'Spend it or lose it', 'using the reroll moves on, so nothing is left to dim the screen for: ' + h());
  await next(); ok(!on(), 'the shop chapter is three notes');
  const buy = () => { const i = w.__run.shop.items.findIndex((it, k) => !w.Run.buyBlock(w.__run, k)); if (i < 0) return false; click(d().querySelectorAll('#runBody .startWares .wt')[i]); click(d().querySelector('#runBody .startWares button[data-shop]')); return true; };
  while (buy()) await sleep(20);
  click($('btnBeginRun')); await tick(); await tick();
  ok(d().body.dataset.tutScreen === 'map' && h() === 'Lives', 'map chapter starts after the shop: ' + h());
  await readChapter('Where to go');
  ok(h() === 'Where to go', 'map: lives, crowns, deck, boss, then where to go');
  const node = d().querySelector('#mapField .node.reach'); click(node); await tick(); await tick();
  ok(h() === 'Scouting', 'scouting a camp moves on by itself: ' + h());
  await next();
  ok(/gold button/.test($('tutCard').textContent), 'then the gold button');
  ok(!$('mapSheet').hidden, 'pressing Next leaves the stop\'s pop-up open, so the gold button is there');
  const nodeType = node.className;
  click($('btnTravel')); await tick(); await tick();
  ok(!on() || h() !== 'The run map', 'the map chapter ends on leaving the map');
  if (/battle|elite/.test(nodeType)) {
    // the first battles skip the loadout screen, since the whole deck fits (Evan: "Skip it while it fits")
    ok(w.__run.pool.length <= w.Run.RUN_CFG.loadout && $('screenLoadout').hidden, 'a small deck goes straight to the battle');
    await waitFor('Two towers');
    ok(h() === 'Two towers', 'build chapter starts in the battle: ' + h());
    await readChapter('Your base');
    ok(h() === 'Your base', 'build: towers, gold, build menu, then the base');
    const tile = d().querySelector('#grid .cell.ok'); ok(!!tile, 'a building is picked and tiles glow');
    click(tile); await waitFor('Upgrades');
    ok(h() === 'Upgrades', 'placing a building moves on by itself: ' + h());
    await readChapter('Fight');
    click($('btnRound')); await waitFor('The lane');
    ok(h() === 'The lane', 'combat chapter starts with the round: ' + h());
    await readChapter();
    const st = w.__demo.st; st.sides[1].towerHp = 0; w.Game.tick(st, 0.05);
    for (let i = 0; i < 30 && !d().querySelector('#screenReport:not([hidden])'); i++) await sleep(200);
    await tick();
    ok(h() === 'Battle report', 'report chapter after the battle: ' + h());
    await readChapter();
    const cont = [...d().querySelectorAll('#screenReport button')].find(b => /continue|reward|map|next/i.test(b.textContent));
    if (cont) { click(cont); await tick(); await tick(); ok(h() === 'Rewards', 'rewards chapter: ' + h()); await readChapter(); }
  } else ok(true, 'first node is not a battle (' + nodeType + '); battle chapters not reached with this seed');
  ok(errors.length === 0, 'no page errors' + (errors.length ? ': ' + errors.join(' | ') : ''));
  console.log('  steps seen: ' + titles.join(' > '));

  // Skip, remembered
  const st0 = JSON.parse(w.localStorage.getItem('tow.tutorial'));
  ok(st0.seen.includes('welcome') && st0.seen.includes('map'), 'progress is saved: ' + st0.seen.join(','));
  w.close();
  w = await open();
  ok(on() && h() === 'Welcome to Tug of War', 'a fresh browser starts it again');
  click($('tutCard').querySelector('.tutSkip')); await tick();
  ok(!on() && JSON.parse(w.localStorage.getItem('tow.tutorial')).done === true, 'Skip hides it and is remembered');
  click($('btnNewRun')); await tick(); await tick();
  ok(!on(), 'after Skip, later screens stay clear');
  const store = { 'tow.tutorial': w.localStorage.getItem('tow.tutorial') };
  w.close();
  w = await open(store);
  ok(!on(), 'after Skip, a reload shows nothing');
  click($('btnSettings')); await sleep(100);
  ok(!!$('tutReplay'), 'Settings has Replay the tutorial');
  click($('tutReplay')); await tick();
  ok($('gaSettings').hidden && on() && h() === 'Welcome to Tug of War', 'Replay closes Settings and starts it again');
  ok(errors.length === 0, 'no page errors' + (errors.length ? ': ' + errors.join(' | ') : ''));
  w.close();
  // a player who met the old starting draft: the shop's notes are new to them, and the map's don't wait for them
  w = await open({ 'tow.tutorial': JSON.stringify({ v: 1, done: false, seen: ['welcome', 'draft'] }) });
  ok(!on(), 'an old guide save opens quietly');
  click($('btnNewRun')); await tick(); await tick(); ok(h() === 'Your first buildings', 'the new shop notes show: ' + h());
  w.close();
  w = await open({ 'tow.tutorial': JSON.stringify({ v: 1, done: false, seen: ['welcome', 'draft'] }) });
  { const run = w.Run.newRun(5); while (run.shop.items.some((it, k) => w.Run.shopBuy(run, k))); w.Run.leave(run); w.localStorage.setItem('tugofwar.run.v1', JSON.stringify(run)); }
  w.__runUi.toTitle(); click($('btnContinueRun')); await tick(); await tick();
  ok(h() === 'Lives', 'having seen the draft counts for the map chapter: ' + h());
  w.close();
  w = await open(null, '', true);
  ok(!on(), 'automated browsers (webdriver) don\'t see it');
  w.close();
  w = await open(null, '?tutorial=on', true);
  ok(on(), '...unless the address asks for it with ?tutorial=on');
  w.close();
  console.log(fails ? fails + ' failed' : 'tutorial: all checks passed');
  process.exit(fails ? 1 : 0);
})();
