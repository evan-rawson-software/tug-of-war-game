// Headless smoke test of the run screens and the single-battle test mode.
// Needs jsdom, which is not a repo dependency: install it in a scratch folder and point JSDOM_PATH at it, e.g.
//   (cd /home/claude/scratch && npm i jsdom); JSDOM_PATH=/home/claude/scratch/node_modules/jsdom node tests/ui-smoke.js
// Loads src/index.html with its scripts inlined (so localStorage has an origin), stubs the canvas, plays a run
// through the screens, fast-forwards or forces battle outcomes through the sim, and fails on any uncaught error
// or console.error.
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require(process.env.JSDOM_PATH || '/home/claude/scratch/node_modules/jsdom');
const SRC = path.join(__dirname, '..', 'src');

const errors = [];
// seeds 3 and 4 together reach every node type and both event kinds; SEED=n runs one seed
const SEEDS = process.env.SEED ? [+process.env.SEED] : [3, 4];
let SEED = SEEDS[0];
function inlineHtml() {
  return fs.readFileSync(path.join(SRC, 'index.html'), 'utf8')
    .replace(/<script src="([^"]+)"><\/script>/g, (m, f) => '<script>' + fs.readFileSync(path.join(SRC, f), 'utf8').replace(/<\/script>/g, '<\\/script>') + '</script>');
}
function boot(storage) {
  const vc = new VirtualConsole();
  vc.on('error', (...a) => errors.push('console.error: ' + a.join(' ')));
  // jsdom can't paint canvases (the textures in index.html); that is the test browser, not the game
  vc.on('jsdomError', e => { if (!/Not implemented: HTMLCanvasElement/.test(e.message)) errors.push('uncaught: ' + (e.stack || e.message)); });
  const dom = new JSDOM(inlineHtml(), {
    url: 'https://tug-of-war.test/', runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      const ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : (k === 'measureText' ? () => ({ width: 10 }) : () => {}), set: (t, k, v) => { t[k] = v; return true; } });
      w.HTMLCanvasElement.prototype.getContext = () => ctx;
      w.HTMLCanvasElement.prototype.toDataURL = () => 'data:,'; // the painted textures in index.html need it
      w.scrollTo = (x, y) => { w.__scrolled = y; };
      // seeded Math.random so a failure can be replayed: SEED=n node tests/ui-smoke.js
      let a = SEED >>> 0; w.Math.random = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      Object.defineProperty(w, 'innerHeight', { value: 844 }); Object.defineProperty(w, 'innerWidth', { value: 390 });
      if (storage) for (const k in storage) w.localStorage.setItem(k, storage[k]);
    },
  });
  return dom;
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
function check(cond, msg) { if (!cond) throw new Error('check failed: ' + msg); }

// the splash (boot.js): no tagline, a plain start prompt, every tip laid out at once so the box keeps the longest one's
// height, and a key starts the game
async function splash() {
  const dom = boot(), w = dom.window, d = w.document; await sleep(30);
  const m = d.getElementById('muster'), go = m && m.querySelector('button.go'); check(m && w.Boot && go, 'splash up');
  check(!/Pull\. Hold/.test(m.textContent), 'no tagline on the splash');
  check(go.textContent === 'Enter the battlefield', 'start button');
  check(m.querySelectorAll('.tip>span').length === w.Boot.tips.length && m.querySelectorAll('.tip>span.on').length === 1, 'all tips laid out, one shown');
  check(w.Boot.tips.every(t => !/partner|neighbour/i.test(t)), 'no partner tip');
  const tip = m.querySelector('.tip>span.on').textContent;
  w.dispatchEvent(new w.Event('lane3d-failed'));
  for (let t = 0; t < 80 && w.Boot.phase !== 'ready'; t++) await sleep(100);
  check(w.Boot.phase === 'ready' && d.activeElement === go, 'the prompt has focus once loading is done');
  await sleep(6500); check(m.querySelector('.tip>span.on').textContent === tip, 'a tip stays longer than it used to (12 seconds)');
  d.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
  check(w.Boot.phase === 'gone', 'a key starts the game');
  check(errors.length === 0, 'no errors: ' + errors.join('\n')); w.close();
  console.log('splash: ok');
}

async function main() {
  let dom = boot(), w = dom.window, d = w.document;
  let $ = id => d.getElementById(id), shown = id => !$(id).hidden;
  const click = e => { check(e, 'element to click exists'); check(!e.disabled, 'button enabled: ' + e.textContent); e.click(); };
  const btnByText = (root, re) => [...root.querySelectorAll('button')].find(b => re.test(b.textContent) && !b.disabled);
  const R = () => w.__run;

  // ---- title and single-battle test mode ----
  check(shown('screenTitle') && !shown('screenLoadout'), 'title screen first');
  check($('btnContinueRun').hidden, 'no saved run yet');
  check($('btnCoop').textContent === 'Online Co-op' && !/Pull\. Hold/.test($('screenTitle').textContent), 'title wording');
  click($('btnTest'));
  check(shown('screenLoadout') && $('runHud').hidden, 'test mode shows the loadout without the run HUD');
  check(d.querySelectorAll('#cards .card').length === 36, 'test mode lists all 36 buildings');
  [0, 3, 7, 13, 21, 28].forEach(i => click(d.querySelectorAll('#cards .card .pick')[i]));
  click($('btnStart'));
  check(shown('screenBattle') && w.__demo.st && w.__demo.st.phase === 'build', 'test battle starts');
  click($('btnLeave')); click($('btnLeave'));
  check(shown('screenReport') && /You quit/.test($('report').textContent), 'quitting shows the battle report');
  click(btnByText($('report'), /New battle/));
  check(shown('screenLoadout'), 'leave returns to the test loadout');
  click($('btnLoadBack'));
  check(shown('screenTitle'), 'back to title');
  console.log('test mode: ok');

  // ---- battles ----
  let battles = 0;
  async function fight(outcome) {
    const st = w.__demo.st, G = w.Game; check(st, 'battle state');
    if (outcome === 'play') {
      // a plain bot plays it out through the sim
      let a = 7; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
      const side = st.sides[0], ids = side.loadout.map(b => b.id);
      while (st.phase !== 'over' && st.round < 60) {
        if (st.phase === 'build') {
          if (st.round > 1 && r() < 0.5) G.upgradeMine(st, 0);
          for (let k = 0; k < 20; k++) {
            const id = ids[Math.floor(r() * ids.length)], def = G.DEF[id]; if (side.gold < G.cost(side, def)) continue;
            let done = false;
            for (let t = 0; t < G.turns(def) && !done; t++) for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y, t)) { G.place(st, 0, id, x, y, t); done = true; }
          }
          G.startRound(st);
        }
        while (st.phase === 'combat') G.tick(st, 0.05);
      }
      check(st.phase === 'over', 'played battle ends');
    } else {
      click($('btnRound'));
      st.sides[outcome === 'win' ? 1 : 0].towerHp = 0; G.tick(st, 0.05);
      check(st.phase === 'over' && st.winner === (outcome === 'win' ? 0 : 1), 'forced outcome');
    }
    for (let t = 0; t < 60 && !shown('screenReport'); t++) await sleep(100);
    check(shown('screenReport') && $('btnContinue') && !btnByText($('report'), /Rematch/), 'run report shows only Continue');
    const won = st.winner === 0;
    click($('btnContinue')); battles++;
    return won;
  }

  // ---- the starting shop ----
  const tiles = () => [...d.querySelectorAll('#runBody .startWares .card')], buyB = () => d.querySelector('#runBody .startWares button[data-shop]');
  const look = i => { tiles()[i].querySelector('.wt').click(); return buyB(); };
  const spawner = id => w.Game.DEF[id].kind === 'spawner';
  async function startShop() {
    const Run = w.Run, items = () => R().shop.items, begin = () => $('btnBeginRun');
    check(d.body.dataset.tutScreen === 'start-shop' && R().crowns === 160, 'the shop opens with 160 crowns');
    check(d.querySelector('#runBody .banner h2').textContent === 'The Quartermaster' && /Spend it or lose it/.test(d.querySelector('#runBody .banner').textContent), 'shop banner');
    check(tiles().length === 8 && tiles().every((t, i) => t.querySelector('.wp').textContent === String(items()[i].price) && t.querySelector('.wgold')), '8 wares with their crown price and gold cost');
    check(begin().disabled && begin().textContent === 'Buy units first', 'nothing bought: the run cannot begin');
    check(!/draft|pool/i.test($('runBody').textContent + $('runBarIn').textContent), 'no draft or pool wording');
    check($('btnRerollB').dataset.pad === 'alt', 'a controller\'s Y button rerolls');
    // the reroll: free, once, keeps the chosen place and the scroll position
    look(5); Object.defineProperty(w, 'scrollY', { value: 240, configurable: true });
    const before = items().map(x => x.id);
    click($('btnRerollB'));
    check(items().every(x => !before.includes(x.id)) && R().crowns === 160, 'the free reroll swaps every ware for nothing');
    check(!$('btnRerollB'), 'the reroll is gone once used');
    check(tiles()[5].classList.contains('on') && w.__scrolled === 240, 'a reroll keeps the place on the shelf');
    // buying
    const i0 = items().findIndex((it, i) => spawner(it.id) && !Run.buyBlock(R(), i)), price = items()[i0].price;
    check(look(i0).textContent === `Buy: ${price} crowns`, 'buy button'); click(buyB());
    check(R().pool.length === 1 && R().crowns === 160 - price && items()[i0].sold, 'bought a building');
    check(tiles()[i0].classList.contains('sold') && /Sold/.test(tiles()[i0].textContent) && tiles()[i0].classList.contains('on') && buyB().disabled && w.__scrolled === 240, 'it reads Sold and the shelf keeps its place');
    check(d.querySelectorAll('#runBody .bag .bp').length === 1 && d.querySelectorAll('#runBody .themes .themeN').length === 2 && d.querySelectorAll('#runBody .themeN')[0].querySelectorAll('.pips i').length === 3, 'your inventory, with faction and element counts');
    check(tiles().every((t, i) => items()[i].sold || t.querySelector('.wp').classList.contains('poor') === (items()[i].price > R().crowns)), 'wares you cannot afford are marked');
    // crowns left that could still buy something: a second tap
    check(!begin().disabled && begin().textContent === 'Begin run', 'one unit building is enough to begin');
    const left = R().crowns; check(items().some((it, i) => !Run.buyBlock(R(), i)), 'something can still be bought');
    click(begin()); check(R().phase === 'start-shop' && begin().textContent === `Lose ${left} crowns?`, 'the first tap warns: ' + begin().textContent);
    // buying after the warning starts the question again
    const i1 = items().findIndex((it, i) => !Run.buyBlock(R(), i)); look(i1); click(buyB());
    check(R().pool.length === 2 && begin().textContent === 'Begin run', 'a purchase takes the warning back');
    if (SEED === SEEDS[0]) { // begin with crowns left
      if (items().some((it, i) => !Run.buyBlock(R(), i))) { click(begin()); check(R().phase === 'start-shop', 'asked again'); }
      click(begin());
    } else { // spend all that can be spent: the run begins at once
      for (let i; (i = items().findIndex((it, k) => !Run.buyBlock(R(), k))) >= 0;) { look(i); click(buyB()); }
      click(begin());
    }
    Object.defineProperty(w, 'scrollY', { value: 0, configurable: true });
  }
  // buy what fits, then begin
  function quickShop() {
    for (let i; (i = R().shop.items.findIndex((it, k) => !w.Run.buyBlock(R(), k))) >= 0;) { look(i); click(buyB()); }
    const full = R().shop.items.some((it, k) => w.Run.buyBlock(R(), k) === 'room'); // what's left has no room: the leftover crowns still ask first
    click($('btnBeginRun')); if (full) click($('btnBeginRun')); check(R().phase === 'map' && R().crowns === 0, 'begins at once with nothing left to buy');
  }

  // takes the first thing offered; a building with no room is skipped from the inventory that opens
  function takeOne() {
    const b = d.querySelector('#runBody .take'), tight = b.textContent === 'Make room', n = R().pool.length; click(b);
    if (!tight) return;
    noRoom++; check(!$('runModal').hidden && d.querySelector('#runModalBox .bagTray .bagStall') && $('btnBagTake').disabled && R().phase === 'reward', 'no room: the inventory opens with it waiting');
    click(btnByText($('runModalBox'), /^Skip/)); check(R().phase === 'map' && R().pool.length === n && $('runModal').hidden, 'and Skip leaves it');
  }
  let noRoom = 0;

  // ---- a run through the screens ----
  click($('btnNewRun'));
  check(shown('screenRun') && !$('runHud').hidden && R().phase === 'start-shop', 'the run opens in the starting shop');
  await startShop();
  check(R().phase === 'map' && R().crowns === 0 && R().shop === null && shown('screenMap'), 'the run begins on the map with no crowns left over');
  check(d.querySelectorAll('#mapField .node.reach').length === Run_reach().length, 'reachable nodes highlighted');
  function Run_reach() { return w.Run.reachable(R()); }
  click($('hudPool')); check(!$('runModal').hidden && $('runModalBox').querySelectorAll('.bag .bp').length === R().pool.length, 'the inventory'); click($('btnModalClose'));
  check(!/Crowns|Relics|Pool|floors/i.test($('runHud').textContent) && /^Inventory$/.test($('hudPool').textContent) && !$('hudSettings') && !$('hudRelics'), 'the top bar says no more than it needs');
  check($('relicRow').hidden, 'no relic row without relics');
  R().relics.push('r_lattice'); w.__runUi.go();
  { const b = d.querySelector('#relicRow button'); check(!$('relicRow').hidden && b && /Lattice Compass: /.test(b.getAttribute('aria-label')), 'a relic shows as an icon with its name and effect');
    b.focus(); check($('cTip') && !$('cTip').hidden && /^Lattice Compass/.test($('cTip').textContent), 'focus shows the relic\'s text');
    b.blur(); check($('cTip').hidden, 'and leaving hides it'); b.click(); check(!$('cTip').hidden, 'a tap shows it too'); }
  R().relics.pop(); w.__runUi.go(); check($('relicRow').hidden && !d.querySelector('#relicRow button'), 'relic row empty again');
  click($('hudMenu')); check(!$('runModal').hidden && $('btnMenuSettings') && $('btnMenuTitle'), 'the menu has Settings and the way out');
  click($('btnMenuSettings')); check($('runModal').hidden && !$('gaSettings').hidden, 'Settings opens from the menu'); click($('gaDone'));

  const seen = {}, plan = { lossAt: 2 };
  let steps = 0, upgradedFromReward = false, saved = null, savedMid = null;
  while (R().phase !== 'over' && steps++ < 200) {
    const run = R(), ph = run.phase;
    if (ph === 'map') {
      check(shown('screenMap'), 'map shown');
      const reach = Run_reach().map(id => w.Run.node(run, id));
      const want = reach.find(n => !seen[n.type] && ['shop', 'event', 'upgrade', 'elite'].includes(n.type)) || reach.find(n => n.type === 'battle') || reach[0];
      click(d.querySelector(`#mapField .node[data-node="${want.id}"]`));
      check(!$('mapSheet').hidden, 'scout sheet opens');
      if (want.enemy) { const tx = $('mapSheetBox').textContent; // a fight's sheet: who, factions, tower; never the elements, the floor or the hidden buildings (Evan, 2026-12-21)
        check((want.echo || want.enemy).factions.every(f => tx.includes(f)) && /Tower: /.test(tx), 'scouting shows factions and tower life');
        check(!/Fire|Frost|Storm|Earth|Shadow|Light|floor|kinds|threat/i.test(tx.replace((want.echo || want.enemy).name, '').replace(want.enemy.rule ? w.Run.bossRule(want.enemy.rule).text() : '', '')), 'scouting hides the elements: ' + tx); check($('btnTravel').textContent.trim() === 'Fight', 'a fight says Fight'); }
      check(!$('btnSheetClose'), 'no Close button');
      click($('btnTravel')); seen[want.type] = (seen[want.type] || 0) + 1;
    } else if (ph === 'loadout') {
      // at the first loadout screen after a battle, save a copy for the refresh check (a deck that fits starts the battle at once)
      if (battles >= 1 && shown('screenLoadout') && !saved) saved = { 'tugofwar.run.v1': w.localStorage.getItem('tugofwar.run.v1') };
      if (shown('screenLoadout')) { // shown only once the pool is bigger than the loadout (Evan: "Skip it while it fits")
        check(run.pool.length > w.Run.RUN_CFG.loadout, 'loadout screen only when the pool does not fit');
        check(!$('runHud').hidden, 'run loadout with HUD');
        const n = d.querySelectorAll('#cards .card').length;
        check(n === run.pool.length, 'run loadout lists only the pool (' + n + ' vs ' + run.pool.length + ')');
        check($('btnLoadBack').hidden, 'no title button in run loadout');
        if ($('btnStart').disabled) click(d.querySelector('#cards .card .pick'));
        click($('btnStart'));
      } else check(run.pool.length <= w.Run.RUN_CFG.loadout, 'a pool that fits skips the loadout screen');
      if (battles === 1 && !savedMid) savedMid = { 'tugofwar.run.v1': w.localStorage.getItem('tugofwar.run.v1') };
      check(shown('screenBattle') && $('runHud').hidden, 'run battle starts without the run HUD');
      const node = w.Run.node(run, run.at);
      const outcome = battles === 0 ? 'play' : (battles === plan.lossAt && node.type !== 'boss' ? 'lose' : 'win');
      const won = await fight(outcome);
      console.log(`battle ${battles} (${node.type}, ${node.enemy.name}): ${outcome} -> ${won ? 'won' : 'lost'}; phase ${R().phase}`);
    } else if (ph === 'reward') {
      check(shown('screenRun'), 'reward screen');
      const o = run.offer; seen['offer-' + o.kind] = 1;
      check(d.querySelector('#runBody .banner h2').textContent.length > 0, 'reward banner');
      if (o.kind === 'loss') check(o.buildings.every(id => w.Game.DEF[id].rarity === 'Bronze'), 'loss offer is Bronze only');
      if (o.kind === 'win' && o.upgrades.length && !upgradedFromReward) {
        upgradedFromReward = true; const k = o.upgrades[0], h0 = run.pool.find(p => p.key === k).head || 0;
        click(btnByText($('runBody'), /^Take head start$/)); check((R().pool.find(p => p.key === k).head || 0) === h0 + 1, 'head start taken');
      } else if (o.kind === 'win' && seen.skip == null) {
        seen.skip = 1; click($('btnSkip'));
      } else {
        if ($('btnRerollB') && !$('btnRerollB').disabled) { const before = o.buildings.join(); click($('btnRerollB')); check(R().offer.buildings.join() !== before, 'reroll changed the offer'); }
        takeOne();
      }
    } else if (ph === 'shop') {
      check(shown('screenRun') && /Market|Shop/.test(d.querySelector('#runBody .banner').textContent), 'shop screen');
      const buy = [...d.querySelectorAll('#runBody button[data-shop]')].find(b => !b.disabled);
      if (buy) { const c = run.crowns, tight = buy.textContent === 'Make room'; click(buy); check(tight ? R().crowns === c && $('btnBagBuy') : R().crowns < c, 'bought something, or it waits for room'); }
      const k = run.pool.find(e => w.Run.canSell(R(), e.key));
      if (k && run.pool.length > 1) { const n = run.pool.length, v = w.__runUi.bag(); v.choose(k.key); const sell = () => d.querySelector(`#runBody button[data-sell="${k.key}"]`); click(sell()); check(sell().textContent === 'Sell?', 'asks first'); click(sell()); check(R().pool.length === n - 1, 'sold a building'); }
      click($('btnLeaveNode'));
    } else if (ph === 'event') {
      check(shown('screenRun'), 'event screen');
      seen['event-' + run.event.kind] = 1;
      if (run.event.kind === 'upgrade') click(btnByText($('runBody'), /^Choose head start$/));
      else {
        const key = d.querySelector('#runBody button[data-retag]').dataset.retag;
        click(d.querySelector('#runBody button[data-retag]'));
        click(d.querySelector('#runBody button[data-axis="element"]'));
        click(d.querySelector('#runBody button[data-tag]'));
        const tag = d.querySelector('#runBody button[data-tag][aria-pressed="true"]').dataset.tag;
        click($('btnEventOk'));
        check(R().pool.find(p => p.key === key).element === tag, 'tag changed');
      }
    } else if (ph === 'camp') { // the camp before the boss: a life back when one is missing, else the market
      check(shown('screenRun') && $('btnCampLife') && $('btnCampShop'), 'camp screen');
      seen.camp = 1;
      if (!$('btnCampLife').disabled) { const l = run.lives; click($('btnCampLife')); check(R().lives === l + 1 && R().phase === 'map', 'camp life'); }
      else click($('btnCampShop'));
    } else if (ph === 'upgrade') {
      check(shown('screenRun'), 'upgrade node screen');
      const b = btnByText($('runBody'), /^Choose head start$/);
      if (b) click(b); else click($('btnLeaveNode'));
    } else throw new Error('unexpected phase ' + ph);
    check(errors.length === 0, 'no errors so far: ' + errors.join('\n'));
  }
  check(R().phase === 'over' && shown('screenRun') && /Run (won|lost)/.test(d.querySelector('#runBody .banner h2').textContent), 'run end screen');
  check(!/\bpool\b/i.test($('runBody').textContent), 'players read deck, not pool');
  console.log('run 1 ended:', R().result, '| battles', JSON.stringify(R().battles), '| lives', R().lives, '| pool', R().pool.length, '| relics', R().relics.length,
    '| visited', Object.keys(seen).sort().join(','));
  check(w.localStorage.getItem('tugofwar.run.v1') === null, 'finished run is not offered as Continue');

  // ---- a run lost by lives: force every battle lost ----
  click($('btnEndNew'));
  quickShop();
  for (let guard = 0; R().phase !== 'over' && guard < 50; guard++) {
    const run = R();
    if (run.phase === 'map') { const n = Run_reach().map(id => w.Run.node(run, id)).find(x => x.enemy) || w.Run.node(run, Run_reach()[0]); click(d.querySelector(`#mapField .node[data-node="${n.id}"]`)); click($('btnTravel')); }
    else if (run.phase === 'loadout') { if (shown('screenLoadout')) { if ($('btnStart').disabled) click(d.querySelector('#cards .card .pick')); click($('btnStart')); } await fight('lose'); }
    else if (run.phase === 'reward') takeOne();
    else click($('btnLeaveNode'));
  }
  check(R().result === 'lost' && R().lives === 0 && /Run lost/.test(d.querySelector('#runBody .banner h2').textContent), 'run lost by lives');
  console.log('run 2 ended: lost with', R().lives, 'lives,', JSON.stringify(R().battles));
  check(errors.length === 0, 'no errors: ' + errors.join('\n'));

  // ---- refresh in the middle of a run: Continue returns to that node's loadout ----
  check(saved && saved['tugofwar.run.v1'], 'a saved run was captured');
  { const r = JSON.parse(saved['tugofwar.run.v1']); r.lives = w.Run.RUN_CFG.lives; saved['tugofwar.run.v1'] = JSON.stringify(r); } // full lives, so the loss below doesn't end the run
  w.close();
  dom = boot(saved); w = dom.window; d = w.document; $ = id => d.getElementById(id); shown = id => !$(id).hidden;
  check(shown('screenTitle') && !$('btnContinueRun').hidden, 'title offers Continue run');
  click($('btnContinueRun'));
  check(R() && R().phase === 'loadout' && shown('screenLoadout'), 'continued run returns to the loadout of its node');
  if ($('btnStart').disabled) click(d.querySelector('#cards .card .pick'));
  click($('btnStart'));
  check(shown('screenBattle'), 'battle starts after continuing');
  const livesBefore = R().lives, lostBefore = R().battles.lost;
  click($('btnLeave')); click($('btnLeave'));
  check(shown('screenReport') && /counts as a loss/.test($('report').textContent), 'quitting a run battle shows the report'); click($('btnContinue'));
  check(R().battles.lost === lostBefore + 1 && R().lives === livesBefore - 1 && (R().phase === 'reward' || R().phase === 'over') && shown('screenRun'), 'leaving a run battle counts as a loss');
  click($('hudMenu')); click($('btnMenuTitle'));
  check(shown('screenTitle') && !$('btnContinueRun').hidden, 'menu goes to the title with the run saved');
  click($('btnNewRun')); check(shown('screenTitle'), 'new run asks for a second tap when a run is saved');
  click($('btnNewRun')); check(R().phase === 'start-shop' && shown('screenRun'), 'second tap starts a new run');
  check(errors.length === 0, 'no errors: ' + errors.join('\n'));
  w.close();
  // ---- reload in the middle of a battle: counts as a loss ----
  check(savedMid && savedMid['tugofwar.run.v1'], 'a mid-battle save was captured');
  const midRun = JSON.parse(savedMid['tugofwar.run.v1']);
  dom = boot(savedMid); w = dom.window; d = w.document; $ = id => d.getElementById(id); shown = id => !$(id).hidden;
  click($('btnContinueRun'));
  check(R().battles.lost === midRun.battles.lost + 1 && R().lives === midRun.lives - 1 && (R().phase === 'reward' || R().phase === 'over') && R().inBattle == null, 'reloading mid-battle counts as a loss');
  check(errors.length === 0, 'no errors: ' + errors.join('\n'));
  w.close();
  // ---- a run saved during the old starting draft opens the starting shop ----
  const old = Object.assign(JSON.parse(saved['tugofwar.run.v1']), { phase: 'start-pick', at: null, visited: [], shop: null, crowns: 0, inBattle: null,
    offer: { kind: 'start', step: 2, steps: 4, buildings: ['h_fire', 'd_fire'], upgrades: [], rerollCost: { buildings: 0 } } });
  old.pool = old.pool.slice(0, 1);
  dom = boot({ 'tugofwar.run.v1': JSON.stringify(old) }); w = dom.window; d = w.document; $ = id => d.getElementById(id); shown = id => !$(id).hidden;
  check(!$('btnContinueRun').hidden, 'the old save can be continued'); click($('btnContinueRun'));
  check(R().phase === 'start-shop' && R().crowns === 160 && R().pool.length === 0 && R().shop.items.length === 8 && $('btnBeginRun').disabled, 'an old draft save opens a fresh starting shop');
  check(JSON.parse(w.localStorage.getItem('tugofwar.run.v1')).phase === 'start-shop', 'and is saved as one');
  // a purchase that would leave no unit building and no way to buy one is blocked
  { const it = R().shop.items, aura = w.DATA.BUILDINGS.find(b => b.kind !== 'spawner').id, sp = w.DATA.BUILDINGS.filter(b => b.kind === 'spawner').map(b => b.id);
    it.forEach((x, i) => { x.id = i ? sp[i] : aura; x.price = i ? 60 : 40; }); R().crowns = 80; w.__runUi.go();
    const b = look(0); check(b.disabled && b.textContent === 'Buy units first', 'blocked aura: ' + b.textContent);
    check(!look(1).disabled, 'a unit building can be bought'); }
  // reloading in the shop comes back to it, purchases kept
  click(look(1)); const mid = { 'tugofwar.run.v1': w.localStorage.getItem('tugofwar.run.v1') };
  check(errors.length === 0, 'no errors: ' + errors.join('\n')); w.close();
  dom = boot(mid); w = dom.window; d = w.document; $ = id => d.getElementById(id); shown = id => !$(id).hidden;
  click($('btnContinueRun')); check(R().phase === 'start-shop' && R().pool.length === 1 && R().crowns === 20 && R().shop.items[1].sold, 'a reload keeps the shop and what was bought');
  check(errors.length === 0, 'no errors: ' + errors.join('\n')); w.close();
  console.log('refresh/continue: ok');
  await inventory(saved);
  console.log('ui-smoke: all checks passed');
}

// ---- the inventory (src/bag-ui.js): drag, turn, set aside, a second finger, the controller's keys, no room, room for sale ----
async function inventory(saved) {
  const run0 = JSON.parse(saved['tugofwar.run.v1']), P = [['h_earth', [0, 0, 0]], ['e_shadow', [0, 1, 0]], ['d_frost', [4, 3, 0]]];
  Object.assign(run0, { phase: 'map', at: null, visited: [], offer: null, shop: null, event: null, inBattle: null, crowns: 500, bag: { open: 20 }, relics: [],
    pool: P.map(([id, at], i) => ({ key: 'q' + i, id, head: i ? 0 : 1, faction: 'Humans', element: 'Earth', at })) });
  const dom = boot({ 'tugofwar.run.v1': JSON.stringify(run0) }), w = dom.window, d = w.document, $ = id => d.getElementById(id), R = () => w.__run, V = () => w.__runUi.bag();
  const SH = { h_earth: [[0, 0], [1, 0], [2, 0]], e_shadow: [[0, 0], [0, 1], [1, 1]], d_frost: [[0, 0]], h_storm: [[0, 0], [2, 0], [0, 1], [1, 1], [2, 1]], de_frost: [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0]] };
  for (const id in SH) w.DATA.BUILDINGS.find(b => b.id === id).cells = SH[id];
  // a layout for the test browser: the grid is 320 by 240 at (0, 0), 40 a tile; the tray under it, the stall at its right end
  w.HTMLElement.prototype.getBoundingClientRect = function () { const c = this.className || '', r = (x, y, W, H) => ({ left: x, top: y, right: x + W, bottom: y + H, width: W, height: H, x, y }); return c.includes('bagIn') ? r(0, 0, 320, 240) : c.includes('bagStall') ? r(250, 255, 70, 85) : c.includes('bagTray') ? r(0, 250, 320, 90) : r(0, 400, 10, 10); };
  const at = (x, y) => [x * 40 + 20, y * 40 + 20];
  const fire = (type, p, o) => { const e = new (w.PointerEvent || w.MouseEvent)(type, Object.assign({ bubbles: true, cancelable: true, clientX: p[0], clientY: p[1], button: 0 }, o)); for (const k of ['pointerId', 'pointerType', 'isPrimary']) if (e[k] === undefined || e[k] === '' || e[k] === 0) Object.defineProperty(e, k, { value: Object.assign({ pointerId: 1, pointerType: 'mouse', isPrimary: true }, o)[k] }); V().box.dispatchEvent(e); };
  const drag = (a, b, mid) => { fire('pointerdown', a); fire('pointermove', [a[0] + 10, a[1]]); fire('pointermove', b); if (mid) mid(); fire('pointerup', b); };
  const pos = i => (R().pool.find(e => e.key === 'q' + i) || {}).at + '';
  $('btnContinueRun').click(); $('hudPool').click();
  check(d.querySelectorAll('#runModalBox .bp').length === 3 && /Lv 2/.test(d.querySelector('#runModalBox .bp[data-key=q0]').textContent) && d.querySelector('#runModalBox .bagTray').hidden, 'three pieces, one at level 2, no tray');
  drag(at(1, 0), at(3, 2)); check(pos(0) === '2,2,0' && JSON.parse(w.localStorage.getItem('tugofwar.run.v1')).pool[0].at + '' === '2,2,0', 'dragged, and saved: ' + pos(0));
  drag(at(3, 2), at(3, 1), () => fire('mousedown', at(3, 1), { button: 2 })); check(pos(0) === '3,0,1', 'the right button turns it about the tile it is held by: ' + pos(0));
  drag(at(3, 1), at(3, 1), () => fire('pointerdown', at(5, 5), { pointerId: 2, pointerType: 'touch', isPrimary: false })); check(pos(0) === '2,1,0' || pos(0) === '2,1,2', 'so does a second finger: ' + pos(0));
  const was = pos(0); drag(at(3, 1), at(7, 5)); check(pos(0) === was && V().allPlaced(), 'boarded-up tiles refuse it');
  drag(at(4, 3), at(3, 1)); check(V().aside().join() === 'q0' && pos(2) === '4,3,0' && !d.querySelector('#runModalBox .bagTray').hidden, 'dropped on another, that one is set aside and nothing is saved yet');
  $('btnModalClose').click(); $('hudPool').click(); check(V().allPlaced() && pos(0) === was && V().layout().q2 + '' === '4,3,0', 'closed half done, all is back');
  // a click chooses, Turn turns, the controller lifts, moves, turns and puts down
  fire('pointerdown', at(0, 1)); fire('pointerup', at(0, 1)); check(V().sel === 'q1' && d.querySelector('#runModalBox .bagInfo .nm').textContent === w.Game.DEF.e_shadow.name, 'a click shows its sheet');
  $('bagBoxTurn').click(); check(pos(1).endsWith(',1'), 'Turn: ' + pos(1));
  V().box.focus(); check(d.activeElement === V().box, 'focus');
  { const v = V(); for (const k of ['up', 'left']) while (v.pad(k)); for (let i = 0; i < 4; i++) v.pad('right'); for (let i = 0; i < 3; i++) v.pad('down');
    check(v.sel === 'q2', 'the controller reaches a piece'); v.pad('press'); check(v.held && v.held.keys, 'lifts it'); v.pad('left'); v.pad('press'); check(!v.held && pos(2) === '3,3,0', 'and puts it down one tile over: ' + pos(2));
    v.pad('press'); v.pad('left'); check(v.pad('back') && pos(2) === '3,3,0' && !v.pad('back'), 'B puts it back, then is free to close'); }
  // selling on the map: the box stays open; the last unit building is not for sale
  { const c = R().crowns; V().choose('q2'); const s = () => d.querySelector('#runModalBox [data-sell]'); s().click(); s().click(); check(R().pool.length === 2 && R().crowns > c && !$('runModal').hidden && d.querySelectorAll('#runModalBox .bp').length === 2, 'sold on the map, and the inventory stays'); }
  $('btnModalClose').click();
  // a reward with no room: it waits, one is sold, it is placed and taken
  Object.assign(R(), { phase: 'reward', at: 1, bag: { open: 10 }, offer: { kind: 'loss', buildings: ['de_frost'], upgrades: [], rerolls: {}, rerollCost: {}, canSkip: true, skipValue: 15 } });
  R().pool[0].at = [0, 0, 0]; R().pool[1].at = [3, 0, 2]; w.__runUi.go();
  const mk = d.querySelector('#runBody .take'); check(mk.textContent === 'Make room', 'Make room'); mk.click();
  const row = () => d.querySelector('#runModalBox .bagActs').textContent; check(V().sel === 'new' && /Skip: \+15 crowns/.test(row()) && $('btnBagTake').disabled && !d.querySelector('#runModalBox .bagStall').hidden, 'Skip, Sell and Take show: ' + row());
  drag(at(0, 0), [280, 300]); check(R().pool.length === 1 && !$('runModal').hidden && V().waiting === 'de_frost', 'dropped on the stall it is sold, and the new one still waits');
  R().pool[0].at = [3, 1, 0]; R().bag.open = 16; w.__runUi.go(); { const v = V(); if (!v.allPlaced()) { v.hold(''); v.hold('de_frost'); } check(v.allPlaced() && !$('btnBagTake').disabled, 'with a place for it, Take lights up'); }
  $('btnBagTake').click(); check(R().phase === 'map' && R().pool.some(e => e.id === 'de_frost') && $('runModal').hidden, 'taken');
  // the market: room for sale, twice, then sold
  Object.assign(R(), { phase: 'shop', crowns: 500, bag: { open: 20 }, shop: { items: [{ kind: 'room', id: 'room', amount: 6, price: 40, left: 2, sold: false }] } }); R().pool = R().pool.slice(0, 1); R().pool[0].at = [0, 0, 0]; w.__runUi.go();
  const buy = () => d.querySelector('#runBody button[data-shop]'); check(/Extra room/.test($('runBody').textContent) && buy().textContent === 'Buy: 40 crowns', 'room for sale'); buy().click();
  check(R().bag.open === 26 && R().crowns === 460 && buy().textContent === 'Buy: 55 crowns', 'opened 6 tiles'); buy().click(); check(R().bag.open === 32 && buy().disabled, 'twice a market');
  check(errors.length === 0, 'no errors: ' + errors.join('\n')); w.close();
  console.log('inventory: ok');
}

(async () => { await splash(); for (const s of SEEDS) { SEED = s; console.log('--- seed ' + s); await main(); } })().catch(e => { console.error(e.stack || e); if (errors.length) console.error(errors.join('\n')); process.exit(1); });
